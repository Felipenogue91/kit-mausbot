"""Exercita o plano de versões e a trava sem tocar na instalação local."""
import subprocess
from pathlib import Path

import pytest
import yaml

MAQUINA = Path(__file__).resolve().parents[1] / "maquina"


@pytest.mark.parametrize("numero,minimo,esperado", [
    ("v22.14.0", "24.14.0", "atualizar"),
    ("v24.14.0", "24.14.0", "usar"),
    ("v26.0.1", "24.14.0", "usar"),
    ("0.1.99", "0.1.208", "atualizar"),
    ("0.1.209", "0.1.208", "usar"),
    ("0.2.0", "0.1.208", "usar"),
    ("", "0.1.208", "perguntar"),
    ("erro", "24.14.0", "perguntar"),
])
def test_comparacao(numero, minimo, esperado):
    script = (MAQUINA / "versoes.sh").read_text().split("for ferramenta in")[0]
    resultado = subprocess.check_output(
        ["bash", "-c", script + 'decidir /teste "$1" "$2"', "teste", numero, minimo], text=True)
    assert resultado.strip() == esperado


def test_atalhos_concorrentes(tmp_path):
    import os
    import time
    script = (MAQUINA / "abrir.sh").read_text()
    programa = tmp_path / "app"
    programa.write_text('#!/bin/bash\necho abriu >> "$HOME/log"\nsleep 1\n')
    programa.chmod(0o755)
    cmd = ["bash", "-c", script.replace("/opt/OpenMausBot/openmausbot", str(programa))]
    env = dict(os.environ, HOME=str(tmp_path))
    with subprocess.Popen(cmd, env=env) as primeiro:
        for _ in range(60):
            if (tmp_path / "log").exists():
                break
            time.sleep(.01)
        subprocess.run(cmd, env=env, check=True)
        assert primeiro.wait() == 0
    assert (tmp_path / "log").read_text() == "abriu\n"
    subprocess.run(cmd, env=env, check=True)
    assert (tmp_path / "log").read_text() == "abriu\nabriu\n"


@pytest.mark.parametrize("consentimento,retorno", [("nenhuma", 2), ("desktop", 2), ("node", 0)])
def test_atualizacao_seletiva(tmp_path, consentimento, retorno):
    """Troca somente as operações de escrita por marcadores do que seria alterado."""
    import os
    import shutil
    if not shutil.which("ansible-playbook"):
        pytest.skip("Ansible ausente")
    tarefas = yaml.safe_load((MAQUINA / "base.yml").read_text())[0]["tasks"]
    simulacao = [t for t in tarefas if t["name"].startswith(("Separar Node", "Exigir autorização"))]
    for tarefa in tarefas:
        if "plano_" in tarefa.get("when", ""):
            simulacao.append({"name": tarefa["name"], "when": tarefa["when"],
                              "ansible.builtin.debug": {"msg": "mudaria " + tarefa["name"]}})
    linhas = ["node|/usr/bin/node|v22.14.0|atualizar|24.14.0",
              "openmausbot|/bin/openmausbot|0.1.209|usar|0.1.208",
              "desktop|/opt/app|0.1.209|usar|0.1.208"]
    play = dict(hosts="localhost", gather_facts=False, tasks=simulacao,
                vars=dict(inventario=dict(stdout_lines=linhas), aprovadas=consentimento))
    (tmp_path / "simular.yml").write_text(yaml.safe_dump([play]))
    r = subprocess.run(["ansible-playbook", "-i", "localhost,", "simular.yml"], cwd=tmp_path,
                       env=dict(os.environ, ANSIBLE_HOME=str(tmp_path / "ansible")),
                       capture_output=True, text=True, timeout=30)
    assert r.returncode == retorno, r.stdout + r.stderr
    assert ("mudaria Extrair Node" in r.stdout) == (retorno == 0)
    assert "mudaria Instalar" not in r.stdout
    assert "mudaria Disponibilizar a CLI" not in r.stdout
