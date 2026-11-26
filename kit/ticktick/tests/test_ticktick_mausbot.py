"""Testes da parte do MausBot (`ticktick-diario mausbot`).

Rodar: python3 -m unittest discover -s tests -v
A fixture é um chat do MausBot (bot Maestro) com textos de exemplo com os dados pessoais trocados:
tests/fixtures/mausbot/1-antes-da-compactacao.jsonl é a primeira sessão do chat, e
2-depois-da-compactacao.jsonl é a sessão aberta depois do /compact, que começa com a cópia
da primeira. Usa o mesmo servidor falso da API; nada aqui fala com o TickTick de verdade.
"""
import importlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_ticktick_etapas import FIX, ROOT, Base  # noqa: E402

BOT = "0000008c-0000-4000-8000-00000000008c"
CHAT = "0000008d-0000-4000-8000-00000000008d"
ROTINA = "11111111-2222-3333-4444-555555555555"
FECHADO = "66666666-7777-8888-9999-000000000000"
FX = FIX / "mausbot"
ETAPAS_1 = ["Vou olhar rapidinho a lista de compras e as receitas da semana, pra propor um cardápio co…",
            "Vou conferir se a receita de sopa usa os mesmos legumes da salada"]


class MausBase(Base):
    def setUp(self):
        super().setUp()
        t = Path(self.tmp.name)
        self.app, self.proj = t / "openmausbot", t / "projects"
        self.app.mkdir()
        self.proj.mkdir()
        os.environ["TICKTICK_ETAPAS_MAUSBOT_DIR"] = str(self.app)
        os.environ["TICKTICK_ETAPAS_MAUSBOT_PROJETOS"] = str(self.proj)
        import ticktick_diario
        self.d = importlib.reload(ticktick_diario)
        self.agora = time.time()
        self.chats = {CHAT: {"threadId": CHAT, "title": "Organizando tarefas do dia"},
                      ROTINA: {"threadId": ROTINA, "title": "Briefing do dia · Nov 25", "routineRunId": "r1"},
                      FECHADO: {"threadId": FECHADO, "title": "Chat já encerrado",
                                "closedBy": {"botId": BOT, "name": "Maestro", "at": 1}}}
        self.gravar_bots()

    def tearDown(self):
        for k in ("TICKTICK_ETAPAS_MAUSBOT_DIR", "TICKTICK_ETAPAS_MAUSBOT_PROJETOS"):
            os.environ.pop(k, None)
        super().tearDown()

    def gravar_bots(self):
        bots = [{"id": BOT, "threadId": CHAT, "name": "Maestro", "tasks": list(self.chats.values())}]
        (self.app / "bots.json").write_text(json.dumps(bots))

    def pasta(self, tid):
        p = self.proj / f"-casa-exemplo--openmausbot-task-workspaces-{BOT}-{tid}"
        p.mkdir(exist_ok=True)
        return p

    def copiar(self, nome, tid=CHAT, destino=None, mtime=None):
        dst = self.pasta(tid) / (destino or nome)
        shutil.copy(FX / nome, dst)
        mt = mtime or self.agora
        os.utime(dst, (mt, mt))
        return dst

    def passada(self, **kw):
        kw.setdefault("agora", self.agora + 60)
        return self.d.varrer_mausbot(api=self.api, **kw)

    def tarefas(self):
        return list(self.fake.tasks.values())

    def itens(self, t):
        return [(i["title"], i["status"]) for i in t["items"]]

    def estado(self, tid=CHAT):
        return json.loads(self.m.session_path(f"mausbot-{tid}").read_text())


