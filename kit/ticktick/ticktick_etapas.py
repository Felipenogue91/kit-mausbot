#!/usr/bin/env python3
"""ticktick-etapas: espelha no TickTick a lista de etapas de sessões de IA.

Chamado por gancho (PostToolUse/AfterTool) do Claude Code, Codex e agy, ou à mão:

    ticktick-etapas hook <claude|codex|agy>      # lê o payload do gancho no stdin
    ticktick-etapas iniciar --titulo T --etapas "a;b;c"
    ticktick-etapas etapa <id> <n> [--feita|--desfeita]
    ticktick-etapas concluir <id>
    ticktick-etapas conferir                     # confere o token e a lista

Só biblioteca padrão. O gancho nunca faz rede: grava o estado e dispara um
processo em segundo plano (`sync`) que conversa com a API do TickTick.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as _dt
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import traceback
import urllib.error
import urllib.request
from pathlib import Path

try:  # Linux e Mac
    import fcntl
    msvcrt = None
except ImportError:  # Windows: não tem fcntl; a trava usa msvcrt.locking
    fcntl = None
    import msvcrt

try:
    import tomllib
except ImportError:  # Python < 3.11: sem perfil, valem os padrões
    tomllib = None

API_BASE = os.environ.get("TICKTICK_ETAPAS_API_BASE", "https://api.ticktick.com/open/v1")
NOME_LISTA = "🤖 Em andamento"
MIN_ETAPAS = 2
HTTP_TIMEOUT = 10
MAX_STDIN = 4 * 1024 * 1024

HOME = Path.home()
TOKEN_FILE = Path(os.environ.get("TICKTICK_ETAPAS_TOKEN_FILE", HOME / ".config/ticktick-etapas/token"))
STATE_DIR = Path(os.environ.get("TICKTICK_ETAPAS_STATE_DIR", HOME / ".local/state/ticktick-etapas"))
# Perfil do kit (gravado pelo instalador, já com os campos trocados): diário, fuso e nome do dono.
PERFIL_FILE = Path(os.environ.get("KIT_MAUSBOT_PERFIL", HOME / ".config/kit-mausbot/perfil.toml"))

FEITO = {"completed", "complete", "done", "finished", "skipped", "cancelled", "canceled"}


# --------------------------------------------------------------------------- util

def _now() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def log(msg: str) -> None:
    """Grava no log. Nunca recebe o token (ninguém passa o token pra cá)."""
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        p = STATE_DIR / "log"
        if p.exists() and p.stat().st_size > 1_000_000:
            p.replace(STATE_DIR / "log.1")
        with open(p, "a", encoding="utf-8") as f:
            f.write(f"{_now()} [{os.getpid()}] {msg}\n")
    except Exception:
        pass


def perfil() -> dict:
    """O perfil.toml do kit, ou {} se não existir ou não der para ler (nunca derruba o gancho)."""
    if tomllib is None:
        return {}
    try:
        with open(PERFIL_FILE, "rb") as f:
            return tomllib.load(f)
    except Exception:
        return {}


def _safe_name(key: str) -> str:
    s = re.sub(r"[^A-Za-z0-9._-]", "_", key)
    if len(s) > 80:
        s = s[:60] + "-" + hashlib.sha1(key.encode()).hexdigest()[:12]
    return s


def sessions_dir() -> Path:
    d = STATE_DIR / "sessoes"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _trancar_ja(fd: int) -> bool:
    """Tenta pegar a trava sem esperar. True se pegou; False se outro processo está com ela."""
    if fcntl is not None:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except BlockingIOError:
            return False
    # Windows: trava o primeiro byte do arquivo (pode passar do fim do arquivo vazio)
    os.lseek(fd, 0, os.SEEK_SET)
    try:
        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        return True
    except OSError:  # PermissionError/EDEADLOCK: travado por outro processo
        return False


def _destrancar(fd: int) -> None:
    if fcntl is not None:
        fcntl.flock(fd, fcntl.LOCK_UN)
    else:
        os.lseek(fd, 0, os.SEEK_SET)
        msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)


@contextlib.contextmanager
def file_lock(path: Path, timeout: float | None = None):
    """Trava exclusiva entre processos. timeout=None espera para sempre; senão TimeoutError."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    pegou = False
    try:
        if timeout is None and fcntl is not None:
            fcntl.flock(fd, fcntl.LOCK_EX)
            pegou = True
        else:
            end = None if timeout is None else time.monotonic() + timeout
            while not (pegou := _trancar_ja(fd)):
                if end is not None and time.monotonic() > end:
                    raise TimeoutError(f"lock ocupado: {path.name}")
                time.sleep(0.05)
        yield
    finally:
        if pegou:
            with contextlib.suppress(Exception):
                _destrancar(fd)
        os.close(fd)


