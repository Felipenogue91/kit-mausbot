#!/usr/bin/env python3
"""kit-status: o que o kit agendou neste computador (só leitura).

Linux: timers kit-* do systemd do usuário. Mac: agentes kit-* do launchd. Windows: tarefas kit-* do
Agendador de Tarefas. Mostra também a última medição do ciclo diário.
"""
import json
import subprocess
import sys
from pathlib import Path

HOME = Path.home()
NOMES = ["kit-ciclo-diario", "kit-ticktick-mausbot"]


def rodar(*cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"(não consegui rodar {cmd[0]}: {e})"


def main() -> int:
    print("Agendamentos do kit:")
    if sys.platform == "darwin":
        linhas = [ln for ln in rodar("launchctl", "list").splitlines() if "kit-" in ln]
        print("\n".join(linhas) or "  nenhum agente kit-* carregado no launchd")
    elif sys.platform == "win32":
        for n in NOMES:
            print(rodar("schtasks", "/Query", "/TN", n, "/FO", "LIST"))
    else:
        print(rodar("systemctl", "--user", "list-timers", "--all", "--no-pager", "kit-*"))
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
    return 0


if __name__ == "__main__":
    sys.exit(main())
