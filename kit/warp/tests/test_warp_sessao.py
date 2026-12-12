"""Testes do warp-sessao sem abrir o Warp: comandos por sistema, arquivos de config e o fluxo do Mac/Windows.

Rodar: python3 -m unittest discover -s tests -v   (dentro de kit/warp)
O que estes testes NÃO provam: que o Warp do Mac e do Windows abre as abas. Isso só numa máquina de verdade.
"""
import argparse
import base64
import contextlib
import io
import importlib.machinery
import importlib.util
import json
import os
import tempfile
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "bin" / "warp-sessao.py"


def carregar(home: Path):
    os.environ["HOME"] = os.environ["USERPROFILE"] = str(home)
    os.environ.pop("CODEX_HOME", None)
    os.environ.pop("CLAUDE_CONFIG_DIR", None)
    os.environ["WARP_SESSAO_DADOS"] = str(home / "warp-dados")
    loader = importlib.machinery.SourceFileLoader("warp_sessao", str(SCRIPT))
    spec = importlib.util.spec_from_loader("warp_sessao", loader)
    m = importlib.util.module_from_spec(spec)
    loader.exec_module(m)
    return m


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.antes = dict(os.environ)
        self.m = carregar(self.home)
        (self.home / "proj").mkdir()

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.antes)
        self.tmp.cleanup()


class TestResolver(Base):
    def test_apelidos_e_agy(self):
        self.assertEqual(self.m.resolver("opus", None, "high"), ("claude", "claude-opus-5-5", "high"))
        self.assertEqual(self.m.resolver("neon", None, "medium"), ("agy", "gemini-4-neon-medium", None))
        self.assertEqual(self.m.resolver("gpt-6.1-terra", None, None)[0], "codex")
        with self.assertRaises(SystemExit):
            self.m.resolver("carbon", None, "xhigh")

    def test_advisor(self):
        self.assertEqual(self.m.resolver_advisor("claude", "claude-sonnet-5-5", "opus"), "opus")
        with self.assertRaises(SystemExit):
            self.m.resolver_advisor("claude", "claude-opus-5-5", "sonnet")
        with self.assertRaises(SystemExit):
            self.m.resolver_advisor("codex", "gpt-6.2-sol", "opus")
        self.assertIsNone(self.m.resolver_advisor("claude", "claude-opus-5-5", "haiku", herdado=True))


