import json
import runpy
from pathlib import Path

raiz = Path(__file__).resolve().parents[1]
atualizar = runpy.run_path(str(raiz / "maquina/andamento.py"))["atualizar"]


def test_transferencia(tmp_path):
    win = tmp_path / "receita-estado.json"
    linux = tmp_path / ".config/kit-mausbot" / win.name
    win.write_text('{"passo_atual":"prerequisitos","erros":["anterior"]}', encoding="utf-8-sig")
    for _ in range(2):
        atualizar(tmp_path, tmp_path)
        assert win.read_bytes() == linux.read_bytes()
        d = json.loads(win.read_text())
        assert d["passo_atual"] == "mausbot" and not d["ia_conectada"]
        assert d["passos_conferidos"] == ["prerequisitos"]
        assert d["erros"] == ["anterior"] and len(d["pendencias"]) == 1
    linux.write_text('{"passo_atual":"equipe","ia_conectada":true}')
    atualizar(tmp_path, tmp_path)
    assert json.loads(linux.read_text())["passo_atual"] == "equipe"


def test_falha_antes_da_espera():
    instalar = (raiz / "instalar.ps1").read_text()
    conferir = (raiz / "conferir.ps1").read_text()
    assert instalar.index("WriteAllText($erroAberto, '')") < instalar.index("try { Instalar }")
    assert instalar.index("'falhou'") < instalar.index('Read-Host "Consulte')
    assert conferir.index("'falhou'") < conferir.index("exit 1") < conferir.index("exit 2")
    assert conferir.index("if ($LASTEXITCODE) { exit $LASTEXITCODE }") < conferir.index("maquina/andamento.py")


def test_reconferencia_preserva_adiamento(tmp_path):
    win = tmp_path / "receita-estado.json"
    linux = tmp_path / ".config/kit-mausbot" / win.name
    dados = dict(passo_atual="mausbot", passos_conferidos=["olhar", "prerequisitos"],
                 ia_conectada=False, pendencias=["Login adiado"], retomar="Kit já copiado.")
    win.write_text(json.dumps(dados))
    atualizar(tmp_path, tmp_path)
    assert json.loads(linux.read_text()) == dados
    antes = win.read_bytes(), linux.read_bytes()
    atualizar(tmp_path, tmp_path)
    assert (win.read_bytes(), linux.read_bytes()) == antes
