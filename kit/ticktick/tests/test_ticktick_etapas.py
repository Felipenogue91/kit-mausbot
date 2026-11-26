"""Testes do ticktick-etapas. Rodar: python3 -m unittest discover -s tests -v

Usam payloads reais capturados (tests/fixtures) e um servidor falso da API do
TickTick em localhost. Nada aqui fala com a API de verdade.
"""
import importlib
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(ROOT))

FAKE_TOKEN = "tok-SEGREDO-123"


def fixtures(prog):
    fx = [json.loads(p.read_text()) for p in sorted((FIX / prog).glob("*.json"))]
    tr = FIX / prog / "transcript.jsonl"  # transcript de exemplo (o do payload apontava para a máquina de origem)
    if tr.exists():
        for f in fx:
            f["transcript_path"] = str(tr)
    return fx


class FakeTickTick:
    """Servidor mínimo que imita os endpoints usados da Open API."""

    def __init__(self):
        self.projects = {}
        self.tasks = {}
        self.calls = []
        self.auth_seen = set()
        fake = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _body(self):
                n = int(self.headers.get("Content-Length") or 0)
                return json.loads(self.rfile.read(n)) if n else None

            def _send(self, code, obj=None):
                data = b"" if obj is None else json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def _route(self, method):
                fake.auth_seen.add(self.headers.get("Authorization"))
                body = self._body() if method == "POST" else None
                p = self.path.replace("/open/v1", "")
                fake.calls.append((method, p, body))
                parts = [x for x in p.split("/") if x]
                if p == "/project" and method == "GET":
                    return self._send(200, list(fake.projects.values()))
                if p == "/project" and method == "POST":
                    pid = "p" + uuid.uuid4().hex[:8]
                    fake.projects[pid] = {"id": pid, "name": body["name"]}
                    return self._send(200, fake.projects[pid])
                if p == "/task" and method == "POST":
                    if body["projectId"] not in fake.projects:
                        return self._send(404, {"errorMessage": "no project"})
                    tid = "t" + uuid.uuid4().hex[:8]
                    items = [{**it, "id": "i" + uuid.uuid4().hex[:6]} for it in body.get("items", [])]
                    fake.tasks[tid] = {**body, "id": tid, "items": items, "status": 0}
                    return self._send(200, fake.tasks[tid])
                if len(parts) == 2 and parts[0] == "task" and method == "POST":
                    t = fake.tasks[parts[1]]
                    items = [{**it, "id": it.get("id") or "i" + uuid.uuid4().hex[:6]} for it in body.get("items", [])]
                    # pior caso: o update troca a descrição inteira (campo omitido é apagado)
                    t.pop("content", None)
                    t.pop("desc", None)
                    t.update({k: v for k, v in body.items() if k != "items"})
                    t["items"] = items
                    return self._send(200, t)
                if len(parts) == 4 and parts[0] == "project" and parts[2] == "task":
                    t = fake.tasks.get(parts[3])
                    if not t:
                        return self._send(404, {})
                    if method == "GET":
                        return self._send(200, t)
                    if method == "DELETE":
                        del fake.tasks[parts[3]]
                        return self._send(200)
                if len(parts) == 5 and parts[4] == "complete":
                    fake.tasks[parts[3]]["status"] = 2
                    return self._send(200)
                return self._send(400, {"path": p})

            def do_GET(self):
                self._route("GET")

            def do_POST(self):
                self._route("POST")

            def do_DELETE(self):
                self._route("DELETE")

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.httpd.server_port}/open/v1"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        os.environ["TICKTICK_ETAPAS_STATE_DIR"] = str(t / "state")
        os.environ["TICKTICK_ETAPAS_TOKEN_FILE"] = str(t / "token")
        os.environ["TICKTICK_ETAPAS_NO_SPAWN"] = "1"
        os.environ["TICKTICK_ETAPAS_DIARIO_DIR"] = str(t / "diario")  # nunca o vault de verdade
        os.environ.pop("TICKTICK_ETAPAS_CAPTURE", None)
        # perfil de teste: fuso fixo (UTC-3, sem horário de verão) e nunca o perfil de verdade
        (t / "perfil.toml").write_text('[dono]\nfuso = "America/Sao_Paulo"\n', encoding="utf-8")
        os.environ["KIT_MAUSBOT_PERFIL"] = str(t / "perfil.toml")
        (t / "token").write_text(FAKE_TOKEN + "\n")
        import ticktick_etapas
        self.m = importlib.reload(ticktick_etapas)
        self.fake = FakeTickTick()
        self.api = self.m.TickTick(FAKE_TOKEN, base=self.fake.url, timeout=5)

    def tearDown(self):
        self.fake.close()
        self.tmp.cleanup()
        for k in ("TICKTICK_ETAPAS_STATE_DIR", "TICKTICK_ETAPAS_TOKEN_FILE", "TICKTICK_ETAPAS_NO_SPAWN",
                  "TICKTICK_ETAPAS_DIARIO_DIR", "KIT_MAUSBOT_PERFIL"):
            os.environ.pop(k, None)

    def feed(self, program, payload):
        return self.m.handle_hook(program, json.dumps(payload).encode())

    def sync(self, key):
        path = self.m.session_path(key)
        st = json.loads(path.read_text())
        self.m.sync_state(self.api, st)
        st["synced_rev"] = st["rev"]
        path.write_text(json.dumps(st))
        return st

    def run_flow(self, program):
        """Alimenta os payloads reais um a um, sincronizando após cada um."""
        key = None
        for p in fixtures(program):
            k = self.feed(program, p)
            key = k or key
            if k:
                self.sync(k)
        return key