class TestPedido(MausBase):
    def test_tira_o_que_o_mausbot_poe_em_volta(self):
        p = self.d.pedido_mausbot
        msg = ("Current time when this message was sent: Wednesday, 2026-11-25 12:04 America/Sao_Paulo.\n\n"
               "Recalled for this message — passages.\n\n[1] memory/x.md: Vou fazer outra coisa\n"
               "[end of recalled passages — the message follows]\n\nPera, não entendi, me explica melhor.")
        self.assertEqual(p(msg), "Pera, não entendi, me explica melhor.")
        msg2 = ("Current time when this message was sent: x\n\nlast messages...\n"
                "[End of those messages. Now reply to the user's latest message:]\n\nAbre sim, opus em high")
        self.assertEqual(p(msg2), "Abre sim, opus em high")
        self.assertEqual(p("Current time when this message was sent: x\n\nOi, tudo bem por aí?"), "Oi, tudo bem por aí?")
        self.assertEqual(p("<system-reminder>\nFile locations...\n</system-reminder>"), "")
        self.assertEqual(p("This session is being continued from a previous conversation..."), "")
        self.assertEqual(p("[Image: source: /tmp/a.png]\n\no que é isso aqui na tela"), "o que é isso aqui na tela")

    def test_chats_do_bots_json(self):
        c = self.d.chats_mausbot()
        self.assertEqual(c[CHAT], {"bot": "Maestro", "titulo": "Organizando tarefas do dia", "fora": False, "fechado": ""})
        self.assertTrue(c[ROTINA]["fora"])
        self.assertEqual(c[FECHADO]["fechado"], "fechado")
        self.assertEqual(self.d._titulo_chat("Título: Vigia de custo"), "Vigia de custo")
        self.assertEqual(self.d._titulo_chat("<contexto>"), "")


class TestPassada(MausBase):
    def test_chat_real_vira_uma_tarefa_que_nao_fecha_no_fim_do_turno(self):
        self.copiar("1-antes-da-compactacao.jsonl")
        r = self.passada()
        self.assertEqual(r["erros"], 0)
        [t] = self.tarefas()
        self.assertEqual(t["title"], "💬 Maestro: Organizando tarefas do dia")
        self.assertEqual(self.itens(t), [(ETAPAS_1[0], 1), (ETAPAS_1[1], 1)], "turnos terminaram: etapas marcadas")
        self.assertEqual(t["status"], 0, "sem evento de fim de sessão no MausBot: a tarefa fica aberta")
        for i, _ in self.itens(t):
            self.assertNotIn("Read", i, "o resumo em inglês do comando não vira etapa (só frase de intenção)")

    def test_rotina_e_chat_fechado_ficam_de_fora(self):
        self.copiar("1-antes-da-compactacao.jsonl", tid=ROTINA)
        self.copiar("1-antes-da-compactacao.jsonl", tid=FECHADO)
        self.passada()
        self.assertEqual(self.tarefas(), [])
        self.assertFalse(self.m.session_path(f"mausbot-{ROTINA}").exists())

    def test_chat_antigo_visto_pela_primeira_vez_nao_vira_tarefa(self):
        self.copiar("1-antes-da-compactacao.jsonl", mtime=self.agora - 5 * 86400)
        self.passada()
        self.assertEqual(self.tarefas(), [])

    def test_so_le_o_que_mudou_e_a_copia_da_compactacao_nao_repete(self):
        self.copiar("1-antes-da-compactacao.jsonl")
        self.passada()
        n_calls = len(self.fake.calls)
        r = self.passada()
        self.assertEqual(r["arquivos_lidos"], 0)
        self.assertEqual(len(self.fake.calls), n_calls, "nada mudou: nenhuma chamada à API")
        # o MausBot compacta e abre outro .jsonl, que começa com a cópia do chat inteiro
        self.copiar("2-depois-da-compactacao.jsonl", mtime=self.agora + 30)
        r = self.passada(agora=self.agora + 90)
        self.assertEqual(r["arquivos_lidos"], 1)
        [t] = self.tarefas()
        textos = [i for i, _ in self.itens(t)]
        self.assertEqual(textos[:2], ETAPAS_1)
        self.assertEqual(len(textos), len(set(textos)), "nenhuma etapa repetida")
        self.assertEqual(self.estado()["key"], f"mausbot-{CHAT}")

    def test_os_dois_arquivos_na_primeira_passada(self):
        self.copiar("1-antes-da-compactacao.jsonl", mtime=self.agora - 600)
        self.copiar("2-depois-da-compactacao.jsonl")
        self.passada()
        [t] = self.tarefas()
        self.assertEqual([i for i, _ in self.itens(t)], ETAPAS_1)

    def test_linha_pela_metade_espera_a_proxima_passada(self):
        linhas = (FX / "1-antes-da-compactacao.jsonl").read_text().splitlines(True)
        arq = self.pasta(CHAT) / "s.jsonl"
        corte = 47  # a linha 47 é a resposta com "Vou conferir se a receita de sopa..."
        arq.write_text("".join(linhas[:corte - 1]) + linhas[corte - 1][:40])
        self.passada()
        self.assertEqual(self.tarefas(), [], "só uma etapa completa até aqui")
        with open(arq, "a") as f:
            f.write(linhas[corte - 1][40:] + "".join(linhas[corte:]))
        self.passada(agora=self.agora + 120)
        [t] = self.tarefas()
        self.assertEqual([i for i, _ in self.itens(t)], ETAPAS_1)

    def test_turno_interrompido_deixa_a_etapa_pela_metade(self):
        linhas = (FX / "1-antes-da-compactacao.jsonl").read_text().splitlines(True)
        arq = self.pasta(CHAT) / "s.jsonl"
        arq.write_text("".join(linhas[:53]))  # para no meio do segundo turno, antes do end_turn
        self.passada()
        [t] = self.tarefas()
        self.assertEqual(self.itens(t), [(ETAPAS_1[0], 1), (ETAPAS_1[1], 0)])

    def test_chat_renomeado_atualiza_o_titulo_mesmo_sem_mensagem_nova(self):
        self.copiar("1-antes-da-compactacao.jsonl")
        self.passada()
        self.chats[CHAT]["title"] = "Etapas dos chats no TickTick"
        self.gravar_bots()
        self.passada(agora=self.agora + 120)
        [t] = self.tarefas()
        self.assertEqual(t["title"], "💬 Maestro: Etapas dos chats no TickTick")


