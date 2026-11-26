"""Diário no vault e saída das tarefas do terminal do TickTick.

Rodar: python3 -m unittest discover -s tests -v
A nota do dia vai para uma pasta temporária e o TickTick é o servidor falso.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_ticktick_diario import DiarioBase  # noqa: E402
from test_ticktick_etapas import fixtures  # noqa: E402
from test_ticktick_mausbot import CHAT, ETAPAS_1, MausBase  # noqa: E402


class VaultBase(DiarioBase):
    def nota(self):
        [n] = sorted((Path(self.tmp.name) / "diario").glob("*.md"))
        return n

    def linhas(self):
        return [ln[8:] for ln in self.nota().read_text().splitlines() if ln.startswith("- ")]

    def turno(self, pedido="corrigir o checkout que quebrou", a="Vou reproduzir o erro.", b="Agora corrijo o cupom."):
        self.pedido(pedido)
        self.acao(a)
        self.sync(self.acao(b))

    def um_tarefa(self):
        [t] = self.fake.tasks.values()
        return t

    def apagou(self):
        return [p for m, p, _ in self.fake.calls if m == "DELETE"]


class TestDiario(VaultBase):
    def test_nota_do_dia_com_titulo_link_e_linhas(self):
        self.turno()
        self.assertEqual(self.linhas(), ["Vou reproduzir o erro"], "só o que já foi concluído")
        self.fim()
        texto = self.nota().read_text()
        self.assertTrue(texto.startswith("---\ntitle: Diário 20"))
        self.assertIn("\n# Diário 20", texto)
        self.assertIn("### 🟠 meu-site: corrigir o checkout que quebrou\n- ", texto)
        self.assertRegex(texto, r"\n- \d\d:\d\d Vou reproduzir o erro\n- \d\d:\d\d Agora corrijo o cupom\n")

    def test_data_e_hora_do_fuso(self):
        st = {"key": "k", "diario_fila": [{"ts": 1795660200.0, "texto": "x", "titulo": "t"}]}  # 02:30 UTC de 26/11
        self.d.escrever_diario(st)
        self.assertEqual(self.nota().name, "2026-11-25.md")
        self.assertIn("- 23:30 x", self.nota().read_text())

    def test_cada_etapa_uma_vez_so(self):
        self.turno()
        self.fim()
        self.fim()
        self.acao()
        self.fim()
        self.assertEqual(self.linhas(), ["Vou reproduzir o erro", "Agora corrijo o cupom"])

    def test_etapas_juntadas_entram_todas(self):
        self.pedido("x y z")
        for i in range(self.d.MAX_ETAPAS + 5):
            self.acao(f"Vou fazer a etapa número {i}.")
        self.fim()
        self.assertEqual(self.linhas(), [f"Vou fazer a etapa número {i}" for i in range(self.d.MAX_ETAPAS + 5)])

    def test_acrescenta_na_secao_certa_sem_mexer_no_que_o_dono_escreveu(self):
        self.turno()
        n = self.nota()
        n.write_text(n.read_text() + "anotação dele na sessão\n\n## Minhas notas\n\ntexto livre sem quebra no fim")
        antes = n.read_text()
        self.fim()
        depois = n.read_text()
        self.assertRegex(depois, r"anotação dele na sessão\n- \d\d:\d\d Agora corrijo o cupom\n\n## Minhas notas")
        self.assertTrue(depois.endswith("## Minhas notas\n\ntexto livre sem quebra no fim"))
        self.assertTrue(depois.startswith(antes.split("anotação dele")[0]))
        # sessão nova entra dentro de "Etapas concluídas", antes das notas dele
        outra = {"key": "k", "diario_fila": [{"ts": __import__("time").time(), "texto": "z", "titulo": "🟢 outra"}]}
        self.d.escrever_diario(outra)
        self.assertLess(n.read_text().index("### 🟢 outra"), n.read_text().index("## Minhas notas"))

    def test_sessoes_com_o_mesmo_titulo_nao_se_misturam(self):
        for k in ("a", "b"):
            self.d.escrever_diario({"key": k, "diario_fila": [{"ts": 1795622400.0, "texto": k, "titulo": "T"}]})
        self.assertIn("### T (2)\n- ", self.nota().read_text())

    def test_falha_na_escrita_vai_para_o_log_e_tenta_depois(self):
        pasta = Path(self.tmp.name) / "diario"
        pasta.write_text("um arquivo no lugar da pasta")
        self.turno()
        self.sync(self.fim())
        self.assertEqual(len(self.estado()["diario_fila"]), 2)
        self.assertIn("diário: não escrevi", (self.m.STATE_DIR / "log").read_text())
        self.assertEqual(self.apagou(), [], "sem registro no diário a tarefa não sai")
        pasta.unlink()
        self.sync(self.fim())
        self.assertEqual(len(self.linhas()), 2)
        self.assertEqual(self.fake.tasks, {})

    def test_estado_antigo_nao_despeja_etapas_velhas(self):
        st = self.m.new_state("claude-s1", "claude", {"session": "s1"})
        st["steps"] = [{"id": "d1", "text": "etapa de ontem aqui", "done": True}]
        st["seq"] = 1
        self.m.write_json(self.m.session_path("claude-s1"), st)
        self.acao("Vou continuar de onde parei.")
        self.fim()
        self.assertEqual(self.linhas(), ["Vou continuar de onde parei"])

    def test_diario_desligado_volta_a_so_concluir(self):
        self.m.STATE_DIR.mkdir(parents=True, exist_ok=True)
        (self.m.STATE_DIR / "sem-diario").touch()
        self.turno()
        self.sync(self.fim())
        self.assertFalse((Path(self.tmp.name) / "diario").exists())
        self.assertEqual(self.um_tarefa()["status"], 2)
        self.assertEqual(self.apagou(), [])

    def test_lista_propria_da_ia(self):
        key = None
        for p in fixtures("claude"):
            k = self.d.handle_diario("claude", json.dumps(dict(p, session_id="s1")).encode())[0]
            if k:
                key = k
                self.sync(k)
        self.assertEqual(self.linhas(), ["passo um", "passo dois", "passo tres"])
        self.assertEqual(self.um_tarefa()["status"], 0, "tudo feito no meio do turno: ainda não sai")
        self.sync(self.fim())
        self.assertEqual(self.fake.tasks, {})
        self.assertEqual(self.apagou().__len__(), 1)
        self.assertEqual(key, "claude-s1")

    def test_lista_com_etapa_por_fazer_fica(self):
        for p in fixtures("claude")[:-1]:
            k = self.d.handle_diario("claude", json.dumps(dict(p, session_id="s1")).encode())[0]
            if k:
                self.sync(k)
        self.assertIsNone(self.fim())
        self.assertEqual(self.um_tarefa()["status"], 0)
        self.assertEqual(self.apagou(), [])


class TestSaidaDoTickTick(VaultBase):
    def test_turno_novo_depois_da_saida_abre_tarefa_nova(self):
        self.turno()
        velha = self.um_tarefa()["id"]
        self.sync(self.fim())
        self.assertEqual(self.fake.tasks, {})
        self.assertNotIn(velha, self.m.session_path("claude-s1").read_text(), "o estado esquece o id")
        n = len(self.fake.calls)
        self.turno("agora arruma o deploy do site", "Vou olhar o deploy.", "Agora ajusto o workflow.")
        nova = self.um_tarefa()
        self.assertNotEqual(nova["id"], velha)
        self.assertEqual([i["title"] for i in nova["items"]], ["Vou olhar o deploy", "Agora ajusto o workflow"])
        self.assertFalse([p for _, p, _ in self.fake.calls[n:] if velha in p], "nada vai para o id apagado")

    def test_turno_novo_sem_pedido_tambem_abre_tarefa_nova(self):
        self.turno()
        self.sync(self.fim())
        self.acao("Vou voltar ao trabalho agora.")
        self.sync(self.acao("Agora confiro o resultado."))
        self.assertEqual([i["title"] for i in self.um_tarefa()["items"]],
                         ["Vou voltar ao trabalho agora", "Agora confiro o resultado"])

    def test_turno_novo_no_meio_do_sync_nao_perde_nada(self):
        self.turno()
        key = self.fim()
        apagar = self.api.delete_task

        def apagar_com_turno_no_meio(pid, tid):
            self.pedido("mais uma coisa no meio")
            self.acao("Vou fazer o extra pedido.")
            return apagar(pid, tid)

        self.api.delete_task = apagar_com_turno_no_meio
        self.m.cmd_sync(key, api=self.api)
        st = self.estado()
        self.assertIsNone(st["task"])
        self.assertEqual([s["text"] for s in st["steps"]], ["Vou fazer o extra pedido"])

    def test_linha_falta_nunca_e_apagada(self):
        for campo, linha in (("content", "Falta você: escolher o login"), ("desc", "**Falta de você** testar"),
                             ("content", "- Falta: responder")):
            with self.subTest(linha=linha):
                self.fake.tasks.clear()
                self.m.session_path("claude-s1").unlink(missing_ok=True)
                self.turno()
                t = self.um_tarefa()
                t[campo] = "claude · /x\n" + linha
                self.sync(self.fim())
                self.assertEqual(self.apagou(), [])
                self.assertEqual((t["status"], t[campo]), (0, "claude · /x\n" + linha))
                self.assertTrue(all(i["status"] == 1 for i in t["items"]))

    def test_falta_no_meio_da_frase_nao_segura(self):
        self.assertFalse(self.m.tem_falta({"content": "claude · /x\nvi a falta de um teste"}))

    def test_so_apaga_a_propria_tarefa(self):
        self.turno()
        minha = self.um_tarefa()
        self.fake.tasks["alheia"] = {"id": "alheia", "projectId": minha["projectId"], "status": 0}
        self.sync(self.fim())
        self.assertEqual(list(self.fake.tasks), ["alheia"])

    def test_404_vai_para_o_log_e_o_id_e_esquecido(self):
        self.turno()
        self.fake.tasks.clear()  # apagada à mão no app
        self.assertEqual(self.m.cmd_sync(self.fim(), api=self.api), 0)
        self.assertIn("não apaguei a tarefa", (self.m.STATE_DIR / "log").read_text())
        self.assertIsNone(self.estado()["task"])

    def test_sem_rede_vai_para_o_log_e_a_tarefa_continua_no_estado(self):
        self.turno()
        tid = self.um_tarefa()["id"]
        key = self.fim()
        fora = self.m.TickTick("x", base="http://127.0.0.1:9/open/v1", timeout=1)
        self.assertEqual(self.m.cmd_sync(key, api=fora), 0)
        self.assertIn("não apaguei a tarefa", (self.m.STATE_DIR / "log").read_text())
        self.assertEqual(self.estado()["task"]["id"], tid)
        self.sync(self.fim())  # o fim de turno seguinte tenta de novo
        self.assertEqual(self.fake.tasks, {})

    def test_delete_recusado_nao_conclui(self):
        self.turno()
        key = self.fim()

        def recusa(pid, tid):
            raise self.m.ApiError(500, "x")

        self.api.delete_task = recusa
        self.m.cmd_sync(key, api=self.api)
        self.assertEqual(self.um_tarefa()["status"], 0)
        self.assertEqual(self.estado()["task"]["id"], self.um_tarefa()["id"])

    def test_turno_que_acaba_antes_do_sync_nao_cria_tarefa(self):
        self.pedido("x y z")
        self.acao("Vou fazer a parte um.")
        self.acao("Agora a parte dois.")
        self.sync(self.fim())
        self.assertEqual(self.fake.calls, [])
        self.assertEqual(len(self.linhas()), 2)


class TestDiarioMausBot(MausBase):
    def nota(self):
        return "".join(n.read_text() for n in sorted((Path(self.tmp.name) / "diario").glob("*.md")))

    def test_chat_entra_no_diario_uma_vez_e_a_tarefa_fica(self):
        self.copiar("1-antes-da-compactacao.jsonl")
        self.passada()
        self.copiar("2-depois-da-compactacao.jsonl", mtime=self.agora + 30)
        self.passada(agora=self.agora + 90)
        nota = self.nota()
        self.assertIn("### 💬 Maestro: Organizando tarefas do dia\n", nota)
        for e in ETAPAS_1:
            self.assertEqual(nota.count(e), 1)
        [t] = self.tarefas()
        self.assertEqual(t["status"], 0)
        self.assertFalse([1 for m, _, _ in self.fake.calls if m == "DELETE"])

    def test_cursor_perdido_nao_duplica_linha(self):
        self.copiar("1-antes-da-compactacao.jsonl")
        self.passada()
        (self.m.STATE_DIR / "mausbot.json").unlink()
        self.passada(agora=self.agora + 120)
        self.assertEqual(self.nota().count(ETAPAS_1[0]), 1)

    def test_vault_fora_o_timer_escreve_depois(self):
        pasta = Path(self.tmp.name) / "diario"
        pasta.write_text("x")
        self.copiar("1-antes-da-compactacao.jsonl")
        self.assertEqual(self.passada()["erros"], 0)
        self.assertEqual(len(self.tarefas()), 1)
        pasta.unlink()
        self.passada(agora=self.agora + 120)
        self.assertIn(ETAPAS_1[1], self.nota())

    def test_mensagem_na_mesma_string_do_aviso_do_sistema(self):
        msg = ("<system-reminder>\nFile locations...\n</system-reminder>\n\n"
               "Current time when this message was sent: x\n\nArruma o login do site")
        self.assertEqual(self.d.pedido_mausbot(msg), "Arruma o login do site")
        self.pasta(CHAT).joinpath("s.jsonl").write_text(json.dumps(
            {"type": "user", "uuid": "u1", "timestamp": "2026-11-25T10:00:00Z",
             "message": {"role": "user", "content": msg}}) + "\n")
        self.passada()
        self.assertEqual(self.estado()["prompt"], "Arruma o login do site")