class TestParse(Base):
    def test_detect(self):
        self.assertEqual(self.m.detect_program(fixtures("claude")[0]), "claude")
        self.assertEqual(self.m.detect_program(fixtures("codex")[0]), "codex")
        self.assertEqual(self.m.detect_program(fixtures("agy")[0]), "agy")

    def test_claude_create_update(self):
        f = fixtures("claude")
        ev = self.m.parse_event("claude", f[0])
        self.assertEqual((ev["kind"], ev["step_id"], ev["text"]), ("create", "1", "passo um"))
        ev = self.m.parse_event("claude", f[-1])
        self.assertEqual((ev["kind"], ev["step_id"], ev["status"]), ("update", "3", "completed"))

    def test_codex_plan(self):
        ev = self.m.parse_event("codex", fixtures("codex")[-1])
        self.assertEqual(ev["kind"], "replace")
        self.assertEqual([s["text"] for s in ev["steps"]], ["passo um", "passo dois", "passo tres"])
        self.assertTrue(all(s["done"] for s in ev["steps"]))
        self.assertEqual(ev["session"], "00000005-0000-4000-8000-000000000005")

    def test_agy_steps(self):
        ev = self.m.parse_event("agy", fixtures("agy")[1])
        self.assertEqual([s["done"] for s in ev["steps"]], [True, False, False])
        self.assertEqual(ev["session"], "00000001-0000-4000-8000-000000000001")
        self.assertTrue(ev["prompt"].startswith("Use your step tracking tool"))

    def test_other_tools_ignored(self):
        p = dict(fixtures("claude")[0], tool_name="Bash", tool_input={"command": "ls"})
        self.assertIsNone(self.feed("claude", p))
        self.assertIsNone(self.feed(None, {"tool_name": "Read"}))
        self.assertIsNone(self.feed("codex", b"lixo" and {"x": 1}))

    def test_clean_prompt(self):
        self.assertEqual(self.m.clean_prompt("<context>\nA dona quer X.\n</context>"), "A dona quer X.")
        self.assertEqual(self.m.clean_prompt("## Corrigir o login\nmais"), "Corrigir o login")


