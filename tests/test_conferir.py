"""Diagnóstico isolado sem consultar a máquina de quem roda os testes."""
from kit import conferir


def simular(monkeypatch):
    monkeypatch.setattr(conferir.platform, "release", lambda: "microsoft-standard-WSL2")
    monkeypatch.setattr(conferir.os, "getuid", lambda: 1000)
    monkeypatch.setattr(conferir.os, "access", lambda *args: True)
    monkeypatch.setenv("DISPLAY", ":0")
    monkeypatch.setattr(conferir.time, "time", lambda: 1000)
    respostas = {"node": "v24.14.0", "loginctl": "yes", "dpkg-query": "install ok installed"}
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
    assert "depende da pessoa | celular" in saida
