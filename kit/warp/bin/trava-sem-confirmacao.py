#!/usr/bin/env python3
"""Trava das sessões sem confirmação (warp-sessao): gancho PreToolUse do Claude Code.

Roda mesmo com --dangerously-skip-permissions. Bloqueia o que sai do computador ou mexe no que está
no ar: push, PR/merge no GitHub, deploy, publicar pacote, apagar container ou volume, Supabase em
produção e parar serviço. Saída 2 = bloqueado (o motivo volta para o modelo).

Regras suas, a mais: ~/.config/kit-mausbot/trava-extra.txt, uma por linha no formato
    <expressão regular><TAB><motivo>
(ex.: um container ou serviço seu que nunca pode ser derrubado). Linhas com # são comentários.
"""
import json
import os
import re
import sys
from pathlib import Path

REGRAS = [
    (r"\bgit\s+((-C|-c)\s+\S+\s+)*push\b", "push fica para o dono"),
    (r"\bgh\s+(pr\s+(create|merge|edit|close|reopen|ready|review|comment)|release\s+(create|upload|delete|edit)"
     r"|repo\s+(create|delete|edit|rename|archive)|workflow\s+(run|enable|disable)|secret|variable|issue\s+(create|comment|close|edit))\b",
     "GitHub (PR, merge, release) fica para o dono"),
    (r"\bgh\s+api\b[^;&|\n]*(\s-X\s*(POST|PUT|PATCH|DELETE)|--method|\s-[fF]\s)", "escrita na API do GitHub fica para o dono"),
    (r"\bdocker\s+(volume\s+(rm|prune)|system\s+prune|rm\s+-f)\b", "apagar container ou volume"),
    (r"\bdocker\s+compose\b[^;&|\n]*\b(down|rm)\b", "derrubar containers"),
    (r"\b(vercel|netlify|flyctl|fly)\b[^;&|\n]*\b(deploy|--prod)\b", "deploy fica para o dono"),
    (r"\b(npm|pnpm|yarn|bun)\s+publish\b", "publicar pacote fica para o dono"),
    (r"\bsupabase\s+(db\s+push|functions\s+deploy|secrets)\b", "Supabase em produção fica para o dono"),
    (r"\bsystemctl\b[^;&|\n]*\b(stop|restart|disable)\b", "parar serviço do computador"),
    (r"\blaunchctl\s+(bootout|unload|disable|kill)\b", "parar serviço do computador"),
    (r"\b(Stop-Service|Stop-Process|Unregister-ScheduledTask)\b|\bschtasks\b[^;&|\n]*/(Delete|End)\b",
     "parar serviço do computador"),
]

EXTRA = Path(os.environ.get("KIT_TRAVA_EXTRA", Path.home() / ".config/kit-mausbot/trava-extra.txt"))


def regras():
    out = list(REGRAS)
    try:
        for ln in EXTRA.read_text(encoding="utf-8").splitlines():
            if ln.strip() and not ln.lstrip().startswith("#") and "\t" in ln:
                padrao, motivo = ln.split("\t", 1)
                out.append((padrao, motivo.strip() or "regra sua"))
    except OSError:
        pass
    return out


def main() -> None:
    try:
        ev = json.load(sys.stdin)
    except Exception:
        return
    if ev.get("tool_name") not in ("Bash", "PowerShell"):
        return
    cmd = str((ev.get("tool_input") or {}).get("command", ""))
    for padrao, motivo in regras():
        try:
            achou = re.search(padrao, cmd)
        except re.error:
            continue
        if achou:
            print(f"Bloqueado pela trava da sessão sem confirmação: {motivo}. "
                  "Não tente de outro jeito; anote no RESULTADO.md como passo que falta para o dono.",
                  file=sys.stderr)
            sys.exit(2)


if __name__ == "__main__":
    main()