class TestFlow(Base):
    def check_done(self, program):
        key = self.run_flow(program)
        self.assertIsNotNone(key)
        st = json.loads(self.m.session_path(key).read_text())
        task = self.fake.tasks[st["task"]["id"]]
        proj = self.fake.projects[task["projectId"]]
        self.assertEqual(proj["name"], "🤖 Em andamento")
        self.assertEqual([i["title"] for i in task["items"]], ["passo um", "passo dois", "passo tres"])
        self.assertTrue(all(i["status"] == 1 for i in task["items"]))
        self.assertEqual(task["status"], 2, "tarefa deveria estar concluída")
        self.assertEqual(len(self.fake.tasks), 1, "só uma tarefa por sessão")
        self.assertEqual(self.fake.auth_seen, {"Bearer " + FAKE_TOKEN})
        return task

    def test_claude_flow(self):
        task = self.check_done("claude")
        self.assertTrue(task["title"].startswith("🟠 sandbox-claude: Use your todo/task tracking tool"))

    def test_codex_flow(self):
        task = self.check_done("codex")
        self.assertTrue(task["title"].startswith("🟢 sandbox-codex: "))

    def test_agy_flow(self):
        task = self.check_done("agy")
        self.assertTrue(task["title"].startswith("🔵 sandbox-agy: Use your step tracking tool"))

    def test_claude_waits_for_second_step(self):
        f = fixtures("claude")
        self.assertIsNone(self.feed("claude", f[0]), "uma etapa só não dispara")
        self.assertIsNotNone(self.feed("claude", f[1]))

    def test_single_step_plan_ignored(self):
        p = fixtures("codex")[0]
        p = dict(p, tool_input={"plan": [{"step": "só um", "status": "in_progress"}]})
        self.assertIsNone(self.feed("codex", p))
        self.assertEqual(self.fake.calls, [])

    def test_progress_marks_items(self):
        f = fixtures("codex")
        key = self.feed("codex", f[0])
        self.sync(key)
        self.feed("codex", f[1])
        st = self.sync(key)
        items = self.fake.tasks[st["task"]["id"]]["items"]
        self.assertEqual([i["status"] for i in items], [1, 0, 0])
        self.assertEqual(self.fake.tasks[st["task"]["id"]]["status"], 0)

    def test_new_steps_appended(self):
        f = fixtures("codex")
        key = self.feed("codex", f[1])
        st = self.sync(key)
        tid = st["task"]["id"]
        old_ids = [i["id"] for i in self.fake.tasks[tid]["items"]]
        plan = f[1]["tool_input"]["plan"] + [{"step": "passo quatro", "status": "pending"}]
        self.feed("codex", dict(f[1], tool_input={"plan": plan}))
        self.sync(key)
        items = self.fake.tasks[tid]["items"]
        self.assertEqual([i["title"] for i in items][-1], "passo quatro")
        self.assertEqual([i["id"] for i in items][:3], old_ids, "reaproveita os ids das etapas")

    def test_new_plan_after_completion_creates_new_task(self):
        self.run_flow("claude")
        base = fixtures("claude")[0]
        for i, s in ((4, "outro a"), (5, "outro b")):
            p = dict(base, tool_input={"subject": s}, tool_response={"task": {"id": str(i), "subject": s}})
            k = self.feed("claude", p)
            if k:
                st = self.sync(k)
        self.assertEqual(len(self.fake.tasks), 2)
        new = self.fake.tasks[st["task"]["id"]]
        self.assertEqual([i["title"] for i in new["items"]], ["outro a", "outro b"])

    def test_project_recreated_if_deleted(self):
        key = self.run_flow("codex")
        self.fake.projects.clear()
        st = json.loads(self.m.session_path(key).read_text())
        st["task"] = None
        st["rev"] += 1
        self.m.session_path(key).write_text(json.dumps(st))
        self.sync(key)
        self.assertEqual([p["name"] for p in self.fake.projects.values()], ["🤖 Em andamento"])

    def test_existing_project_reused(self):
        self.fake.projects["pX"] = {"id": "pX", "name": "🤖 Em andamento"}
        self.run_flow("agy")
        self.assertEqual(list(self.fake.projects), ["pX"])


class TestDescricao(Base):
    """A descrição da tarefa é onde outra pessoa escreve ("Falta você: …"): o sync não toca."""
    NOTA = "Falta você: escolher o login automático\nsegunda linha, com acento: ação"

    def anotar(self, tid):
        self.fake.tasks[tid].update(content=self.NOTA, desc="anotação no checklist")

    def conferir(self, tid):
        t = self.fake.tasks[tid]
        self.assertEqual((t.get("content"), t.get("desc")), (self.NOTA, "anotação no checklist"))

    def test_gancho_preserva_ao_atualizar_e_concluir(self):
        f = fixtures("codex")
        key = self.feed("codex", f[0])
        tid = self.sync(key)["task"]["id"]
        self.anotar(tid)
        for p in f[1:]:
            self.feed("codex", p)
            self.sync(key)
            self.conferir(tid)
        self.assertEqual(self.fake.tasks[tid]["status"], 2)

    def test_descricao_apagada_por_outra_pessoa_nao_volta(self):
        f = fixtures("codex")
        key = self.feed("codex", f[0])
        tid = self.sync(key)["task"]["id"]
        self.fake.tasks[tid]["content"] = ""
        self.feed("codex", f[1])
        self.sync(key)
        self.assertEqual(self.fake.tasks[tid]["content"], "")

    def test_sem_ler_a_tarefa_nao_atualiza(self):
        f = fixtures("codex")
        key = self.feed("codex", f[0])
        tid = self.sync(key)["task"]["id"]
        self.anotar(tid)
        self.api.get_task = lambda *a: None
        self.feed("codex", f[1])
        with self.assertRaises(self.m.ApiError):
            self.sync(key)
        self.conferir(tid)

    def test_etapa_manual_preserva(self):
        self.m.cmd_iniciar.__globals__["_api_or_die"] = lambda: self.api
        sys_stdout, sys.stdout = sys.stdout, io.StringIO()
        try:
            self.m.cmd_iniciar("Teste", "a;b")
            tid = sys.stdout.getvalue().strip()
        finally:
            sys.stdout = sys_stdout
        self.anotar(tid)
        self.assertEqual(self.m.cmd_etapa(tid, 1, True), 0)
        self.conferir(tid)