class TestComandos(Base):
    def test_bash_passa_o_briefing_inteiro(self):
        b = self.home / "1-tarefa" / "BRIEFING.md"
        c = self.m.cmd_agente("claude", "claude-opus-5-5", "high", "auto", b, advisor="opus", sistema="mac")
        self.assertIn(f"\"$(cat '{b}')\"", c)
        self.assertIn("--dangerously-skip-permissions --settings '", c)
        ajustes = json.loads((self.home / ".local/state/mausbot-warp/trava-settings.json").read_text())
        cmd = ajustes["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        self.assertIn("trava-sem-confirmacao.py", cmd)
        self.assertIn("-I", cmd)

    def test_powershell_prompt_curto_e_aspas(self):
        b = Path("C:/Users/ana/Workspace/runs/x/1-tarefa/BRIEFING.md")
        c = self.m.cmd_agente("claude", "claude-opus-5-5", None, False, b, sistema="windows")
        self.assertNotIn("$(cat", c)
        self.assertIn("'Seu briefing completo está em C:/Users/ana/Workspace/runs/x/1-tarefa/BRIEFING.md.", c)
        self.assertEqual(self.m.qps("it's"), "'it''s'")
        e = self.m.espera_briefing({"grupo": "G"}, 1, "plano", b, sistema="windows")
        self.assertIn("while (-not (Test-Path -LiteralPath 'C:", e)
        self.assertIn("Start-Sleep -Seconds 5", e)
        cx = self.m.cmd_agente("codex", "gpt-6.2-sol", "medium", "auto", b, sistema="windows")
        self.assertNotIn("dangerously", cx, "o automático só vale no Claude Code")

    def test_espera_bash(self):
        e = self.m.espera_briefing({"grupo": "G"}, 2, "plano", Path("/x/BRIEFING.md"), sistema="linux")
        self.assertIn("while [ ! -f '/x/BRIEFING.md' ]; do sleep 5; done; ", e)


class TestArquivosDoWarp(Base):
    def test_launch_config_com_grupo(self):
        abas = [{"title": "1 · a · G", "cwd": "/p", "cmd": "echo 1"}, {"title": "2 · b · G", "cwd": "/p", "cmd": "echo 2"}]
        arq = self.m.gravar_launch("MausBot X G", "G", "blue", abas)
        cfg = json.loads(arq.read_text().removeprefix("---\n"))
        self.assertEqual(cfg["windows"][0]["tab_groups"], [{"name": "G", "color": "blue"}])
        self.assertEqual([t["group"] for t in cfg["windows"][0]["tabs"]], [0, 0])
        self.assertEqual(cfg["windows"][0]["tabs"][1]["layout"]["commands"], [{"exec": "echo 2"}])
        self.assertEqual(arq.parent, self.home / "warp-dados" / "launch_configurations")

    def test_tab_config_toml(self):
        import tomllib
        nome = self.m.gravar_tab_config({"title": "3 · rev · G", "cwd": "/p", "cmd": "echo 'oi'"}, "cyan")
        d = tomllib.loads((self.home / "warp-dados" / "tab_configs" / f"{nome}.toml").read_text())
        self.assertEqual(d["title"], "3 · rev · G")
        self.assertEqual(d["panes"][0]["commands"], ["echo 'oi'"])
        self.assertEqual(d["panes"][0]["type"], "terminal")

    def test_pastas_por_sistema(self):
        with mock.patch.object(self.m, "SISTEMA", "mac"):
            self.assertEqual(self.m.pasta_dados_warp(), self.home / ".warp")
        with mock.patch.object(self.m, "SISTEMA", "windows"), mock.patch.dict(os.environ, {"APPDATA": "/ad"}):
            self.assertEqual(self.m.pasta_dados_warp(), Path("/ad/warp/Warp/data"))
        with mock.patch.object(self.m, "SISTEMA", "linux"), mock.patch.dict(os.environ, {"XDG_DATA_HOME": "/xd"}):
            self.assertEqual(self.m.pasta_dados_warp(), Path("/xd/warp-terminal"))


class Fluxo(Base):
    def ns(self, **kw):
        d = dict(grupo="Refatorar menu", pasta=str(self.home / "proj"), etapas="pesquisa,plano", briefing=None,
                 modelo="haiku", esforco=None, cli=None, modo=None, advisor=None, sem_confirmacao=False,
                 com_confirmacao=False, cor="blue", cmd_teste="echo oi")
        d.update(kw)
        return argparse.Namespace(**d)


class TestFluxoMacWindows(Fluxo):
    def test_cor_padrao_pelo_programa(self):
        import tomllib
        uris = []
        with mock.patch.object(self.m, "SISTEMA", "mac"), \
                mock.patch.object(self.m, "abrir_uri", side_effect=uris.append), \
                mock.patch.object(self.m, "titulos_das_janelas", return_value=["1 · pesquisa · Refatorar menu"]), \
                mock.patch.object(self.m, "focar_por_titulo", return_value=True), \
                mock.patch.object(self.m, "esperar_janela", return_value=True):
            self.m.abrir(self.ns(modelo="sol", cor=None, etapas=None))
            run = sorted((self.home / "Workspace" / "runs").glob("*-refatorar-menu"))[-1]
            meta = json.loads((run / "tarefa.json").read_text())
            self.assertEqual((meta["cor"], meta["cor_fixa"]), ("green", False))
            self.m.etapa(argparse.Namespace(run=str(run), nome="revisao", briefing=None, cmd_teste="echo oi",
                                            modelo="haiku", esforco=None, cli=None, advisor=None))
        aba = tomllib.loads((self.home / "warp-dados" / "tab_configs" / "mausbot_aba.toml").read_text())
        self.assertEqual(aba["color"], "yellow")  # etapa no Claude Code: amarelo, mesmo numa tarefa do Codex

    def test_cor_escolhida_vale_para_todas_as_abas(self):
        import tomllib
        with mock.patch.object(self.m, "SISTEMA", "mac"), mock.patch.object(self.m, "abrir_uri"), \
                mock.patch.object(self.m, "titulos_das_janelas", return_value=["1 · tarefa · Refatorar menu"]), \
                mock.patch.object(self.m, "focar_por_titulo", return_value=True), \
                mock.patch.object(self.m, "esperar_janela", return_value=True):
            self.m.abrir(self.ns(modelo="sol", cor="red", etapas=None))
            run = sorted((self.home / "Workspace" / "runs").glob("*-refatorar-menu"))[-1]
            self.m.etapa(argparse.Namespace(run=str(run), nome="revisao", briefing=None, cmd_teste="echo oi",
                                            modelo="haiku", esforco=None, cli=None, advisor=None))
        aba = tomllib.loads((self.home / "warp-dados" / "tab_configs" / "mausbot_aba.toml").read_text())
        self.assertEqual(aba["color"], "red")

    def test_tarefa_e_etapa_sem_digitar_nada(self):
        uris, foco = [], []
        with mock.patch.object(self.m, "SISTEMA", "mac"), \
                mock.patch.object(self.m, "abrir_uri", side_effect=uris.append), \
                mock.patch.object(self.m, "titulos_das_janelas", return_value=["1 · pesquisa · Refatorar menu",
                                                                              "3 · revisao · Refatorar menu"]), \
                mock.patch.object(self.m, "focar_por_titulo", side_effect=lambda t: foco.append(t) or True), \
                mock.patch.object(self.m, "run", side_effect=AssertionError("nenhuma automação fora da abertura prevista")):
            self.m.abrir(self.ns())
            run = sorted((self.home / "Workspace" / "runs").glob("*-refatorar-menu"))[-1]
            self.assertTrue(uris[0].startswith("warp://launch/MausBot%20"), uris)
            self.m.etapa(argparse.Namespace(run=str(run), nome="revisao", briefing=None, cmd_teste="echo oi",
                                            modelo=None, esforco=None, cli=None, advisor=None))
        self.assertEqual(uris[-1], "warp://tab_config/mausbot_aba")
        self.assertEqual(foco[0], ["1 · pesquisa · Refatorar menu", "2 · plano · Refatorar menu"])
        meta = json.loads((run / "tarefa.json").read_text())
        self.assertEqual(meta["sistema"], "mac")
        self.assertEqual(len(meta["titulos"]), 3)

    def test_sem_a_janela_da_tarefa_abre_janela_nova_com_o_grupo(self):
        uris = []
        with mock.patch.object(self.m, "SISTEMA", "windows"), \
                mock.patch.object(self.m, "abrir_uri", side_effect=uris.append), \
                mock.patch.object(self.m, "titulos_das_janelas", return_value=[]), \
                mock.patch.object(self.m, "esperar_janela", return_value=True), \
                mock.patch.object(self.m, "focar_por_titulo", return_value=False):
            self.m.abrir(self.ns(etapas=None))
            run = sorted((self.home / "Workspace" / "runs").glob("*-refatorar-menu"))[-1]
            self.m.etapa(argparse.Namespace(run=str(run), nome="testes", briefing=None, cmd_teste="echo oi",
                                            modelo=None, esforco=None, cli=None, advisor=None))
        self.assertEqual(len(uris), 2)
        self.assertTrue(all(u.startswith("warp://launch/") for u in uris))
        cfgs = sorted((self.home / "warp-dados" / "launch_configurations").glob("mausbot-*.yaml"))
        ultimo = json.loads(cfgs[-1].read_text().removeprefix("---\n"))
        self.assertEqual(ultimo["windows"][0]["tab_groups"][0]["name"], "Refatorar menu")

    def test_briefing_tem_o_contrato(self):
        with mock.patch.object(self.m, "abrir_tarefa", return_value=None):
            b = self.home / "b.md"
            b.write_text("Faça X.\n\n## O que já existe\nUse kit/warp/README.md", encoding="utf-8")
            self.m.abrir(self.ns(etapas=None, briefing=str(b), sem_confirmacao=True))
        run = sorted((self.home / "Workspace" / "runs").glob("*-refatorar-menu"))[-1]
        txt = (run / "1-tarefa" / "BRIEFING.md").read_text()
        self.assertTrue(txt.startswith("Faça X."))
        self.assertIn("## Contrato de entrega", txt)
        self.assertIn("## Rodando sem confirmações", txt)
        self.assertNotIn("{etapa}", txt)



class TestParteD(Fluxo):
    def abrir_tarefa(self, texto=None, **kwargs):
        briefing = self.home / "pedido.md"
        if texto is not None:
            briefing.write_text(texto, encoding="utf-8")
        with mock.patch.object(self.m, "abrir_tarefa") as abrir:
            self.m.abrir(self.ns(briefing=str(briefing) if texto is not None else None,
                                 cmd_teste=None, **kwargs))
        return next(self.m.RUNS.iterdir()), abrir.call_args.args[2]

    def executar_cli(self, *args, codigo):
        with mock.patch.object(sys, "argv", ["warp-sessao", *map(str, args)]), self.assertRaises(SystemExit) as erro:
            self.m.main()
        self.assertEqual(erro.exception.code, codigo)

    def test_todos_os_comandos_recusam_briefing_sem_secao(self):
        b = self.home / "sem-secao.md"
        b.write_text("Faça algo.", encoding="utf-8")
        with mock.patch.object(self.m, "abrir_uri") as uri, mock.patch.object(self.m, "confiar_pasta") as confiar:
            self.executar_cli("abrir", "--grupo", "T", "--pasta", self.home / "proj", "--briefing", b, codigo=5)
            self.assertFalse(self.m.RUNS.exists())
            run, _ = self.abrir_tarefa()
            antes = (run / "tarefa.json").read_bytes()
            self.executar_cli("etapa", run, "revisao", "--briefing", b, codigo=5)
            self.executar_cli("liberar", run, "1", "--briefing", b, codigo=5)
            self.assertEqual({p.name for p in run.iterdir()}, {"tarefa.json", "1-pesquisa", "2-plano"})
            self.assertFalse((run / "1-pesquisa" / "BRIEFING.md").exists())
            self.assertEqual((run / "tarefa.json").read_bytes(), antes)
            uri.assert_not_called()
            confiar.assert_not_called()

    def test_secao_exige_evidencia(self):
        for texto in ("## O que já existe\n\n## Próximo\nkit/warp/README.md",
                      "## O que já existe\nNada.",
                      "## O que já existe\n<!-- kit/warp/README.md -->",
                      "```md\n## O que já existe\n- kit/warp/README.md\n```"):
            with self.subTest(texto=texto):
                self.assertIsNotNone(self.m.falta_no_briefing(texto))
        for texto in ("## O que ja existe\nNada parecido no repositório.",
                      "**O que já existe:**\nUse kit/warp/README.md",
                      "## What already exists\nReuse kit/warp/README.md"):
            with self.subTest(texto=texto):
                self.assertIsNone(self.m.falta_no_briefing(texto))

    def test_so_leitura_herda_e_pode_ser_especifica_da_liberacao(self):
        b = self.home / "somente-leitura.md"
        b.write_text("Leia a documentação.", encoding="utf-8")
        run, _ = self.abrir_tarefa("Leia a documentação.", so_leitura=True, sem_confirmacao=True)
        with mock.patch.object(self.m, "aba_na_tarefa"):
            self.m.etapa(argparse.Namespace(run=str(run), nome="conferir", briefing=str(b)))
        self.m.liberar(argparse.Namespace(run=str(run), etapa="2", briefing=str(b)))
        for etapa in ("1-pesquisa", "2-plano", "3-conferir"):
            txt = (run / etapa / "BRIEFING.md").read_text(encoding="utf-8")
            self.assertIn("## Tarefa só de leitura", txt)
            self.assertIn(str(run / etapa), txt)
            self.assertNotIn("Rodando sem confirmações", txt)
        with mock.patch.object(self.m, "abrir_tarefa"):
            self.m.abrir(self.ns(grupo="Outra", cmd_teste=None))
        outro = next(self.m.RUNS.glob("*-outra"))
        with mock.patch.object(sys, "argv", ["warp-sessao", "liberar", str(outro), "2",
                                              "--briefing", str(b), "--so-leitura"]):
            self.m.main()
        self.assertIn("## Tarefa só de leitura", (outro / "2-plano" / "BRIEFING.md").read_text(encoding="utf-8"))

    def test_contrato_e_ajudante_respeitam_o_modelo_da_etapa(self):
        pedido = "## O que já existe\nUse kit/warp/README.md"
        with mock.patch.object(self.m, "NOME", "Lu {Pessoa}"), mock.patch.object(self.m, "CHEFE", "Assistente"):
            run, _ = self.abrir_tarefa(pedido, modelo="opus")
            b = self.home / "pedido.md"
            with mock.patch.object(self.m, "aba_na_tarefa"):
                self.m.etapa(argparse.Namespace(run=str(run), nome="conferir", briefing=str(b), modelo="sol"))
        txt = (run / "1-pesquisa" / "BRIEFING.md").read_text(encoding="utf-8")
        self.assertIn("## Como conferi do jeito que Lu {Pessoa} usa", txt)
        self.assertIn("`Onde Lu {Pessoa} vê isso agora:`", txt)
        self.assertIn("MausBot (Assistente)", txt)
        self.assertIn("Ajudante devolve resumo de até 40 linhas", txt)
        self.assertNotIn("Ajudante devolve", (run / "3-conferir" / "BRIEFING.md").read_text(encoding="utf-8"))

    def test_ajudante_no_comando_por_modelo_e_sistema(self):
        b = self.home / "BRIEFING.md"
        for sistema in ("linux", "mac", "windows"):
            for modelo in ("opus", "fable", "sonnet", "haiku", "sol", "carbon"):
                with self.subTest(sistema=sistema, modelo=modelo):
                    cli, ident, _ = self.m.resolver(modelo, None, None)
                    cmd = self.m.cmd_agente(cli, ident, None, False, b, sistema=sistema)
                    self.assertEqual(modelo in ("opus", "fable"), "CLAUDE_CODE_SUBAGENT_MODEL" in cmd)
                    if modelo in ("opus", "fable"):
                        self.assertIn(self.m.AJUDANTE, cmd)
                        self.assertTrue(cmd.startswith("$env:" if sistema == "windows" else "env "))

    def test_mac_e_windows_geram_janela_com_comando_real_sem_abrir_warp(self):
        for plataforma in ("mac", "windows"):
            with self.subTest(plataforma=plataforma), mock.patch.object(self.m, "SISTEMA", plataforma), \
                    mock.patch.object(self.m, "abrir_uri") as uri, \
                    mock.patch.object(self.m, "esperar_janela", return_value=True):
                self.m.abrir(self.ns(grupo=plataforma, cmd_teste=None))
                uri.assert_called_once()
                self.assertTrue(uri.call_args.args[0].startswith("warp://launch/"))
                config = sorted(self.m.LAUNCH_DIR.glob("*.yaml"))[-1]
                janela = json.loads(config.read_text(encoding="utf-8").removeprefix("---\n"))["windows"][0]
                self.assertEqual(janela["tab_groups"][0]["name"], plataforma)
                cmd = janela["tabs"][0]["layout"]["commands"][0]["exec"]
                self.assertIn("_executar", cmd)
                self.assertEqual(cmd.startswith("& "), plataforma == "windows")

    def test_powershell_usa_script_utf8_e_passagem_dos_titulos(self):
        with mock.patch.object(self.m, "SISTEMA", "windows"), mock.patch.object(self.m, "run") as run:
            run.return_value.stdout = "Título A\nTítulo B\n"
            self.assertEqual(self.m.titulos_das_janelas(), ["Título A", "Título B"])
            run.return_value.stdout = "ok\n"
            self.assertTrue(self.m.focar_por_titulo(["Título A", "Título B"]))
        cmd = run.call_args.args
        self.assertEqual(cmd[:5], ("powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"))
        self.assertEqual(cmd[6:], ("focar", "Título A", "Título B"))
        self.assertTrue(Path(cmd[5]).read_bytes().startswith(b"\xef\xbb\xbf"))

    def test_reabrir_em_mac_e_windows_sem_criar_outra_etapa(self):
        for sistema in ("mac", "windows"):
            with self.subTest(sistema=sistema), mock.patch.object(self.m, "SISTEMA", sistema):
                run, _ = self.abrir_tarefa("## O que já existe\nUse kit/warp/README.md", grupo=sistema, modelo="sol")
                d = run / "1-pesquisa"
                reg = d / ".sessao.json"
                anterior = self.m.ler_json(reg)
                self.m.gravar_json(reg, dict(anterior, estado="encerrada"))
                meta = (run / "tarefa.json").read_bytes()
                a = argparse.Namespace(run=str(run), etapa="pesquisa", simular=True)
                with mock.patch.object(self.m, "aba_na_tarefa") as aba, contextlib.redirect_stdout(io.StringIO()) as texto:
                    self.m.reabrir(a)
                    aba.assert_not_called()
                    self.assertIn("comando:", texto.getvalue())
                    self.assertEqual(self.m.ler_json(reg)["tentativa"], anterior["tentativa"])
                    a.simular = False
                    self.m.reabrir(a)
                    self.assertEqual(aba.call_args.args[1]["title"], f"1 · pesquisa · {sistema}")
                    self.assertEqual(aba.call_args.args[1]["cmd"].startswith("& "), sistema == "windows")
                self.assertEqual((run / "tarefa.json").read_bytes(), meta)
                self.assertTrue(self.m.ler_json(reg)["retomar"])
                self.assertNotEqual(self.m.ler_json(reg)["tentativa"], anterior["tentativa"])
                with mock.patch.object(self.m.subprocess, "Popen") as processo:
                    self.m.executar_etapa(argparse.Namespace(pasta=str(d), tentativa=anterior["tentativa"]))
                processo.assert_not_called()

    def test_reabrir_recusa_sessao_viva_parada_ou_incerta(self):
        run, _ = self.abrir_tarefa("## O que já existe\nUse kit/warp/README.md")
        d = run / "1-pesquisa"
        reg = d / ".sessao.json"
        estado = self.m.ler_json(reg)
        self.m.gravar_json(reg, dict(estado, estado="rodando"))
        with mock.patch.object(self.m, "aba_na_tarefa") as aba:
            self.executar_cli("reabrir", run, "2", codigo=6)
            with self.m.trava_arquivo(d / ".sessao.lock"):
                self.executar_cli("reabrir", run, "1", codigo=4)
                with mock.patch.object(self.m, "sessao_parada", return_value=True):
                    self.executar_cli("reabrir", run, "1", codigo=6)
            self.executar_cli("reabrir", run, "1", codigo=7)
            reg.unlink()
            self.executar_cli("reabrir", run, "1", codigo=7)
            aba.assert_not_called()

    def test_executor_preserva_briefing_e_registra_fim(self):
        for sistema in ("mac", "windows"):
            with self.subTest(sistema=sistema), mock.patch.object(self.m, "SISTEMA", sistema):
                run, _ = self.abrir_tarefa("## O que já existe\nUse kit/warp/README.md", grupo=sistema,
                                          so_leitura=True, modelo="opus", sem_confirmacao=True)
                d = run / "1-pesquisa"
                b = d / "BRIEFING.md"
                antes = b.read_bytes()
                reg = d / ".sessao.json"
                dados = self.m.ler_json(reg)
                self.m.gravar_json(reg, dict(dados, retomar=True))
                with mock.patch.object(self.m, "confiar_pasta") as confiar, \
                        mock.patch.object(self.m.subprocess, "Popen") as popen, self.assertRaises(SystemExit) as erro:
                    processo = popen.return_value.__enter__.return_value
                    processo.pid, processo.wait.return_value = 321, 12
                    self.m.executar_etapa(argparse.Namespace(pasta=str(d), tentativa=dados["tentativa"]))
                self.assertEqual(erro.exception.code, 12)
                confiar.assert_called_once_with(self.home / "proj", "claude")
                cmd = popen.call_args.args[0]
                texto = base64.b64decode(cmd[-1]).decode("utf-16-le") if sistema == "windows" else cmd[-1]
                self.assertIn("Esta é uma retomada", texto)
                self.assertIn("CLAUDE_CODE_SUBAGENT_MODEL", texto)
                self.assertNotIn("dangerously", texto)
                self.assertEqual(self.m.ler_json(reg)["estado"], "encerrada")
                self.assertEqual(b.read_bytes(), antes)


    @unittest.skipIf(os.name == "nt", "exercita o comando Bash do Linux e do Mac")
    def test_executor_roda_cli_falso_em_terminal_sem_warp(self):
        import subprocess

        falso = self.home / "agy"
        falso.write_text('#!/bin/sh\nprintf "%s\n" "$PWD" "$@"\n', encoding="utf-8")
        falso.chmod(0o700)
        texto = "Pesquisa com acento e aspas 'sim'.\n\n## O que já existe\nUse kit/warp/README.md"
        with mock.patch.object(self.m, "SISTEMA", "linux"):
            run, abas = self.abrir_tarefa(texto, modelo="carbon")
        ambiente = os.environ | {"PATH": str(self.home) + os.pathsep + os.environ["PATH"]}
        r = subprocess.run(["bash", "-c", abas[0]["cmd"]], env=ambiente, capture_output=True, text=True, timeout=10)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(str(self.home / "proj"), r.stdout)
        self.assertIn(texto, r.stdout)
        self.assertIn("## Contrato de entrega", r.stdout)
        self.assertEqual(self.m.ler_json(run / "1-pesquisa" / ".sessao.json")["estado"], "encerrada")

    def test_detecta_claude_parado_pelo_pid_e_pasta(self):
        with mock.patch.object(self.m, "SISTEMA", "mac"):
            run, _ = self.abrir_tarefa("## O que já existe\nUse kit/warp/README.md")
            d = run / "1-pesquisa"
            reg = self.m.ler_json(d / ".sessao.json")
            self.m.gravar_json(d / ".sessao.json", dict(reg, estado="rodando", pid=214))
            sessao = self.home / ".claude" / "sessions" / "214.json"
            sessao.parent.mkdir(parents=True)
            self.m.gravar_json(sessao, {"status": "idle", "cwd": str(self.home / "proj")})
            with self.m.trava_arquivo(d / ".sessao.lock"):
                self.executar_cli("reabrir", run, "1", codigo=6)
                self.m.gravar_json(sessao, {"status": "idle", "cwd": str(self.home / "outra")})
                self.executar_cli("reabrir", run, "1", codigo=4)

    def test_linux_sem_foco_confirmado_usa_janela_nova(self):
        with mock.patch.object(self.m, "SISTEMA", "linux"), \
                mock.patch.object(self.m, "janelas_warp_linux", return_value={"0x8000": "T"}), \
                mock.patch.object(self.m, "run") as run, mock.patch.object(self.m.time, "sleep"), \
                mock.patch.object(self.m, "janela_da_tarefa") as janela:
            run.return_value.returncode = 0
            run.return_value.stdout = "111"
            aba = {"title": "T2", "cwd": str(self.home), "cmd": "echo oi"}
            self.m.aba_na_tarefa({"grupo": "Grupo", "titulos": ["T", "T2"]}, aba, "blue")
        self.assertEqual(run.call_args_list[0].args, ("wmctrl", "-ia", "0x8000"))
        self.assertTrue(all(c.args == ("xdotool", "getactivewindow") for c in run.call_args_list[1:]))
        janela.assert_called_once()
        self.assertEqual(janela.call_args.args[1:], ("Grupo", "blue", [aba]))


class TestConfiancaETempo(Base):
    def test_claude_preserva_o_arquivo_e_configuracao_de_outras_pastas(self):
        pasta = self.home / "proj"
        arq = self.home / ".claude.json"
        self.m.gravar_json(arq, {"projects": {"outro": {"a": 1}, str(pasta): {"b": 2}}, "tema": "claro"})
        self.m.confiar_pasta(pasta, "claude")
        dado = self.m.ler_json(arq)
        self.assertEqual(dado["tema"], "claro")
        self.assertEqual(dado["projects"], {"outro": {"a": 1}, str(pasta): {"b": 2, "hasTrustDialogAccepted": True}})
        with mock.patch.object(self.m, "gravar_atomico") as gravar:
            self.m.confiar_pasta(pasta, "claude")
            gravar.assert_not_called()

    def test_codex_herda_pasta_confiavel_e_respeita_recusa(self):
        import tomllib
        raiz = self.home / "config-codex"
        raiz.mkdir()
        alvo = self.home / "proj"
        arq = raiz / "config.toml"
        original = f'model = "exemplo"\n\n[projects.{json.dumps(str(self.home))}]\ntrust_level = "trusted"\n'
        arq.write_text(original, encoding="utf-8")
        with mock.patch.dict(os.environ, CODEX_HOME=str(raiz)), mock.patch.object(self.m, "run") as git:
            git.return_value.returncode = 0
            git.return_value.stdout = str(alvo) + "\n"
            self.m.confiar_pasta(alvo, "codex")
            atualizado = arq.read_text(encoding="utf-8")
            self.assertTrue(atualizado.startswith(original))
            self.assertEqual(tomllib.loads(atualizado)["projects"][str(alvo)]["trust_level"], "trusted")
            recusado = atualizado.replace('trust_level = "trusted"', 'trust_level = "untrusted"', 2)
            arq.write_text(recusado, encoding="utf-8")
            self.m.confiar_pasta(alvo, "codex")
            self.assertEqual(arq.read_text(encoding="utf-8"), recusado)

    def test_tempo_mede_mediana_dos_briefings_parecidos(self):
        pedido = self.home / "novo.md"
        pedido.write_text("x" * 200 + "\n## Contrato de entrega\n" + "z" * 3000, encoding="utf-8")
        for i, (duracao, modelo, pronto, retomada) in enumerate([
            (10, "claude-opus-5-5", "ok", False), (20, "claude-opus-5-5", "ok", False),
            (30, "claude-opus-5-5", "ok", False), (40, "claude-opus-5-5", "ok", False),
            (50, "claude-opus-5-5", "ok", False), (500, "claude-opus-5-5", "bloqueado", False),
            (600, "claude-opus-5-5", "ok", True), (700, "gpt-6.2-sol", "ok", False),
            (0.5, "claude-opus-5-5", "ok", False),
        ]):
            d = self.m.RUNS / f"tarefa-{i}" / "1-analise"
            d.mkdir(parents=True)
            self.m.gravar_json(d.parent / "tarefa.json", {"modelo": "outro", "config_etapas": {"1": {"modelo": modelo}}})
            (d / "BRIEFING.md").write_text("x" * 200, encoding="utf-8")
            (d / "PRONTO").write_text(pronto, encoding="utf-8")
            self.m.gravar_json(d / ".sessao.json", {"retomar": retomada})
            fim = time.time()
            os.utime(d / "BRIEFING.md", (fim - duracao * 60,) * 2)
            os.utime(d / "PRONTO", (fim, fim))
        with mock.patch.object(sys, "argv", ["warp-sessao", "tempo", "--briefing", str(pedido), "--modelo", "opus"]), \
                contextlib.redirect_stdout(io.StringIO()) as texto, mock.patch.object(self.m, "abrir_uri") as abrir:
            self.m.main()
        self.assertIn("cerca de 30 min", texto.getvalue())
        self.assertIn("5 sessões", texto.getvalue())
        self.assertIn("a mais longa, 50 min", texto.getvalue())
        abrir.assert_not_called()
        with mock.patch.object(self.m, "RUNS", self.home / "vazio"):
            self.assertIn("ainda não há", self.m.tempo_parecido(200, None))


class TestTrava(unittest.TestCase):
    def rodar(self, cmd):
        import subprocess
        import sys
        trava = SCRIPT.with_name("trava-sem-confirmacao.py")
        return subprocess.run([sys.executable, "-I", str(trava)], input=json.dumps(
            {"tool_name": "Bash", "tool_input": {"command": cmd}}), capture_output=True, text=True).returncode

    def test_bloqueia_e_libera(self):
        self.assertEqual(self.rodar("git push origin main"), 2)
        self.assertEqual(self.rodar("npm publish"), 2)
        self.assertEqual(self.rodar("schtasks /Delete /TN x /F"), 2)
        self.assertEqual(self.rodar("git commit -m ok && pytest"), 0)


if __name__ == "__main__":
    unittest.main()
