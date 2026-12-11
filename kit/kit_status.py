#!/usr/bin/env python3
"""kit-status: o que o kit agendou neste computador (só leitura).

Mostra o agendamento e a última medição do ciclo diário, além do diagnóstico do MausBot e da
versão do ai-memory quando os comandos estão disponíveis.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
CICLO = "kit-ciclo-diario"


def rodar(*cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"(não consegui rodar {cmd[0]}: {e})"


def main() -> int:
    print("Agendamentos do kit:")
    if sys.platform == "darwin":
        linhas = [ln for ln in rodar("launchctl", "list").splitlines() if ln.split()[-1:] == [CICLO]]
        print("\n".join(linhas) or "  ciclo diário não carregado no launchd")
    elif sys.platform == "win32":
        print(rodar("schtasks", "/Query", "/TN", CICLO, "/FO", "LIST"))
    else:
        print(rodar("systemctl", "--user", "list-timers", "--all", "--no-pager", f"{CICLO}.timer"))
    inst = HOME / ".config/kit-mausbot/instalado.json"
    if inst.exists():
        d = json.loads(inst.read_text(encoding="utf-8"))
        print(f"\nInstalado em {d.get('quando')} ({d.get('sistema')}): {len(d.get('arquivos', []))} arquivos.")
    base = HOME / ".local/state/ciclo-diario"
    dias = sorted(p for p in base.glob("20*") if p.is_dir()) if base.exists() else []
    if dias:
        st = dias[-1] / "status.json"
        print(f"\nÚltima medição: {dias[-1].name} · " + (st.read_text(encoding="utf-8").strip() if st.exists() else "sem status.json"))
    else:
        print("\nO ciclo diário ainda não rodou.")
    for comando, argumento in (("openmausbot", "doctor"), ("ai-memory", "--version")):
        if (exe := shutil.which(comando)):
            print(f"\n{comando} {argumento}:")
            print(rodar(exe, argumento))
    return 0


if __name__ == "__main__":
    sys.exit(main())