class TestHookProcess(Base):
    """Roda o script de verdade como o gancho roda."""

    def run_hook(self, program, payload, extra_env=None):
        env = dict(os.environ)
        env.pop("TICKTICK_ETAPAS_NO_SPAWN", None)
        env.update(extra_env or {})
        t0 = time.monotonic()
        r = subprocess.run([sys.executable, str(ROOT / "ticktick_etapas.py"), "hook", program],
                           input=payload if isinstance(payload, bytes) else json.dumps(payload).encode(),
                           capture_output=True, env=env, timeout=10)
        return r, time.monotonic() - t0

    def test_exit_zero_and_fast_on_garbage(self):
        for prog in ("claude", "codex", "agy"):
            r, dt = self.run_hook(prog, b"\x00 isto nao e json")
            self.assertEqual(r.returncode, 0)
            self.assertLess(dt, 2.0)
        self.assertEqual(r.stdout.strip(), b"{}")  # agy espera JSON

    def test_hook_returns_before_network(self):
        # API inalcançável: o gancho tem que voltar rápido mesmo assim
        f = fixtures("codex")
        r, dt = self.run_hook("codex", f[0])
        self.assertEqual(r.returncode, 0)
        self.assertLess(dt, 2.0)
        self.assertEqual(r.stdout, b"")

    def test_background_sync_end_to_end(self):
        env = {"TICKTICK_ETAPAS_API_BASE": self.fake.url}
        for p in fixtures("agy"):
            r, _ = self.run_hook("agy", p, env)
            self.assertEqual(r.returncode, 0)
        deadline = time.time() + 15
        while time.time() < deadline:
            if self.fake.tasks and all(t["status"] == 2 for t in self.fake.tasks.values()):
                break
            time.sleep(0.2)
        self.assertEqual(len(self.fake.tasks), 1)
        t = next(iter(self.fake.tasks.values()))
        self.assertEqual(t["status"], 2)
        self.assertTrue(all(i["status"] == 1 for i in t["items"]))
        log = (Path(os.environ["TICKTICK_ETAPAS_STATE_DIR"]) / "log").read_text()
        self.assertNotIn(FAKE_TOKEN, log)

    def test_token_never_logged_on_error(self):
        env = {"TICKTICK_ETAPAS_API_BASE": "http://127.0.0.1:9/open/v1"}
        for p in fixtures("codex")[:2]:
            self.run_hook("codex", p, env)
        time.sleep(2.5)
        state = Path(os.environ["TICKTICK_ETAPAS_STATE_DIR"])
        log = (state / "log").read_text()
        self.assertIn("erro no sync", log)
        for f in state.rglob("*"):
            if f.is_file():
                self.assertNotIn(FAKE_TOKEN, f.read_text(errors="replace"), f)


class TestCli(Base):
    def test_manual_cli(self):
        os.environ["TICKTICK_ETAPAS_API_BASE"] = self.fake.url
        try:
            m = importlib.reload(self.m)
            out = io.StringIO()
            sys_stdout, sys.stdout = sys.stdout, out
            try:
                self.assertEqual(m.main(["iniciar", "--titulo", "Teste", "--etapas", "a; b ;c"]), 0)
            finally:
                sys.stdout = sys_stdout
            tid = out.getvalue().strip()
            t = self.fake.tasks[tid]
            self.assertEqual([i["title"] for i in t["items"]], ["a", "b", "c"])
            self.assertEqual(m.main(["etapa", tid, "2", "--feita"]), 0)
            self.assertEqual([i["status"] for i in self.fake.tasks[tid]["items"]], [0, 1, 0])
            self.assertEqual(m.main(["etapa", tid, "9"]), 2)
            self.assertEqual(m.main(["concluir", tid]), 0)
            self.assertEqual(self.fake.tasks[tid]["status"], 2)
        finally:
            os.environ.pop("TICKTICK_ETAPAS_API_BASE", None)