class TestDescricaoNoTimer(MausBase):
    def test_timer_preserva_a_descricao_ao_atualizar_renomear_e_fechar(self):
        self.copiar("1-antes-da-compactacao.jsonl")
        self.passada()
        [t] = self.tarefas()
        nota = t["content"] + "\nFalta você: testar o login"
        t["content"] = nota
        self.chats[CHAT]["title"] = "Outro nome"
        self.gravar_bots()
        self.passada(agora=self.agora + 120)
        self.assertEqual((t["title"], t["content"]), ("💬 Maestro: Outro nome", nota))
        self.chats[CHAT]["archivedAt"] = 1
        self.gravar_bots()
        self.passada(agora=self.agora + 180)
        self.assertEqual((t["status"], t["content"]), (2, nota))


class TestFechamento(MausBase):
    def setUp(self):
        super().setUp()
        self.copiar("1-antes-da-compactacao.jsonl")
        self.passada()
        [self.t] = self.tarefas()

    def test_arquivado_no_app_fecha_sem_marcar_o_que_ficou_pela_metade(self):
        self.chats[CHAT]["archivedAt"] = 1
        self.gravar_bots()
        r = self.passada(agora=self.agora + 120)
        self.assertEqual(r["fechados"], 1)
        self.assertEqual(self.t["status"], 2)
        self.assertEqual(self.estado()["task"], None, "o próximo pedido no chat abre outra tarefa")
        self.assertEqual(self.passada(agora=self.agora + 180)["fechados"], 0, "fecha uma vez só")

    def test_chat_que_some_do_app_fecha(self):
        del self.chats[CHAT]
        self.gravar_bots()
        self.passada(agora=self.agora + 120)
        self.assertEqual(self.t["status"], 2)

    def test_parado_por_dias_fecha_e_volta_com_tarefa_nova(self):
        self.passada(agora=self.agora + 2 * 86400)
        self.assertEqual(self.t["status"], 0, "2 dias ainda não fecha")
        self.passada(agora=self.agora + 4 * 86400)
        self.assertEqual(self.t["status"], 2)
        self.assertEqual(self.estado()["history"][-1]["id"], self.t["id"])
        # o dono volta ao chat: o resto da conversa (depois da compactação) abre outra tarefa
        self.copiar("2-depois-da-compactacao.jsonl", mtime=self.agora + 4 * 86400 + 10)
        lin = [json.dumps({"type": "user", "uuid": "u-novo", "timestamp": "2026-11-29T10:00:00Z",
                           "message": {"role": "user", "content": "Current time when this message was sent: x\n\n"
                                                                  "Agora organiza a lista de compras"}})]
        for n, txt in enumerate(["Vou abrir a lista de compras.", "Agora junto os itens repetidos."]):
            lin.append(json.dumps({"type": "assistant", "uuid": f"a{n}", "timestamp": f"2026-11-29T10:0{n + 1}:00Z",
                                   "message": {"id": f"m{n}", "stop_reason": "tool_use", "content": [
                                       {"type": "text", "text": txt},
                                       {"type": "tool_use", "id": f"t{n}", "name": "Bash", "input": {}}]}}))
        arq2 = self.pasta(CHAT) / "2-depois-da-compactacao.jsonl"
        with open(arq2, "a") as f:
            f.write("\n".join(lin) + "\n")
        mt = self.agora + 4 * 86400 + 10
        os.utime(arq2, (mt, mt))
        self.passada(agora=self.agora + 4 * 86400 + 60)
        novas = [t for t in self.tarefas() if t["id"] != self.t["id"]]
        self.assertEqual(len(novas), 1)
        self.assertEqual(novas[0]["status"], 0)
        self.assertEqual(self.itens(novas[0])[-2:], [("Vou abrir a lista de compras", 1),
                                                     ("Agora junto os itens repetidos", 0)])


