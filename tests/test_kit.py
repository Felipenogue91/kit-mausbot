"""Testes do kit como um todo: YAML, campos {{...}} e o núcleo do instalador nos três sistemas.

Rodar na raiz do repositório: python3 -m unittest discover -s tests -v
O núcleo roda em HOME temporário, com --sem-mcp-sync e sem agendar nada (só escreve os arquivos).
O ramo "mac" e o "windows" rodam aqui no Linux: provam os arquivos gerados, não o launchd nem o schtasks.
"""
import json
import os
import plistlib
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CAMPOS = {
    "NOME", "PROJETOS", "HOME", "FRENTES", "FUSO", "IDIOMA", "VAULT", "CHEFE",
    "NOME_DO_CHEFE", "SILENCIO", "LISTA_CURTA_DA_EQUIPE",
    "HORA_BRIEFING", "HORA_BOA_NOITE", "CRON_BRIEFING", "CRON_BOA_NOITE",
}


class TestTextos(unittest.TestCase):
    def test_campos_conhecidos(self):
        for f in list(RAIZ.glob("*.yaml")) + list(RAIZ.glob("prompts/*.md")) + list((RAIZ / "kit").rglob("*")):
            if not f.is_file() or f.suffix not in {".md", ".yaml", ".py", ".sh", ".ps1", ".json", ".toml", ".html"}:
                continue
            achados = set(re.findall(r"(?<![$\w{])\{\{([A-Z_]+)\}\}", f.read_text(encoding="utf-8-sig")))
            campos = CAMPOS | {"NOME_DO_CHEFE"} if f == RAIZ / "receita.yaml" else CAMPOS
            self.assertLessEqual(achados, campos, f"{f}: campo desconhecido {achados - campos}")

    def test_yaml(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("sem PyYAML")
        for f, chave, n in (("equipe.yaml", "bots", 10), ("automacoes.yaml", "automacoes", 9)):
            txt = (RAIZ / f).read_text(encoding="utf-8")
            self.assertEqual(len(yaml.safe_load(txt)[chave]), n)
            for c in CAMPOS:
                txt = txt.replace("{{" + c + "}}", "valor: com {chaves} e # cerquilha")
            yaml.safe_load(txt)

    def test_perfil_exemplo(self):
        p = tomllib.loads((RAIZ / "perfil.exemplo.toml").read_text(encoding="utf-8"))
        self.assertTrue(p["dono"]["nome"] and p["dono"]["fuso"] and p["pastas"]["projetos"])


class TestInstalador(unittest.TestCase):
    def rodar_instalador(self, home, sistema):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("XDG_", "CLAUDE"))}
        env.update(HOME=str(home), USERPROFILE=str(home), GIT_CONFIG_GLOBAL=os.devnull)
        r = subprocess.run([sys.executable, str(RAIZ / "kit/instalar.py"), "--sistema", sistema, "--perfil",
                            str(home / "perfil.toml"), "--sem-mcp-sync"], env=env, capture_output=True, text=True,
                           timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    def test_warp_do_windows_sem_atalho_linux(self):
        with tempfile.TemporaryDirectory() as pasta:
            home = Path(pasta)
            perfil = (RAIZ / "perfil.exemplo.toml").read_text()
            (home / "perfil.toml").write_text(perfil.replace("warp = true", "warp = false"))
            self.rodar_instalador(home, "linux")
            atalho = home / ".local/bin/warp-sessao"
            self.assertFalse(atalho.is_symlink())
            atalho.write_text("meu comando")
            self.rodar_instalador(home, "linux")
            self.assertEqual(atalho.read_text(), "meu comando")

    def instalar(self, sistema, vault=True):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        perfil = (RAIZ / "perfil.exemplo.toml").read_text(encoding="utf-8")
        if not vault:
            perfil = perfil.replace('vault = "~/Workspace/projects/notas"', 'vault = ""')
        (home / "perfil.toml").write_text(perfil, encoding="utf-8")
        saida = self.rodar_instalador(home, sistema)
        manifesto = json.loads((home / ".config/kit-mausbot/instalado.json").read_text())
        self.assertTrue(manifesto["agendamento"])
        self.assertTrue(all(Path(a).is_file() and "mausbot" not in Path(a).name for a in manifesto["agendamento"]))
        self.assertTrue((home / ".config/kit-mausbot/conhecer.md").is_file())
        s = json.loads((home / ".claude/settings.json").read_text())
        self.assertEqual(s["autoCompactWindow"], 200000)
        self.assertEqual((home / ".agents/AGENTS.md").read_bytes(), (home / ".codex/AGENTS.md").read_bytes())
        self.assertEqual((home / ".agents/AGENTS.md").read_bytes(), (home / ".gemini/GEMINI.md").read_bytes())
        self.assertEqual((home / ".agents/skills/prompt-por-modelo/SKILL.md").read_bytes(),
                         (home / ".gemini/skills/prompt-por-modelo/SKILL.md").read_bytes())
        return home, saida

    def sem_campos(self, home):
        for f in home.rglob("*"):
            if f.is_file() and not f.name.endswith(".xml") and f.name != "mcp-sync" and f != home / "perfil.toml":
                txt = f.read_bytes().decode("utf-8", "replace")
                self.assertIsNone(re.search(r"(?<![$\w{])\{\{[A-Z]+\}\}", txt), f"campo sem trocar em {f}")

    def test_linux(self):
        home, saida = self.instalar("linux")
        self.sem_campos(home)
        timer = (home / ".config/systemd/user/kit-ciclo-diario.timer").read_text()
        self.assertIn("OnCalendar=*-*-* 06:15:00", timer)
        self.assertIn("Persistent=true", timer)
        self.assertEqual(sorted(p.name for p in (home / ".config/systemd/user").iterdir()),
                         ["kit-ciclo-diario.service", "kit-ciclo-diario.timer"])
        self.assertEqual((home / ".local/bin/kit-gerar-equipe").resolve(), RAIZ / "kit/mausbot/gerar_equipe.py")
        self.assertTrue((home / ".local/bin/warp-sessao").is_symlink())
        self.assertTrue((home / ".claude/skills/prompt-por-modelo").is_symlink())
        self.assertIn("@~/.agents/AGENTS.md", (home / ".claude/CLAUDE.md").read_text())
        s = json.loads((home / ".claude/settings.json").read_text())
        self.assertIn("onde-estamos.sh", s["hooks"]["SessionStart"][0]["hooks"][0]["command"])
        p = tomllib.loads((home / ".config/kit-mausbot/perfil.toml").read_text())
        self.assertTrue(p["diario"]["pasta"].startswith(str(home)))
        self.assertTrue((home / "Workspace/projects/notas/10-pessoal/08-execucao/diario").is_dir())
        self.assertTrue((home / "Workspace/projects/lancador/metodo/00_PRINCIPIOS.md").exists())
        self.assertIn("Ana", (home / ".agents/AGENTS.md").read_text())

    def test_rodar_duas_vezes_nao_cria_copias(self):
        home, _ = self.instalar("linux")
        self.rodar_instalador(home, "linux")
        self.assertEqual(list(home.rglob("*.antes-kit-*")), [], "segunda rodada igual não guarda cópia")

    def test_reinstalacao_preserva_respostas_de_conhecer(self):
        home, _ = self.instalar("linux")
        conhecer = home / ".config/kit-mausbot/conhecer.md"
        preenchido = conhecer.read_bytes() + "\nResposta fictícia: começo o dia às 8h.\n".encode("utf-8")
        conhecer.write_bytes(preenchido)

        self.rodar_instalador(home, "linux")

        self.assertEqual(conhecer.read_bytes(), preenchido)
        self.assertEqual(list(conhecer.parent.glob("conhecer.md.antes-kit-*")), [])

    def test_hooks_de_outros_ficam(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        (home / ".claude").mkdir()
        meu = {"type": "command", "command": "meu-gancho.sh"}
        (home / ".claude/settings.json").write_text(json.dumps({"theme": "dark", "hooks": {"Stop": [{"matcher": "", "hooks": [meu]}]}}))
        (home / "perfil.toml").write_text((RAIZ / "perfil.exemplo.toml").read_text(encoding="utf-8"), encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.startswith(("XDG_", "CLAUDE"))}
        env.update(HOME=str(home), GIT_CONFIG_GLOBAL=os.devnull)
        subprocess.run([sys.executable, str(RAIZ / "kit/instalar.py"), "--sistema", "linux", "--perfil",
                        str(home / "perfil.toml"), "--sem-mcp-sync"], env=env, capture_output=True, check=True)
        s = json.loads((home / ".claude/settings.json").read_text())
        self.assertEqual(s["theme"], "dark")
        self.assertEqual(s["autoCompactWindow"], 200000)
        cmds = [h["command"] for g in s["hooks"]["Stop"] for h in g["hooks"]]
        self.assertIn("meu-gancho.sh", cmds)
        self.assertEqual(sum("ticktick-diario" in c for c in cmds), 1)
        self.assertTrue(list((home / ".claude").glob("settings.json.antes-kit-*")), "guardou a versão anterior")

    def test_edicao_local_guardada_com_aviso(self):
        home, _ = self.instalar("linux")
        regras = home / ".agents/AGENTS.md"
        regras.write_text("minhas regras")
        mensagem = self.rodar_instalador(home, "linux")
        self.assertIn("sua edição local", mensagem)
        copias = list(regras.parent.glob("AGENTS.md.antes-kit-*"))
        self.assertEqual([p.read_text() for p in copias], ["minhas regras"])
        self.assertIn(str(copias[0]), mensagem)
        self.rodar_instalador(home, "linux")
        self.assertEqual(list(regras.parent.glob("AGENTS.md.antes-kit-*")), copias)

    def test_mac(self):
        home, _ = self.instalar("mac")
        p = plistlib.loads((home / "Library/LaunchAgents/kit-ciclo-diario.plist").read_bytes())
        self.assertEqual(p["Label"], "kit-ciclo-diario")
        self.assertEqual(p["StartCalendarInterval"], {"Hour": 6, "Minute": 15})
        self.assertTrue(p["ProgramArguments"][1].endswith("ciclo_diario.py"))
        self.assertEqual([a.name for a in (home / "Library/LaunchAgents").glob("*.plist")], ["kit-ciclo-diario.plist"])

    def test_plano_b_windows_legado(self):
        home, _ = self.instalar("windows", vault=False)
        self.sem_campos(home)
        ns = {"t": "http://schemas.microsoft.com/windows/2004/02/mit/task"}
        xml = ET.fromstring((home / ".config/kit-mausbot/agendamento/kit-ciclo-diario.xml").read_bytes().decode("utf-16"))
        self.assertEqual(xml.find("t:RegistrationInfo/t:URI", ns).text, "\\kit-ciclo-diario")
        self.assertTrue(xml.find("t:Triggers/t:CalendarTrigger/t:StartBoundary", ns).text.endswith("T06:15:00"))
        self.assertEqual(xml.find("t:Settings/t:StartWhenAvailable", ns).text, "true")
        self.assertEqual([a.name for a in (home / ".config/kit-mausbot/agendamento").glob("*.xml")],
                         ["kit-ciclo-diario.xml"])
        self.assertIn("gerar_equipe.py", (home / ".local/bin/kit-gerar-equipe.cmd").read_text())
        self.assertIn("ticktick_diario.py", (home / ".local/bin/ticktick-diario.cmd").read_text())
        g = json.loads((home / ".agents/mcp/global.json").read_text())
        self.assertEqual(g["mcpServers"]["context7"]["command"], "cmd")
        s = json.loads((home / ".claude/settings.json").read_text())
        self.assertIn("onde-estamos.ps1", s["hooks"]["SessionStart"][0]["hooks"][0]["command"])
        self.assertFalse((home / ".claude/skills/prompt-por-modelo").is_symlink(), "no Windows é cópia")
        self.assertEqual(tomllib.loads((home / ".config/kit-mausbot/perfil.toml").read_text())["diario"]["pasta"], "",
                         "sem vault, o diário fica desligado")
        self.assertTrue((home / ".agents/hooks/onde-estamos.ps1").read_bytes().startswith(b"\xef\xbb\xbf"), "BOM")


if __name__ == "__main__":
    unittest.main()