def em_segundo_plano(args: list[str]) -> None:
    """Dispara um processo solto (o gancho não espera). No Windows, sem janela e fora do grupo do pai."""
    kw: dict = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL,
                "close_fds": True}
    if os.name == "nt":
        kw["creationflags"] = (getattr(subprocess, "DETACHED_PROCESS", 0x8)
                               | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x200)
                               | getattr(subprocess, "CREATE_NO_WINDOW", 0x8000000))
    else:
        kw["start_new_session"] = True
    subprocess.Popen(args, **kw)


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default
    except Exception as e:
        log(f"json ilegível {path.name}: {e}")
        return default


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f".tmp{os.getpid()}")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def is_done(status) -> bool:
    return str(status or "").strip().lower() in FEITO


# ------------------------------------------------------------------ detecção/parse

def detect_program(payload: dict) -> str | None:
    tool = tool_name_of(payload)
    if tool in ("TaskCreate", "TaskUpdate"):
        return "claude"
    if tool == "update_plan":
        return "codex"
    if "toolCall" in payload or "hookEventName" in payload:
        return "agy"
    return None


def tool_name_of(payload: dict) -> str:
    for k in ("tool_name", "toolName"):
        if isinstance(payload.get(k), str):
            return payload[k]
    tc = payload.get("toolCall")
    if isinstance(tc, dict):
        for k in ("name", "toolName", "tool_name"):
            if isinstance(tc.get(k), str):
                return tc[k]
    return ""


def _as_obj(v):
    if isinstance(v, str):
        with contextlib.suppress(Exception):
            return json.loads(v)
    return v


def parse_event(program: str, payload: dict) -> dict | None:
    """Normaliza o payload num evento.

    Retorna {"session", "cwd", "kind", ...} ou None se não for de etapas.
    kind = "replace" (lista inteira em "steps": [{"text","done"}], com "summary")
         | "create"  (uma etapa: "step_id", "text", "done")
         | "update"  ("step_id" e opcionais "text", "status")
    """
    tool = tool_name_of(payload)
    if program == "claude":
        ev = _parse_claude(tool, payload)
        if ev:
            ev["transcript"] = payload.get("transcript_path")
        return ev

    if program == "codex":
        if tool != "update_plan":
            return None
        ti = _as_obj(payload.get("tool_input")) or {}
        plan = ti.get("plan") if isinstance(ti, dict) else None
        if not isinstance(plan, list):
            return None
        steps = [{"text": str(p.get("step", "")).strip(), "done": is_done(p.get("status"))}
                 for p in plan if isinstance(p, dict) and str(p.get("step", "")).strip()]
        return {"session": payload.get("session_id"), "cwd": payload.get("cwd") or "",
                "kind": "replace", "steps": steps, "summary": (ti.get("explanation") or "").strip(),
                "transcript": payload.get("transcript_path")}

    if program == "agy":
        return parse_agy(payload)
    return None