class TestFaltaNaoFechaPorTempo(MausBase):
    """Chat parado esperando o dono (linha "Falta") não sai da lista sozinho."""
    DIA = 86400

    def setUp(self):
        super().setUp()
        self.copiar("1-antes-da-compactacao.jsonl")
        self.passada()
        [self.t] = self.tarefas()

    def leituras(self):
        return sum(1 for m, p, _ in self.fake.calls if m == "GET" and p.endswith("/task/" + self.t["id"]))

    def test_falta_no_desc_fica_aberta(self):
        self.t["desc"] = "anotação\nFalta você: aprovar o texto"
        r = self.passada(agora=self.agora + 4 * self.DIA)
        self.assertEqual((r["fechados"], self.t["status"]), (0, 0))
        self.assertIs(self.estado()["falta"], True)

    def test_falta_no_content_fica_aberta(self):
        self.t["content"] += "\nFalta: mandar o print"
        self.passada(agora=self.agora + 4 * self.DIA)
        self.assertEqual(self.t["status"], 0)

    def test_sem_falta_fecha_por_tempo(self):
        self.t["content"] += "\nNão falta nada"  # "falta" no meio da linha não conta
        self.passada(agora=self.agora + 4 * self.DIA)
        self.assertEqual(self.t["status"], 2)

    def test_arquivado_com_falta_fecha(self):
        self.t["desc"] = "Falta você: testar"
        self.chats[CHAT]["archivedAt"] = 1
        self.gravar_bots()
        self.passada(agora=self.agora + 4 * self.DIA)
        self.assertEqual(self.t["status"], 2)

    def test_rele_no_maximo_uma_vez_por_hora_e_fecha_quando_a_falta_sai(self):
        self.t["desc"] = "Falta você: testar"
        t0 = self.agora + 4 * self.DIA
        antes = self.leituras()
        for n in range(20):  # uma hora de passadas a cada 3 minutos
            self.passada(agora=t0 + n * 180)
        self.assertEqual(self.leituras() - antes, 1)
        self.t["desc"] = ""  # a Secretária tirou a linha: resolvido
        self.passada(agora=t0 + 30 * 60)
        self.assertEqual(self.t["status"], 0, "dentro da hora vale a última leitura")
        self.assertEqual(self.leituras() - antes, 1)
        self.passada(agora=t0 + 3600 + 1)
        self.assertEqual(self.t["status"], 2)
        self.assertEqual(self.leituras() - antes, 3, "uma releitura e a leitura do próprio fechamento")

    def test_erro_ao_ler_a_tarefa_deixa_aberta(self):
        fora = self.m.TickTick("x", base="http://127.0.0.1:9/open/v1", timeout=1)
        r = self.d.varrer_mausbot(api=fora, agora=self.agora + 4 * self.DIA)
        self.assertEqual((r["fechados"], self.t["status"]), (0, 0))
        self.assertIn("não li a tarefa", (self.d.base.STATE_DIR / "log").read_text())
        self.passada(agora=self.agora + 4 * self.DIA + 3601)  # na hora seguinte lê de novo e fecha
        self.assertEqual(self.t["status"], 2)