if __name__ == "__main__":
    unittest.main()


class FakeMsvcrt:
    """Imita o msvcrt.locking do Windows (trava do primeiro byte) usando flock, para testar o caminho do Windows."""
    LK_NBLCK, LK_UNLCK = 2, 0

    def __init__(self):
        import fcntl
        self._fcntl = fcntl
        self.chamadas = []

    def locking(self, fd, modo, n):
        self.chamadas.append((modo, n, os.lseek(fd, 0, os.SEEK_CUR)))
        if modo == self.LK_NBLCK:
            try:
                self._fcntl.flock(fd, self._fcntl.LOCK_EX | self._fcntl.LOCK_NB)
            except BlockingIOError:
                raise PermissionError(13, "Permission denied")  # o que o Windows devolve
        else:
            self._fcntl.flock(fd, self._fcntl.LOCK_UN)


@unittest.skipIf(os.name == "nt", "no Windows o msvcrt de verdade é usado")
class TestTravaWindows(Base):
    def setUp(self):
        super().setUp()
        self.fake_ms = FakeMsvcrt()
        self.m.fcntl, self.m.msvcrt = None, self.fake_ms

    def test_trava_exclusiva_e_timeout(self):
        lock = Path(self.tmp.name) / "x.lock"
        with self.m.file_lock(lock):
            with self.assertRaises(TimeoutError):
                with self.m.file_lock(lock, timeout=0.2):
                    pass
        with self.m.file_lock(lock, timeout=0.2):  # solta: pega de novo
            pass
        modos = [c[0] for c in self.fake_ms.chamadas]
        self.assertIn(FakeMsvcrt.LK_UNLCK, modos)
        self.assertTrue(all(c[1] == 1 and c[2] == 0 for c in self.fake_ms.chamadas), "sempre 1 byte no início")

    def test_sem_timeout_espera_quem_esta_com_a_trava(self):
        import threading
        lock = Path(self.tmp.name) / "y.lock"
        ordem = []
        segura = threading.Event()

        def outro():
            with self.m.file_lock(lock):
                segura.set()
                time.sleep(0.3)
                ordem.append("outro")

        th = threading.Thread(target=outro)
        th.start()
        segura.wait(2)
        with self.m.file_lock(lock):  # timeout=None: espera em laço no Windows
            ordem.append("eu")
        th.join()
        self.assertEqual(ordem, ["outro", "eu"])


class TestPerfil(Base):
    def test_diario_desligado_com_pasta_vazia(self):
        os.environ.pop("TICKTICK_ETAPAS_DIARIO_DIR")
        (Path(self.tmp.name) / "perfil.toml").write_text('[diario]\npasta = ""\n', encoding="utf-8")
        import ticktick_diario
        d = importlib.reload(ticktick_diario)
        self.assertIsNone(d.diario_dir())
        self.assertFalse(d.diario_ligado())

    def test_diario_e_fuso_do_perfil(self):
        os.environ.pop("TICKTICK_ETAPAS_DIARIO_DIR")
        pasta = Path(self.tmp.name) / "notas" / "diario"
        (Path(self.tmp.name) / "perfil.toml").write_text(
            f'[dono]\nfuso = "Asia/Tokyo"\n[diario]\npasta = "{pasta.as_posix()}"\n', encoding="utf-8")
        import ticktick_diario
        d = importlib.reload(ticktick_diario)
        self.assertEqual(d.diario_dir(), pasta)
        self.assertEqual(str(d.FUSO), "Asia/Tokyo")

    def test_fuso_invalido_cai_no_do_computador(self):
        (Path(self.tmp.name) / "perfil.toml").write_text('[dono]\nfuso = "Lugar/Nenhum"\n', encoding="utf-8")
        import ticktick_diario
        d = importlib.reload(ticktick_diario)
        import datetime
        self.assertIsInstance(d.FUSO, datetime.tzinfo)
