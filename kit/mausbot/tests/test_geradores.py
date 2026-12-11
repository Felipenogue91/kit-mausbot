import base64
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[3]
MAUSBOT = RAIZ / "kit" / "mausbot"
FIXTURE = Path(__file__).parent / "fixtures" / "soul.md"
CAMPOS_OFICIAIS_BOT = {
    "name", "was", "team", "title", "description", "chief", "manages", "soul",
    "model", "effort", "approval", "computer", "cwd", "browser", "tools", "skills",
}


class GeradoresTest(unittest.TestCase):
    def setUp(self):
        temporario = tempfile.TemporaryDirectory()
        self.addCleanup(temporario.cleanup)
        self.raiz = Path(temporario.name)
        self.home = self.raiz / "conta"
        (self.home / "projetos" / "notas").mkdir(parents=True)
        self.perfil = self.raiz / "perfil.toml"
        self.perfil.write_text(
            """
[dono]
nome = "Ana"
fuso = "America/Sao_Paulo"
silencio = "23:00–06:00"
hora_briefing = "08:05"
hora_boa_noite = "20:45"
[pastas]
projetos = "~/projetos"
vault = "~/projetos/notas"
[equipe]
opcionais = ["Studio", "Marketing", "Content Intelligence", "SEO", "BRAIN"]
[chefe]
nome = "Bode de Teste"
foto = "foto.png"
[credenciais]
valor = "segredo-fora-dos-campos"
""",
            encoding="utf-8",
        )
        for nome in ("equipe.yaml", "automacoes.yaml"):
            shutil.copyfile(RAIZ / nome, self.raiz / nome)
        self.soul = self.raiz / "kit" / "orquestrador" / "soul.md"
        self.soul.parent.mkdir(parents=True)
        shutil.copyfile(FIXTURE, self.soul)
        self.skill = self.raiz / "kit" / "skills" / "modo-zoeira" / "SKILL.md"
        self.skill.parent.mkdir(parents=True)
        self.skill.write_text(
            "---\nname: modo-zoeira\ndescription: Skill de teste.\n---\n\n{{NOME_DO_CHEFE}}, use humor.\n",
            encoding="utf-8",
        )
        self.foto = self.raiz / "foto.png"
        self.foto.write_bytes(base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII="
        ))
        self.config = self.home / ".config" / "kit-mausbot"

    def executar(self, comando, *args, espera=0, perfil=True):
        comando = [sys.executable, str(MAUSBOT / f"{comando}.py"), "--equipe", str(self.raiz / "equipe.yaml")]
        if perfil:
            comando.extend(["--perfil", str(self.perfil)])
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home), KIT_MAUSBOT_PERFIL=str(self.perfil))
        processo = subprocess.run([*comando, *args], env=env, text=True, capture_output=True)
        self.assertEqual(processo.returncode, espera, processo.stdout + processo.stderr)
        return processo

    def ler_team(self):
        caminho = self.config / "equipe-mausbot.yaml"
        texto = caminho.read_text(encoding="utf-8")
        self.assertNotIn("{{", texto)
        self.assertNotRegex(texto, r"(?i)\b(token|password|secret|engines|key)\s*:")
        self.assertNotIn("segredo-fora-dos-campos", texto)
        return yaml.safe_load(texto)

    def test_team_file_com_os_campos_oficiais(self):
        resultado = self.executar("gerar_equipe", perfil=False)
        equipe = self.ler_team()
        self.assertEqual(set(equipe), {"version", "teams", "bots"})
        self.assertEqual(equipe["version"], 1)
        self.assertEqual(len(equipe["bots"]), 10)
        for time in equipe["teams"]:
            self.assertEqual(set(time), {"name"})
            self.assertEqual(sum(bot["chief"] for bot in equipe["bots"] if bot["team"] == time["name"]), 1)
        for bot in equipe["bots"]:
            self.assertLessEqual(set(bot), CAMPOS_OFICIAIS_BOT)
            self.assertLess(len(bot["soul"].encode("utf-8")), 24000)
            self.assertRegex(bot["model"], r"^[^/]+/[^/]+$")
            nativas, *mcps = bot["tools"]["allow"]
            self.assertEqual(nativas, "native:*")
            self.assertIn("mcp:agents:*", mcps)
            self.assertTrue(all(re.fullmatch(r"mcp:[^:]+:\*", x) for x in mcps))
            if "cwd" in bot:
                self.assertTrue(Path(bot["cwd"]).is_absolute())
        chefe = equipe["bots"][0]
        self.assertEqual(chefe["name"], "Bode de Teste")
        self.assertIn("23:00–06:00", chefe["soul"])
        self.assertIn(str(self.home).replace("\\", "/"), chefe["soul"])
        self.assertIn("Secretária", chefe["soul"])
        skill = chefe["skills"][0]
        self.assertEqual(set(skill), {"file", "enabled"})
        self.assertIs(skill["enabled"], True)
        skill_instalada = (self.config / skill["file"]).read_text(encoding="utf-8")
        self.assertIn("Bode de Teste, use humor.", skill_instalada)
        self.assertNotIn("{{", skill_instalada)
        self.assertIn("Formato → Círculo", resultado.stdout)

    def test_perfil_antigo_sem_vault_e_conteudo_sem_studio(self):
        self.perfil.write_text(
            '[dono]\nnome = "Ana"\nfuso = "UTC"\n[pastas]\nprojetos = "~/projetos"\n'
            '[equipe]\nopcionais = ["SEO", "BRAIN"]\n', encoding="utf-8",
        )
        self.executar("gerar_equipe")
        equipe = self.ler_team()
        padrao = yaml.safe_load((RAIZ / "equipe.yaml").read_text(encoding="utf-8"))["chefe_padrao"]
        self.assertEqual(equipe["bots"][0]["name"], padrao["nome"])
        self.assertIn("22:00–07:00", equipe["bots"][0]["soul"])
        self.assertEqual(len(equipe["teams"]), 1)
        self.assertEqual(equipe["bots"][-1]["name"], "SEO")

    def test_soul_rejeita_campo_desconhecido_e_limite_em_bytes(self):
        for conteudo, mensagem in [
            ("{{ SEM_VALOR }}", "campo sem valor: SEM_VALOR"),
            ("á" * 12000, "menos de 24.000 bytes"),
        ]:
            with self.subTest(mensagem=mensagem):
                self.soul.write_text(conteudo, encoding="utf-8")
                resultado = self.executar("gerar_equipe", espera=1)
                self.assertIn(mensagem, resultado.stderr)
                self.assertFalse((self.config / "equipe-mausbot.yaml").exists())

    def test_template_botmrr_com_skill_e_foto_circular(self):
        self.executar("gerar_equipe", "--template")
        pasta = self.config / "departamento"
        _, yaml_texto, _ = (pasta / "team.md").read_text(encoding="utf-8").split("---\n", 2)
        template = yaml.safe_load(yaml_texto)
        self.assertEqual(template["botmrr"], 2)
        chefe = template["agents"][0]
        self.assertEqual(template["team"]["leader"], chefe["key"])
        self.assertEqual(chefe["appearance"]["avatarCrop"], "circle")
        self.assertEqual((pasta / chefe["appearance"]["avatar"]).read_bytes(), self.foto.read_bytes())
        skill_importada = (pasta / "skills" / chefe["skills"][0] / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Bode de Teste, use humor.", skill_importada)
        self.assertNotIn("{{", skill_importada)
        for bot in template["agents"]:
            self.assertTrue({"model", "approval", "cwd", "tools"}.isdisjoint(bot))
        self.assertNotIn("segredo-fora-dos-campos", yaml_texto)
        self.assertNotIn("{{", yaml_texto)

    def test_rotinas_pausadas_e_horarios_do_perfil(self):
        args = ("--automacoes", str(self.raiz / "automacoes.yaml"))
        self.executar("gerar_rotinas", *args)
        mensagens = {p.stem: p.read_text(encoding="utf-8") for p in self.config.glob("rotinas-*.md")}
        self.assertEqual(set(mensagens), {"rotinas-Secretária", "rotinas-Bode de Teste", "rotinas-BRAIN", "rotinas-SEO"})
        for texto in mensagens.values():
            self.assertNotIn("{{", texto)
            self.assertNotIn("💬", texto)
            self.assertIn("todas **PAUSADAS**", texto)
            self.assertEqual(texto.count("## "), texto.count("Estado ao criar: **PAUSADA**"))
        chefe = mensagens["rotinas-Bode de Teste"]
        self.assertIn("Cron `5 8 * * *`, fuso `America/Sao_Paulo`", chefe)
        self.assertIn("Cron `45 20 * * *`", chefe)
        self.assertIn("Retorno da cota de `claude`", chefe)
        self.assertIn("Cron `0 6 * * *`", mensagens["rotinas-Secretária"])
        self.assertIn("08:05", mensagens["rotinas-Secretária"])
        self.assertIn("ticktick-diario resumo", mensagens["rotinas-Secretária"])

    def test_rotinas_sem_bots_opcionais(self):
        texto = self.perfil.read_text(encoding="utf-8")
        self.perfil.write_text(re.sub(r"opcionais = .*", "opcionais = []", texto), encoding="utf-8")
        self.executar("gerar_rotinas", "--automacoes", str(self.raiz / "automacoes.yaml"))
        self.assertEqual({p.stem for p in self.config.glob("rotinas-*.md")},
                         {"rotinas-Secretária", "rotinas-Bode de Teste"})


if __name__ == "__main__":
    unittest.main()