class TestNuncaDerruba(MausBase):
    def test_ticktick_fora_do_ar_tenta_de_novo_na_proxima(self):
        self.copiar("1-antes-da-compactacao.jsonl")
        fora = self.m.TickTick("x", base="http://127.0.0.1:9/open/v1", timeout=1)
        r = self.d.varrer_mausbot(api=fora, agora=self.agora + 60)
        self.assertEqual(r["sincronizados"], 1)
        self.assertEqual(self.tarefas(), [])
        self.passada(agora=self.agora + 120)  # nada mudou no arquivo, mas o estado ficou pendente
        self.assertEqual(len(self.tarefas()), 1)

    def test_bots_json_quebrado_nao_faz_nada(self):
        self.copiar("1-antes-da-compactacao.jsonl")
        (self.app / "bots.json").write_text("{quebrado")
        r = self.passada()
        self.assertEqual(r["erros"], 0)
        self.assertEqual(self.tarefas(), [])

    def test_arquivo_ilegivel_nao_atrapalha_os_outros(self):
        self.copiar("1-antes-da-compactacao.jsonl")
        ruim = self.pasta(CHAT) / "ruim.jsonl"
        ruim.write_text("x")
        ruim.chmod(0)
        try:
            r = self.passada()
        finally:
            ruim.chmod(0o600)
        if os.geteuid() != 0:
            self.assertEqual(r["erros"], 1)
        self.assertEqual(len(self.tarefas()), 1)

    def test_comando_sai_com_zero_e_rapido(self):
        self.copiar("1-antes-da-compactacao.jsonl")
        env = dict(os.environ, TICKTICK_ETAPAS_API_BASE=self.fake.url)
        t0 = time.monotonic()
        r = subprocess.run([sys.executable, str(ROOT / "ticktick_diario.py"), "mausbot"], env=env,
                           capture_output=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertLess(time.monotonic() - t0, 5)
        self.assertEqual(json.loads(r.stdout)["erros"], 0)
        self.assertEqual(len(self.tarefas()), 1)
        r = subprocess.run([sys.executable, str(ROOT / "ticktick_diario.py"), "mausbot", "-q"], env=dict(
            env, TICKTICK_ETAPAS_MAUSBOT_PROJETOS="/nao/existe"), capture_output=True, timeout=30)
        self.assertEqual((r.returncode, r.stdout), (0, b""))


if __name__ == "__main__":
    import unittest
    unittest.main()
