"""Diagnóstico isolado sem consultar a máquina de quem roda os testes."""
from kit import conferir


def simular(monkeypatch):
    monkeypatch.setattr(conferir.platform, "release", lambda: "microsoft-standard-WSL2")
    monkeypatch.setattr(conferir.os, "getuid", lambda: 1000)
    monkeypatch.setattr(conferir.os, "access", lambda *args: True)
    monkeypatch.setenv("DISPLAY", ":0")
    monkeypatch.setattr(conferir.time, "time", lambda: 1000)
    respostas = {"node": "v24.14.0", "openmausbot": "0.1.208", "loginctl": "yes", "dpkg-query": "install ok installed"}
    monkeypatch.setattr(conferir, "executa", lambda cmd, *args: respostas.get(cmd, "ok"))
    return respostas


def test_relogios(monkeypatch, capsys):
    simular(monkeypatch)
    assert conferir.conferir(True, 1000) == 0
    for hora in (None, 900, 1100):
        assert conferir.conferir(True, hora) == 1
        assert "falta | relógios" in capsys.readouterr().out


def test_dependencia_obrigatoria(monkeypatch, capsys):
    respostas = simular(monkeypatch)
    respostas["dpkg-query"] = None
    assert conferir.conferir(True, 1000) == 1
    assert "falta | áudio" in capsys.readouterr().out


def test_maquina_nao_aprova_instalacao_pessoal(monkeypatch, tmp_path, capsys):
    respostas = simular(monkeypatch)
    monkeypatch.setenv("HOME", str(tmp_path))
    respostas["openmausbot"] = None
    assert conferir.conferir(False, 1000) == 1
    saida = capsys.readouterr().out
    assert "depende da pessoa | IA" in saida
    assert "falta | arquivos do kit" in saida
    assert "falta | conectores" in saida
    assert "depende da pessoa | celular" in saida


def test_copia_privada_conectores(tmp_path, monkeypatch, capsys):
    import runpy
    from pathlib import Path

    monkeypatch.setenv("HOME", str(tmp_path))
    sync = runpy.run_path(str(Path(__file__).resolve().parents[1]/"kit/bin/mcp-sync"))
    destino = tmp_path/"projeto/config.json"
    destino.parent.mkdir()
    destino.write_text("minha edição")
    sync["write_text"](str(destino), "novo")
    copias = list((tmp_path/".config/kit-mausbot/copias-mcp").iterdir())
    assert len(copias) == 1
    assert copias[0].read_text() == "minha edição"
    assert copias[0].stat().st_mode & 0o077 == 0
    assert str(copias[0]) in capsys.readouterr().err
    assert destino.read_text() == "novo"


def test_sync_sem_fonte_nao_passa(tmp_path, monkeypatch):
    import subprocess
    import sys
    from pathlib import Path

    monkeypatch.setenv("HOME", str(tmp_path))
    sync = Path(__file__).resolve().parents[1]/"kit/bin/mcp-sync"
    r = subprocess.run([sys.executable, str(sync), "--check"], text=True, capture_output=True)
    assert r.returncode == 1
    assert "fonte global vazia" in r.stdout


def test_app_aberto_sem_login_nao_aprova_ia(monkeypatch, tmp_path, capsys):
    import json

    respostas = simular(monkeypatch)
    monkeypatch.setenv("HOME", str(tmp_path))
    pasta = tmp_path / ".config/kit-mausbot"
    pasta.mkdir(parents=True)
    estado = pasta / "receita-estado.json"
    respostas["openmausbot"] = '{"ok":true,"availableEngineCount":1}'
    for valor in (False, "true", 1, None, True):
        estado.write_text(json.dumps({"ia_conectada": valor}))
        conferir.conferir(False, 1000)
        assert ("ok | IA" in capsys.readouterr().out) == (valor is True)
    for invalido in (None, "texto", "[]", '{"ok":false}'):
        respostas["openmausbot"] = invalido
        conferir.conferir(False, 1000)
        assert "depende da pessoa | IA" in capsys.readouterr().out


def test_versoes_ubuntu(monkeypatch):
    respostas = simular(monkeypatch)
    respostas.update(node="v25.0.0", openmausbot="0.1.209")
    assert conferir.conferir(True, 1000) == 0
    respostas["node"] = "v24.13.9"
    assert conferir.conferir(True, 1000) == 1
    respostas.update(node="v24.14.0", openmausbot="0.1.207")
    assert conferir.conferir(True, 1000) == 1
