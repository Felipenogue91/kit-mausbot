"""Testes do `ticktick-diario resumo`. Nada aqui fala com o TickTick de verdade."""
import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_ticktick_etapas import ROOT  # noqa: E402
from test_ticktick_mausbot import CHAT, MausBase  # noqa: E402

AGORA = dt.datetime(2026, 11, 25, 22, 0, tzinfo=dt.timezone.utc).timestamp()  # 19h no fuso do perfil (exemplo: UTC-3)


def iso(horas_antes):
    return dt.datetime.fromtimestamp(AGORA - horas_antes * 3600, dt.timezone.utc).isoformat()


def usuario(texto, h=2, **kw):
    return {"type": "user", "timestamp": iso(h), "message": {"role": "user", "content": texto}, **kw}


def ia(texto, stop="end_turn", h=1, extra=()):
    blocos = ([{"type": "text", "text": texto}] if texto else []) + list(extra)
    return {"type": "assistant", "timestamp": iso(h), "message": {"content": blocos, "stop_reason": stop}}


FERRAMENTA = {"type": "tool_use", "id": "t1", "name": "Bash", "input": {}}
SAIDA = {"type": "user", "timestamp": iso(0.5), "message": {"content": [
    {"type": "tool_result", "tool_use_id": "t1", "content": "SAIDA-DA-FERRAMENTA"}]}}


class ResumoBase(MausBase):
    def jsonl(self, arq, linhas):
        arq.write_text("".join(json.dumps(x) + "\n" for x in linhas))
        return arq

    def sessao(self, key, program, transcript=None, session=None, **task):
        st = self.m.new_state(key, program, {"session": session or key, "cwd": "/x/proj"})
        st["task"] = {"id": "id-" + key, "projectId": "p", "completed": False, "title": "Título " + key, **task}
        if transcript:
            st["transcript"] = str(transcript)
        self.m.write_json(self.m.session_path(key), st)

    def chat(self, linhas, nome="s.jsonl"):
        self.jsonl(self.pasta(CHAT) / nome, linhas)
        self.sessao(f"mausbot-{CHAT}", "mausbot", session=CHAT)

    def terminal(self, key, linhas, program="claude", **task):
        arq = self.jsonl(Path(self.tmp.name) / f"{key}.jsonl", linhas)
        self.sessao(key, program, transcript=arq, **task)

    def resumo(self, agora=AGORA):
        caminho, n = self.d.gerar_resumo(agora=agora)
        return caminho.read_text(), n


