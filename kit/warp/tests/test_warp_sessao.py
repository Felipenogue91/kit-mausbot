"""Testes do warp-sessao sem abrir o Warp: comandos por sistema, arquivos de config e o fluxo do Mac/Windows.

Rodar: python3 -m unittest discover -s tests -v   (dentro de kit/warp)
O que estes testes NÃO provam: que o Warp do Mac e do Windows abre as abas. Isso só numa máquina de verdade.
"""
import argparse
import importlib.machinery
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "bin" / "warp-sessao.py"


def carregar(home: Path):
    os.environ["HOME"] = str(home)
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


class TestFluxoMacWindows(Base):
    def ns(self, **kw):
        d = dict(grupo="Refatorar menu", pasta=str(self.home / "proj"), etapas="pesquisa,plano", briefing=None,
                 modelo="haiku", esforco=None, cli=None, modo=None, advisor=None, sem_confirmacao=False,
                 com_confirmacao=False, cor="blue", cmd_teste="echo oi")
        d.update(kw)
        return argparse.Namespace(**d)

    def test_cor_padrao_pelo_programa(self):
        import tomllib
        uris = []
        with mock.patch.object(self.m, "SISTEMA", "mac"), \
                mock.patch.object(self.m, "abrir_uri", side_effect=uris.append), \
                mock.patch.object(self.m, "titulos_das_janelas", return_value=["1 · pesquisa · Refatorar menu"]), \
                mock.patch.object(self.m, "focar_por_titulo", return_value=True):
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
                mock.patch.object(self.m, "focar_por_titulo", return_value=True):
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
                mock.patch.object(self.m, "teclas", side_effect=AssertionError("não digita no Mac")), \
                mock.patch.object(self.m, "digitar", side_effect=AssertionError("não digita no Mac")):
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
            b.write_text("Faça X.")
            self.m.abrir(self.ns(etapas=None, briefing=str(b), sem_confirmacao=True))
        run = sorted((self.home / "Workspace" / "runs").glob("*-refatorar-menu"))[-1]
        txt = (run / "1-tarefa" / "BRIEFING.md").read_text()
        self.assertTrue(txt.startswith("Faça X."))
        self.assertIn("## Contrato de entrega", txt)
        self.assertIn("## Rodando sem confirmações", txt)
        self.assertNotIn("{etapa}", txt)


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