def _parse_claude(tool: str, payload: dict) -> dict | None:
    """Claude Code 2.1.331: TaskCreate (uma etapa por chamada) e TaskUpdate."""
    sess = payload.get("session_id")
    cwd = payload.get("cwd") or ""
    ti = _as_obj(payload.get("tool_input")) or {}
    tr = _as_obj(payload.get("tool_response")) or {}
    if not isinstance(ti, dict):
        return None
    if tool == "TaskCreate":
        task = tr.get("task") if isinstance(tr, dict) else None
        sid = (task or {}).get("id")
        text = (task or {}).get("subject") or ti.get("subject")
        if sid is None or not text:
            return None
        return {"session": sess, "cwd": cwd, "kind": "create", "step_id": str(sid),
                "text": str(text).strip(), "done": False}
    if tool == "TaskUpdate":
        sid = ti.get("taskId") or (tr.get("taskId") if isinstance(tr, dict) else None)
        if sid is None or (isinstance(tr, dict) and tr.get("success") is False):
            return None
        ev = {"session": sess, "cwd": cwd, "kind": "update", "step_id": str(sid)}
        if ti.get("status"):
            ev["status"] = ti["status"]
        if ti.get("subject"):
            ev["text"] = str(ti["subject"]).strip()
        return ev
    return None


# ------------------------------------------------------------------ resumo do pedido

_SKIP_PREFIX = ("# AGENTS.md", "<environment_context", "<user_instructions", "<permissions",
                "<command-", "<local-command", "Caveat:")


def clean_prompt(text: str) -> str:
    """Primeira linha útil do pedido (pula tags como <context> e linhas vazias)."""
    for line in (text or "").splitlines():
        s = line.strip()
        if not s or s.startswith("<") or s.startswith("```"):
            continue
        s = s.lstrip("#>*-• ").strip()
        if s:
            return s
    return ""