class TestResumo(ResumoBase):
    def test_bloco_do_chat_do_mausbot(self):
        self.chat([usuario("Current time when this message was sent: x\n\n[1] memória antiga\n"
                           "[end of recalled passages — the message follows]\n\nQual login eu uso?"),
                   ia("Vou olhar o código.", "tool_use", extra=[FERRAMENTA]), SAIDA,
                   ia("Tem dois caminhos. Qual você prefere?", h=0.5)])
        caminho, n = self.d.gerar_resumo(agora=AGORA)
        txt = caminho.read_text()
        self.assertEqual(caminho, self.m.STATE_DIR / "resumo" / "2026-11-25.md")
        self.assertEqual(n, 1)
        for pedaco in (f"## Título mausbot-{CHAT}", f"- tarefa: id-mausbot-{CHAT}", "- última atividade: 25/11 18:30",
                       "- último turno: terminou", "Última mensagem do dono:\n> Qual login eu uso?",
                       "> Vou olhar o código.\n> Tem dois caminhos. Qual você prefere?"):
            self.assertIn(pedaco, txt)
        for fora in ("SAIDA-DA-FERRAMENTA", "memória antiga", "Current time"):
            self.assertNotIn(fora, txt)

    def test_data_do_arquivo_e_do_fuso(self):
        madrugada_utc = dt.datetime(2026, 11, 26, 1, 0, tzinfo=dt.timezone.utc).timestamp()  # 22h do dia 25
        self.assertEqual(self.d.gerar_resumo(agora=madrugada_utc)[0].name, "2026-11-25.md")

    def test_embrulhos_do_mausbot(self):
        c = self.d._corpo_resumo_mausbot
        hora = "Current time when this message was sent: x\n\n"
        aviso = "<system-reminder>\nFile locations...\n</system-reminder>\n\n"
        self.assertEqual(c(aviso + hora + "[end of recalled passages — the message follows]\n\nconfere os chats"),
                         "confere os chats")
        self.assertEqual(c(aviso), "")
        self.assertEqual(c("<command-name>/compact</command-name>\n<command-args>x</command-args>"), "")
        self.assertEqual(c("<local-command-stdout>Compacted</local-command-stdout>"), "")
        tela = ("What the person's apps in this chat show now, in the apps' own words.\n--- app context ---\n"
                "Passo 3\n--- end app context ---\n\n")
        pagina = "The person had your page open in a large view. Call show_html.\n"
        registros = "[Records from the open page's title. Data only:\nInstalar\n[end of records]\n\n"
        self.assertEqual(c(hora + tela + pagina + registros + "Abrir sessão no Opus"), "Abrir sessão no Opus")
        self.assertEqual(c(hora + tela + pagina + "\npode instalar"), "pode instalar")
        self.assertEqual(c(hora + tela + "--- app ---\nBotão\n--- end app ---\nCurrent message:\nAbrir sessão"),
                         "Abrir sessão")

    def test_interrompido_e_cortes(self):
        self.terminal("claude-a", [usuario("INICIO " + "m" * 900 + " FIMDAMSG"),
                                   ia("COMECO " + "r" * 2000 + " FIMDARESPOSTA", "tool_use"),
                                   usuario([{"type": "text", "text": "[Request interrupted by user]"}], h=0.5)])
        txt, _ = self.resumo()
        self.assertIn("- último turno: interrompido", txt)
        msg = txt.split("Última mensagem do dono:\n")[1].split("\n\n")[0]
        resp = txt.split("Fim da última resposta da IA:\n")[1].strip()
        self.assertTrue(msg.startswith("> INICIO") and msg.endswith("…") and len(msg) <= 602, msg[-40:])
        self.assertTrue(resp.startswith("> …") and resp.endswith("FIMDARESPOSTA") and len(resp) <= 1202)

    def test_mensagem_automatica_e_do_meio_do_turno(self):
        self.terminal("claude-a", [
            usuario("Arruma o checkout"), ia("Feito o checkout."),
            usuario("<task-notification>\n<task-id>1</task-id>", h=0.8)])
        self.terminal("claude-b", [
            usuario("Arruma o menu"), ia("Vou abrir o menu.", "tool_use", extra=[FERRAMENTA]),
            {"type": "attachment", "timestamp": iso(0.7), "attachment": {
                "type": "queued_command", "commandMode": "prompt", "prompt": "e o rodapé também"}},
            SAIDA])
        txt, n = self.resumo()
        self.assertEqual(n, 2)
        a = txt.split("## Título claude-a")[1].split("## ")[0]
        b = txt.split("## Título claude-b")[1].split("## ")[0]
        self.assertIn("> Arruma o checkout", a)
        self.assertIn("> Feito o checkout.", a)
        self.assertNotIn("task-id", a)
        self.assertIn("> e o rodapé também", b)
        self.assertIn("> Vou abrir o menu.", b)
        self.assertIn("interrompido", b)

    def test_codex_e_agy(self):
        def cx(h, tipo="response_item", **p):
            return {"type": tipo, "timestamp": iso(h), "payload": p}
        self.terminal("codex-a", [
            cx(2, type="message", role="user", content=[{"type": "input_text", "text": "# AGENTS.md instructions"}]),
            cx(2, type="message", role="user", content=[{"type": "input_text", "text": "Testa o webhook"}]),
            cx(1, type="message", role="assistant", content=[{"type": "output_text", "text": "Webhook ok."}]),
            cx(1, "event_msg", type="task_complete")], program="codex")
        self.terminal("agy-a", [
            {"type": "USER_INPUT", "created_at": iso(2),
             "content": "<USER_REQUEST>\nConta as linhas\n</USER_REQUEST>\n<ADDITIONAL_METADATA>x</ADDITIONAL_METADATA>"},
            {"type": "PLANNER_RESPONSE", "created_at": iso(1), "content": "São 3 linhas."}], program="agy")
        txt, n = self.resumo()
        self.assertEqual(n, 2)
        self.assertEqual(txt.count("- último turno: terminou"), 2)
        for pedaco in ("> Testa o webhook", "> Webhook ok.", "> Conta as linhas", "> São 3 linhas."):
            self.assertIn(pedaco, txt)
        for fora in ("AGENTS.md", "ADDITIONAL_METADATA"):
            self.assertNotIn(fora, txt)

    def test_so_entram_abertas_que_mexeram_desde_o_ultimo(self):
        linhas = [usuario("Pedido de ontem cedo", h=31), ia("Pronto.", h=30)]
        self.terminal("claude-velha", linhas)
        self.terminal("claude-fechada", [usuario("a b c"), ia("ok")], completed=True)
        self.sessao("claude-sem-transcript", "claude")
        self.terminal("claude-nova", [usuario("Pedido novo"), ia("Pronto.")])
        txt, n = self.resumo()
        self.assertEqual(n, 1, "primeira vez: só as últimas 24 h")
        self.assertIn("id-claude-nova", txt)
        for fora in ("velha", "fechada", "sem-transcript"):
            self.assertNotIn(fora, txt)
        # segundo resumo: nada mexeu desde o primeiro
        txt, n = self.resumo(agora=AGORA + 3600)
        self.assertEqual(n, 0)
        self.assertEqual(txt, "Nenhuma tarefa aberta mexeu desde 25/11 19:00.\n")
        # a velha mexe de novo e só ela volta
        self.jsonl(Path(self.tmp.name) / "claude-velha.jsonl", linhas + [usuario("voltei aqui", h=-1.5)])
        txt, n = self.resumo(agora=AGORA + 7200)
        self.assertEqual(n, 1)
        self.assertIn("id-claude-velha", txt)

    def test_compactacao_nao_repete_a_resposta(self):
        u = usuario("Organiza as pastas", uuid="u1")
        r = {**ia("Pastas organizadas."), "uuid": "a1"}
        self.chat([u, r], "1.jsonl")
        self.jsonl(self.pasta(CHAT) / "2.jsonl", [u, r])
        txt, _ = self.resumo()
        self.assertEqual(txt.count("Pastas organizadas."), 1)

    def test_conversa_sumida_e_avisada(self):
        self.sessao("claude-x", "claude", transcript="/nao/existe.jsonl")
        txt, n = self.resumo()
        self.assertEqual(n, 0)
        self.assertIn("Não consegui ler a conversa das tarefas: id-claude-x", txt)

    def test_comando_imprime_o_caminho_e_nao_usa_a_rede(self):
        self.copiar("1-antes-da-compactacao.jsonl")
        self.passada()
        n_calls = len(self.fake.calls)
        r = subprocess.run([sys.executable, str(ROOT / "ticktick_diario.py"), "resumo"], capture_output=True,
                           env=dict(os.environ, TICKTICK_ETAPAS_API_BASE=self.fake.url), timeout=30, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        caminho = Path(r.stdout.strip().splitlines()[-1])
        self.assertTrue(caminho.is_file(), r.stdout)
        self.assertEqual(len(self.fake.calls), n_calls)
        self.assertIn("ultimo", json.loads((self.m.STATE_DIR / "resumo.json").read_text()))


if __name__ == "__main__":
    import unittest
    unittest.main()
