"""Sem rede ou conta. As únicas chamadas ao servidor são à CLI simulada."""
import os
from pathlib import Path
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]


def rodar(tmp_path, acao, pasta="dados", **env):
    script = (ROOT/"maquina/ponte.sh").read_text().replace("/proc/", str(tmp_path)+"/proc/")
    return subprocess.run(["bash", "-c", script, "ponte", acao, pasta], cwd=tmp_path,
                          text=True, capture_output=True, timeout=4,
                          env=dict(os.environ, HOME=str(tmp_path), PATH=str(tmp_path)+":/usr/bin:/bin",
                                   WSL_DISTRO_NAME="Ubuntu-MausBot", **env))


@pytest.fixture
def lab(tmp_path):
    for cmd, body in {
        "id": "echo maus",
        "systemctl": """case "$*" in
            *is-active*) test -f ativo ;;
            *ControlGroup*) echo /user/kit-mausbot-ponte.service ;;
            *MainPID*) echo 12 ;;
            *stop*) mv ativo inativo ;;
        esac""",
        "ss": """if [ -f ativo ] || [ -n "$OCUPADA" ]; then
            echo "LISTEN 0 511 ${IP:-127.0.0.1}:18765 *:* users:(pid=13,fd=42)"
        fi""",
        "systemd-run": 'echo "$@" >> partidas; touch ativo',
        "openmausbot": 'echo "$@" >> comandos; echo "${CLIENTE-MausBot on Windows  admin}"',
    }.items():
        arquivo = tmp_path/cmd
        arquivo.write_text("#!/bin/bash\n"+body+"\n")
        arquivo.chmod(0o755)
    for pid in ("12", "13"):
        (tmp_path/"proc"/pid).mkdir(parents=True)
    (tmp_path/"proc/13/cgroup").write_text("0::/user/kit-mausbot-ponte.service\n")
    (tmp_path/"proc/12/cmdline").write_bytes(b"serve\0--data-dir\0"+os.fsencode(tmp_path/"dados")+b"\0")
    return tmp_path


def test_ciclo(lab):
    for acao in ("Instalar", "Abrir", "Abrir", "Conferir", "Parear"):
        r = rodar(lab, acao)
        assert r.returncode == 0, r.stderr
    partidas = (lab/"partidas").read_text().splitlines()
    assert len(partidas) == 1
    assert "serve --local --port 18765 --data-dir" in partidas[0]
    assert "--relay" not in partidas[0] and "--lan" not in partidas[0]
    assert "pair --port 18765" in (lab/"comandos").read_text()
    assert rodar(lab, "Conferir", CLIENTE="nenhum").returncode != 0
    for _ in range(2):
        assert rodar(lab, "Desfazer").returncode == 0
    assert (lab/"dados").is_dir() and not (lab/"ativo").exists()


def test_nao_pareia_outro_servidor(lab):
    assert rodar(lab, "Instalar", OCUPADA="sim").returncode != 0
    assert not (lab/"partidas").exists()
    (lab/"ativo").touch()
    assert rodar(lab, "Parear", IP="0.0.0.0").returncode != 0
    assert rodar(lab, "Parear", "outra").returncode != 0
    assert rodar(lab, "Parear", "../dados").returncode != 0
    (lab/"proc/13/cgroup").write_text("0::/outro\n")
    assert rodar(lab, "Parear").returncode != 0
    assert not (lab/"comandos").exists()
