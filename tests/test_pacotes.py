"""Exercita as condições reais do Ansible sem instalar nem baixar pacotes."""

import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest
import yaml


@pytest.mark.parametrize("falha,esperado,vezes", [
    ("nenhuma", 0, 1),
    ("temporaria", 0, 2),
    ("persistente", 2, 2),
    ("outra", 2, 1),
])
def test_repeticao_ubuntu(tmp_path, falha, esperado, vezes):
    arquivo = Path(__file__).resolve().parents[1] / "maquina/base.yml"
    tarefas = yaml.safe_load(arquivo.read_text())[0]["tasks"]
    tarefa = next(t for t in tarefas if t["name"] == "Instalar dependências do Ubuntu")
    apt = tarefa.pop("ansible.builtin.apt")
    assert apt["update_cache"] is True and apt["cache_valid_time"] == 0
    assert tarefa["delay"] > 0
    if not shutil.which("ansible-playbook"):
        pytest.skip("Requer Ansible para simular o instalador do Ubuntu")

    # Substitua somente a operação de sistema e a espera, mantendo a regra de repetição.
    contador = tmp_path / "tentativas"
    programa = tmp_path / "simular.py"
    programa.write_text("""
from pathlib import Path
import sys
contador = Path(sys.argv[1])
with contador.open('a') as saida:
    saida.write('x')
falha = sys.argv[2]
if falha == 'outra':
    sys.exit('Assinatura inválida')
if falha == 'persistente' or (falha == 'temporaria' and contador.read_text() == 'x'):
    sys.exit('E: Failed to fetch python3.12-venv  404  Not Found')
""")
    tarefa["delay"] = 0
    tarefa["ansible.builtin.command"] = {
        "argv": [sys.executable, str(programa), str(contador), falha]
    }
    play = tmp_path / "teste.yml"
    play.write_text(yaml.safe_dump([dict(hosts="localhost", connection="local",
                                        gather_facts=False, tasks=[tarefa])]))
    config = tmp_path / "ansible.cfg"
    config.write_text("[defaults]\n")
    resultado = subprocess.run(
        ["ansible-playbook", "-i", "localhost,", str(play)], cwd=tmp_path,
        env=dict(os.environ, ANSIBLE_HOME=str(tmp_path / "ansible"),
                 ANSIBLE_REMOTE_TEMP=str(tmp_path / "remoto"), ANSIBLE_CONFIG=str(config)),
        capture_output=True, text=True, timeout=45,
    )
    assert resultado.returncode == esperado, resultado.stdout + resultado.stderr
    assert contador.read_text() == "x" * vezes