def last_user_prompt(transcript: str | None, max_bytes: int = 2_000_000) -> str:
    """Último pedido do usuário no transcript do Claude Code ou do Codex."""
    if not transcript:
        return ""
    try:
        with open(transcript, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - max_bytes))
            lines = f.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return ""
    for line in reversed(lines):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        texts = []
        if d.get("type") == "user" and not d.get("isMeta"):  # Claude Code
            c = (d.get("message") or {}).get("content")
            if isinstance(c, str):
                texts = [c]
            elif isinstance(c, list):
                if any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c):
                    continue
                texts = [x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text"]
        elif d.get("type") == "response_item":  # Codex
            p = d.get("payload") or {}
            if p.get("type") == "message" and p.get("role") == "user":
                texts = [x.get("text", "") for x in p.get("content") or []
                         if isinstance(x, dict) and x.get("type") == "input_text"]
        for t in texts:
            if t.strip() and not t.lstrip().startswith(_SKIP_PREFIX):
                s = clean_prompt(t)
                if s:
                    return s
    return ""

def parse_agy(payload: dict) -> dict | None:
    """agy 1.5.16: toolCall {name: update_steps, args: {steps: [{title, status}]}}."""
    tc = payload.get("toolCall")
    if not isinstance(tc, dict) or tool_name_of(payload) != "update_steps":
        return None
    if payload.get("error"):
        return None
    args = _as_obj(tc.get("args")) or {}
    raw = args.get("steps") if isinstance(args, dict) else None
    if not isinstance(raw, list):
        return None
    steps = [{"text": str(it.get("title", "")).strip(), "done": is_done(it.get("status"))}
             for it in raw if isinstance(it, dict) and str(it.get("title", "")).strip()]
    return {"session": payload.get("conversationId"), "cwd": payload.get("cwd") or "",
            "kind": "replace", "steps": steps, "prompt": payload.get("lastUserInput") or "",
            "transcript": None}


# ------------------------------------------------------------------ estado local

def session_path(key: str) -> Path:
    return sessions_dir() / f"{_safe_name(key)}.json"


def new_state(key: str, program: str, ev: dict) -> dict:
    return {"key": key, "program": program, "session": ev.get("session"), "cwd": ev.get("cwd"),
            "rev": 0, "synced_rev": -1, "steps": [], "archived": [], "summary": "",
            "task": None, "history": [], "created": _now()}


def apply_event(state: dict, ev: dict) -> bool:
    """Aplica o evento no estado. Retorna True se mudou algo."""
    before = json.dumps(state["steps"], sort_keys=True), state.get("summary")
    if ev.get("cwd") and not state.get("cwd"):
        state["cwd"] = ev["cwd"]
    if ev.get("transcript"):
        state["transcript"] = ev["transcript"]
    if ev.get("prompt"):
        state["prompt"] = ev["prompt"]
    kind = ev["kind"]
    if kind == "replace":
        state["steps"] = [{"id": str(i), "text": s["text"], "done": bool(s["done"])}
                          for i, s in enumerate(ev["steps"])]
        state["archived"] = []
        if ev.get("summary"):
            state["summary"] = ev["summary"]
    elif kind == "create":
        if not any(s["id"] == ev["step_id"] for s in state["steps"]):
            state["steps"].append({"id": ev["step_id"], "text": ev["text"], "done": bool(ev.get("done"))})
    elif kind == "update":
        for s in state["steps"]:
            if s["id"] == ev["step_id"]:
                if ev.get("text"):
                    s["text"] = ev["text"]
                st = str(ev.get("status") or "").lower()
                if st == "deleted":
                    s["deleted"] = True
                elif st:
                    s["done"] = is_done(st)
                break
    changed = (json.dumps(state["steps"], sort_keys=True), state.get("summary")) != before
    if changed:
        state["rev"] += 1
    return changed


def active_steps(state: dict) -> list[dict]:
    arch = set(state.get("archived") or [])
    return [s for s in state["steps"] if not s.get("deleted") and s["id"] not in arch]


# ------------------------------------------------------------------ título

def _trunc(s: str, n: int) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


EMOJI = {"claude": "🟠", "codex": "🟢", "agy": "🔵"}  # qual IA abriu a sessão


def make_title(state: dict, steps: list[dict]) -> str:
    if state.get("program") == "mausbot":  # chat do MausBot: 💬 bot: título do chat
        resumo = state.get("chat_titulo") or state.get("summary") or (steps[0]["text"] if steps else "conversa")
        return f"💬 {state.get('bot') or 'MausBot'}: {_trunc(resumo, 60)}"
    emoji = EMOJI.get(state.get("program") or "")
    pasta = (f"{emoji} " if emoji else "") + (Path(state.get("cwd") or "").name or "sessão")
    resumo = (state.get("summary") or clean_prompt(state.get("prompt") or "")
              or last_user_prompt(state.get("transcript"))
              or (steps[0]["text"] if steps else ""))
    return f"{pasta}: {_trunc(resumo, 60)}" if resumo else pasta


# ------------------------------------------------------------------ API TickTick

class ApiError(Exception):
    def __init__(self, status, msg):
        super().__init__(f"HTTP {status}: {msg}")
        self.status = status


def read_token() -> str | None:
    try:
        t = TOKEN_FILE.read_text(encoding="utf-8").strip()
        return t or None
    except FileNotFoundError:
        return None


class TickTick:
    def __init__(self, token: str, base: str = API_BASE, timeout: float = HTTP_TIMEOUT):
        self._token = token
        self.base = base.rstrip("/")
        self.timeout = timeout

    def __repr__(self):  # nunca mostra o token
        return f"TickTick(base={self.base!r})"

    def req(self, method: str, path: str, body=None):
        data = None if body is None else json.dumps(body).encode()
        r = urllib.request.Request(self.base + path, data=data, method=method)
        r.add_header("Authorization", "Bearer " + self._token)
        r.add_header("User-Agent", "ticktick-etapas/1.0")
        if data is not None:
            r.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(r, timeout=self.timeout) as resp:
                raw = resp.read()
        except urllib.error.HTTPError as e:
            txt = e.read()[:300].decode("utf-8", "replace")
            raise ApiError(e.code, f"{method} {path} -> {txt}") from None
        except urllib.error.URLError as e:
            raise ApiError(0, f"{method} {path} -> {e.reason}") from None
        if not raw:
            return None
        try:
            return json.loads(raw)
        except ValueError:
            return None

    def projects(self):
        return self.req("GET", "/project") or []

    def create_project(self, name):
        return self.req("POST", "/project", {"name": name, "viewMode": "list", "kind": "TASK"})

    def create_task(self, body):
        return self.req("POST", "/task", body)

    def get_task(self, pid, tid):
        return self.req("GET", f"/project/{pid}/task/{tid}")

    def update_task(self, tid, body):
        return self.req("POST", f"/task/{tid}", body)

    def complete_task(self, pid, tid):
        return self.req("POST", f"/project/{pid}/task/{tid}/complete")

    def delete_task(self, pid, tid):
        return self.req("DELETE", f"/project/{pid}/task/{tid}")


def ensure_project(api: TickTick, refresh: bool = False) -> str:
    cache = STATE_DIR / "lista.json"
    if not refresh:
        c = read_json(cache, {})
        if c.get("id") and c.get("name") == NOME_LISTA:
            return c["id"]
    with file_lock(STATE_DIR / "lista.lock", timeout=30):
        if not refresh:
            c = read_json(cache, {})
            if c.get("id") and c.get("name") == NOME_LISTA:
                return c["id"]
        pid = None
        for p in api.projects():
            if p.get("name") == NOME_LISTA and not p.get("closed"):
                pid = p["id"]
                break
        if not pid:
            pid = api.create_project(NOME_LISTA)["id"]
            log(f"lista criada: {pid}")
        write_json(cache, {"id": pid, "name": NOME_LISTA})
        return pid


def items_body(steps: list[dict], old_items: list | None) -> list[dict]:
    old_items = old_items or []
    out = []
    for i, s in enumerate(steps):
        it = {"title": s["text"], "status": 1 if s["done"] else 0, "sortOrder": i}
        if i < len(old_items) and old_items[i].get("id"):
            it["id"] = old_items[i]["id"]
        out.append(it)
    return out


def tarefa_atual(api: TickTick, pid: str, tid: str) -> dict:
    """A tarefa como está no TickTick. Sem ela não se atualiza: a descrição poderia ser apagada."""
    cur = api.get_task(pid, tid)
    if not isinstance(cur, dict) or not cur.get("id"):
        raise ApiError(0, f"não consegui ler a tarefa {tid}; não atualizei")
    return cur


def descricao_de(tarefa: dict) -> dict:
    """Descrição lida agora da tarefa, para voltar igual no update.

    A descrição só é escrita na criação. Depois disso é de quem editar (o dono, a
    Secretária): todo update devolve o que acabou de ler, sem mexer."""
    return {k: tarefa[k] for k in ("content", "desc") if tarefa.get(k) is not None}


# Linha escrita pela Secretária (ou rotina antiga): "Falta você", "Falta de você", "Falta:"
_FALTA = re.compile(r"^[\W_]*falta", re.I | re.M)


def tem_falta(tarefa: dict) -> bool:
    return any(_FALTA.search(str(tarefa.get(k) or "")) for k in ("content", "desc"))


def _esquecer_tarefa(state: dict) -> None:
    """A tarefa saiu do TickTick: o estado esquece o id e o próximo turno abre outra."""
    state.update(task=None, saiu=True, sair=False)


def apagar_tarefa(api: TickTick, state: dict) -> bool:
    """Tira do TickTick a tarefa de uma sessão do terminal que terminou com tudo feito.

    Devolve False se ela continua lá (tem linha "Falta" ou não deu para apagar). Erro vai para
    o log e não sobe; quem chama segue com a atualização normal."""
    task = state["task"]
    try:
        if tem_falta(tarefa_atual(api, task["projectId"], task["id"])):
            log(f"tarefa {task['id']} fica no TickTick: a descrição tem linha \"Falta\"")
            return False
        api.delete_task(task["projectId"], task["id"])
        log(f"tarefa apagada {task['id']} ({state['key']}, tudo feito)")
    except ApiError as e:
        log(f"não apaguei a tarefa {task['id']}: {e}")
        if e.status != 404:
            return False  # o próximo fim de turno tenta de novo
    _esquecer_tarefa(state)
    return True


def sync_state(api: TickTick, state: dict) -> dict:
    """Reconcilia o estado da sessão com o TickTick. Muta e devolve o estado."""
    steps = active_steps(state)
    task = state.get("task")
    # "sair": o turno do terminal acabou com tudo feito. Só sai com o diário já escrito.
    sair = bool(state.get("sair") and steps and all(s["done"] for s in steps) and not state.get("diario_fila"))

    # tarefa anterior concluída e chegou etapa nova pendente: nova tarefa
    # (no MausBot quem abre a tarefa nova é o pedido seguinte no chat, via _novo_ciclo do diário)
    if task and task.get("completed") and any(not s["done"] for s in steps) and not state.get("manter_aberta"):
        state["history"].append(task)
        state["task"] = task = None
        if state["program"] == "claude":
            # Claude mantém as etapas antigas na lista; não repetir as já entregues
            done_ids = {s["id"] for s in steps if s["done"]}
            state["archived"] = sorted(set(state.get("archived") or []) | done_ids)
            steps = active_steps(state)

    if sair and not task:  # o turno acabou antes de a tarefa existir: nem cria
        _esquecer_tarefa(state)
        return state
    if sair and not task.get("completed") and apagar_tarefa(api, state):
        return state

    if not task:
        if len(steps) < MIN_ETAPAS:
            return state
        pid = ensure_project(api)
        body = {"projectId": pid, "title": make_title(state, steps),
                "content": f"{state['program']} · {state.get('cwd') or ''}\nsessão {state.get('session')}",
                "items": items_body(steps, None)}
        try:
            created = api.create_task(body)
        except ApiError as e:
            if e.status in (400, 404):  # lista apagada? procura de novo
                pid = ensure_project(api, refresh=True)
                body["projectId"] = pid
                created = api.create_task(body)
            else:
                raise
        task = {"id": created["id"], "projectId": created.get("projectId", pid),
                "items": [{"id": it.get("id")} for it in created.get("items") or []],
                "completed": False, "title": body["title"]}
        state["task"] = task
        log(f"tarefa criada {task['id']} ({state['key']}, {len(steps)} etapas)")
    else:
        if task.get("completed"):
            return state
        cur = tarefa_atual(api, task["projectId"], task["id"])
        old = cur.get("items") or task.get("items") or []
        body = {"id": task["id"], "projectId": task["projectId"], "items": items_body(steps, old),
                **descricao_de(cur)}
        if state.get("program") == "mausbot" and make_title(state, steps) != task.get("title"):
            body["title"] = task["title"] = make_title(state, steps)  # chat renomeado no app
        upd = api.update_task(task["id"], body) or {}
        task["items"] = [{"id": it.get("id")} for it in (upd.get("items") or [])] or task.get("items")
        log(f"tarefa atualizada {task['id']} ({sum(s['done'] for s in steps)}/{len(steps)})")

    # manter_aberta: o chat do MausBot não tem fim de sessão; a tarefa só fecha quando pedem (fechar)
    # sai_no_fim (sessão do terminal): não conclui; a tarefa sai do TickTick no fim do turno
    if state.get("fechar") or (steps and all(s["done"] for s in steps) and not state.get("manter_aberta")
                               and not state.get("sai_no_fim")):
        api.complete_task(task["projectId"], task["id"])
        task["completed"] = True
        log(f"tarefa concluída {task['id']}")
    return state


# ------------------------------------------------------------------ gancho

def capture(program: str, raw: bytes) -> None:
    if not (os.environ.get("TICKTICK_ETAPAS_CAPTURE") or (STATE_DIR / "capturar").exists()):
        return
    d = STATE_DIR / "capturas"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{program}-{time.time_ns()}.json").write_bytes(raw)


def spawn_sync(key: str) -> None:
    if os.environ.get("TICKTICK_ETAPAS_NO_SPAWN"):
        return
    em_segundo_plano([sys.executable, os.path.abspath(__file__), "sync", key])


def handle_hook(program: str | None, raw: bytes) -> str | None:
    """Processa um payload. Devolve a chave da sessão se precisa sincronizar."""
    try:
        payload = json.loads(raw.decode("utf-8", "replace") or "{}")
    except ValueError:
        log(f"payload não é JSON ({program})")
        return None
    if not isinstance(payload, dict):
        return None
    program = program or detect_program(payload)
    capture(program or "desconhecido", raw)
    if not program:
        return None
    ev = parse_event(program, payload)
    if not ev or not ev.get("session"):
        return None
    key = f"{program}-{ev['session']}"
    path = session_path(key)
    with file_lock(path.with_suffix(".lock"), timeout=3):
        state = read_json(path, None) or new_state(key, program, ev)
        changed = apply_event(state, ev)
        if not changed and state.get("synced_rev") == state.get("rev"):
            return None
        write_json(path, state)
    if state.get("task") or len(active_steps(state)) >= MIN_ETAPAS:
        return key
    return None


def cmd_hook(program: str | None) -> int:
    out = "{}" if program == "agy" else ""
    try:
        raw = sys.stdin.buffer.read(MAX_STDIN)
        key = handle_hook(program, raw)
        if key:
            spawn_sync(key)
    except Exception:
        log("erro no gancho: " + traceback.format_exc(limit=3).replace("\n", " | "))
    if out:
        sys.stdout.write(out + "\n")
    return 0


def cmd_sync(key: str, api: TickTick | None = None) -> int:
    try:
        if api is None:
            token = read_token()
            if not token:
                log(f"sem token em {TOKEN_FILE}; nada sincronizado ({key})")
                return 0
            api = TickTick(token)
        path = session_path(key)
        with file_lock(path.with_suffix(".sync.lock"), timeout=120):
            with file_lock(path.with_suffix(".lock"), timeout=10):
                state = read_json(path, None)
            if not state or state.get("synced_rev") == state.get("rev"):
                return 0
            rev = state["rev"]
            state.pop("saiu", None)
            sync_state(api, state)
            with file_lock(path.with_suffix(".lock"), timeout=10):
                fresh = read_json(path, state)
                fresh["task"], fresh["history"], fresh["archived"] = state["task"], state["history"], state["archived"]
                fresh["synced_rev"] = rev
                if state.get("saiu"):  # a tarefa saiu do TickTick nesta passada
                    if fresh["rev"] == rev:
                        fresh.update(saiu=True, sair=False)
                    else:  # chegou turno novo no meio: a próxima tarefa nasce sem o que já saiu
                        foi = {(s["id"], s["text"]) for s in state["steps"] if s["done"]}
                        fresh["steps"] = [s for s in fresh["steps"] if (s["id"], s["text"]) not in foi]
                write_json(path, fresh)
            if fresh["rev"] != rev:  # chegou coisa nova enquanto sincronizava
                spawn_sync(key)
    except Exception as e:
        log(f"erro no sync {key}: {e} | " + traceback.format_exc(limit=2).replace("\n", " | "))
    return 0


# ------------------------------------------------------------------ CLI manual

def _manual_path(tid: str) -> Path:
    return STATE_DIR / "manuais" / f"{_safe_name(tid)}.json"


def _api_or_die() -> TickTick:
    token = read_token()
    if not token:
        print(f"erro: token não encontrado em {TOKEN_FILE}", file=sys.stderr)
        raise SystemExit(2)
    return TickTick(token)


def cmd_iniciar(titulo: str, etapas: str) -> int:
    steps = [s.strip() for s in etapas.split(";") if s.strip()]
    if not steps:
        print("erro: nenhuma etapa", file=sys.stderr)
        return 2
    api = _api_or_die()
    pid = ensure_project(api)
    t = api.create_task({"projectId": pid, "title": titulo,
                         "items": items_body([{"text": s, "done": False} for s in steps], None)})
    write_json(_manual_path(t["id"]), {"id": t["id"], "projectId": t.get("projectId", pid), "created": _now()})
    log(f"manual: tarefa criada {t['id']}")
    print(t["id"])
    return 0


def _manual_pid(api: TickTick, tid: str) -> str:
    m = read_json(_manual_path(tid), {})
    if m.get("projectId"):
        return m["projectId"]
    for f in sessions_dir().glob("*.json"):
        st = read_json(f, {})
        for t in [st.get("task")] + list(st.get("history") or []):
            if t and t.get("id") == tid:
                return t["projectId"]
    return ensure_project(api)


def cmd_etapa(tid: str, n: int, feita: bool) -> int:
    api = _api_or_die()
    pid = _manual_pid(api, tid)
    t = tarefa_atual(api, pid, tid)
    items = t.get("items") or []
    if not 1 <= n <= len(items):
        print(f"erro: etapa {n} fora do intervalo (1..{len(items)})", file=sys.stderr)
        return 2
    items[n - 1]["status"] = 1 if feita else 0
    api.update_task(tid, {"id": tid, "projectId": pid, "items": items, **descricao_de(t)})
    if items and all(it.get("status") == 1 for it in items):
        api.complete_task(pid, tid)
        print("todas as etapas feitas: tarefa concluída")
    return 0


def cmd_conferir() -> int:
    """Confere o token e a lista "🤖 Em andamento" (cria se faltar). Usado pelo prompt 4 do kit."""
    api = _api_or_die()
    pid = ensure_project(api)
    print(f"ok: token aceito; lista {NOME_LISTA!r} (id {pid})")
    return 0


def cmd_concluir(tid: str) -> int:
    api = _api_or_die()
    api.complete_task(_manual_pid(api, tid), tid)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="ticktick-etapas", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("hook", help="processa payload de gancho (stdin)")
    h.add_argument("programa", nargs="?", choices=["claude", "codex", "agy"])
    s = sub.add_parser("sync", help=argparse.SUPPRESS)
    s.add_argument("chave")
    i = sub.add_parser("iniciar", help="cria tarefa com checklist; imprime o id")
    i.add_argument("--titulo", required=True)
    i.add_argument("--etapas", required=True, help='separadas por ";"')
    e = sub.add_parser("etapa", help="marca a etapa n (1 = primeira)")
    e.add_argument("id")
    e.add_argument("n", type=int)
    g = e.add_mutually_exclusive_group()
    g.add_argument("--feita", action="store_true", default=True)
    g.add_argument("--desfeita", action="store_true")
    c = sub.add_parser("concluir", help="conclui a tarefa")
    c.add_argument("id")
    sub.add_parser("conferir", help="confere o token e a lista do TickTick")
    a = ap.parse_args(argv)

    if a.cmd == "hook":
        return cmd_hook(a.programa)
    if a.cmd == "sync":
        return cmd_sync(a.chave)
    try:
        if a.cmd == "iniciar":
            return cmd_iniciar(a.titulo, a.etapas)
        if a.cmd == "etapa":
            return cmd_etapa(a.id, a.n, not a.desfeita)
        if a.cmd == "concluir":
            return cmd_concluir(a.id)
        if a.cmd == "conferir":
            return cmd_conferir()
    except ApiError as ex:
        log(f"manual {a.cmd}: {ex}")
        print(f"erro: {ex}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
