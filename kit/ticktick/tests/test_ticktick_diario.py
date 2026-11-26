"""Testes do protótipo ticktick_diario (etapas sem a IA principal gastar token).

Rodar: python3 -m unittest discover -s tests -v
Usam o mesmo servidor falso do TickTick. Nada aqui fala com a API de verdade nem chama modelo.
"""
import importlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_ticktick_etapas import ROOT, Base, fixtures  # noqa: E402


class DiarioBase(Base):
    def setUp(self):
        super().setUp()
        import ticktick_diario
        self.d = importlib.reload(ticktick_diario)
        self.tr = Path(self.tmp.name) / "sessao.jsonl"
        self.tr.write_text("")
        self.n = 0

    # --- monta payloads no formato real do Claude Code 2.1.331 (capturado em 24/11)
    def comum(self):
        return {"session_id": "s1", "transcript_path": str(self.tr), "cwd": "/srv/x/meu-site"}

    def pedido(self, texto):
        return self.d.handle_diario("claude", json.dumps(
            dict(self.comum(), hook_event_name="UserPromptSubmit", prompt=texto)).encode())[0]

    def acao(self, narracao=None, tool="Bash", inp=None):
        """Grava no transcript a resposta do Claude (texto + tool_use) e manda o PostToolUse."""
        self.n += 1
        tid, mid = f"toolu_{self.n}", f"msg_{self.n}"
        linhas = []
        if narracao:
            linhas.append({"type": "assistant", "message": {"id": mid, "content": [{"type": "text", "text": narracao}]}})
        linhas.append({"type": "assistant", "message": {"id": mid, "content": [
            {"type": "tool_use", "id": tid, "name": tool, "input": inp or {"command": "ls"}}]}})
        with open(self.tr, "a") as f:
            for ln in linhas:
                f.write(json.dumps(ln) + "\n")
        return self.d.handle_diario("claude", json.dumps(dict(
            self.comum(), hook_event_name="PostToolUse", tool_name=tool, tool_input=inp or {"command": "ls"},
            tool_response={}, tool_use_id=tid)).encode())[0]

    def fim(self, **extra):
        p = dict(self.comum(), hook_event_name="Stop", stop_hook_active=False, last_assistant_message="Pronto.",
                 background_tasks=[])
        return self.d.handle_diario("claude", json.dumps(dict(p, **extra)).encode())[0]

    def estado(self, key="claude-s1"):
        return json.loads(self.m.session_path(key).read_text())

    def itens(self, key="claude-s1"):
        t = self.fake.tasks[self.estado(key)["task"]["id"]]
        return [(i["title"], i["status"]) for i in t["items"]], t


class TestTexto(DiarioBase):
    def test_prefere_a_frase_que_diz_o_que_vem(self):
        e = self.d.etapa_de
        self.assertEqual(e("Reproduzi: o erro vem de expiresAt nulo. Vou corrigir a validação."), "Vou corrigir a validação")
        self.assertEqual(e("Testes do trial passando (17). Rodando a checagem completa:"), "Rodando a checagem completa")
        self.assertEqual(e("**Agora** o teste do `item 4` na tela:"), "Agora o teste do item 4 na tela")

    def test_constatacao_nao_vira_etapa(self):
        e = self.d.etapa_de
        self.assertEqual(e("26 falhas no e2e."), "")
        self.assertEqual(e("dormindo, ele ignora tudo menos o acorda."), "")
        self.assertEqual(e("O pkill -f casou com a própria linha de comando do shell e matou ele mesmo."), "")
        self.assertEqual(e("Todas as 26 são dos specs antigos. Corrijo os specs agora."), "Corrijo os specs agora")
        self.assertEqual(e("A pasta não é um repositório Git, então vou verificar os arquivos antes de escrever."),
                         "Vou verificar os arquivos antes de escrever")

    def test_titulo_herda_quando_o_pedido_so_continua(self):
        t = self.d.titulo_de
        base = "Implementa o plano em docs/plano-sync-multi-cli.md, uma fase por vez."
        self.assertEqual(t(base), base)
        self.assertEqual(t("pera, algumas alterações, não precisa me perguntar não", base), base)
        self.assertEqual(t("sim", base), base)
        self.assertEqual(t("corrige o checkout", base), "corrige o checkout")
        self.assertEqual(t("sim"), "sim")  # sem pedido anterior, fica o que veio

    def test_descarta_o_que_nao_e_etapa(self):
        e = self.d.etapa_de
        self.assertEqual(e("Confirmado."), "")
        self.assertEqual(e("```\ncodigo\n```"), "")
        self.assertLessEqual(len(e("Vou " + "palavra " * 60)), self.d.MAX_TEXTO)

    def test_rotulo_de_reserva(self):
        r = self.d.rotulo_acao
        self.assertEqual(r("Bash", {"command": "pytest", "description": "Run checkout tests"}), "Run checkout tests")
        self.assertEqual(r("run_command", {"CommandLine": "ls", "toolSummary": "List files"}), "List files")
        self.assertEqual(r("Edit", {"file_path": "/a/b/coupon.ts"}), "Editar coupon.ts")
        self.assertEqual(r("Read", {"file_path": "/a/b/coupon.ts"}), "")

    def test_pedido_sem_marcador(self):
        self.assertEqual(self.d.limpar_pedido("[Image #1] corrige o topo"), "corrige o topo")
        self.assertEqual(self.d.limpar_pedido("[Request interrupted by user]"), "")


class TestFluxoClaude(DiarioBase):
    def test_sessao_inteira_sem_ferramenta_de_etapas(self):
        self.assertIsNone(self.pedido("corrigir o checkout que dá erro 500"))
        self.assertIsNone(self.acao("Vou reproduzir o erro primeiro."), "uma etapa só não cria tarefa")
        key = self.acao("Reproduzi. Vou corrigir a validação do cupom.", tool="Edit", inp={"file_path": "/x/coupon.ts"})
        self.assertEqual(key, "claude-s1")
        self.sync(key)
        itens, t = self.itens()
        self.assertEqual(t["title"], "🟠 meu-site: corrigir o checkout que dá erro 500")
        self.assertEqual(itens, [("Vou reproduzir o erro primeiro", 1), ("Vou corrigir a validação do cupom", 0)])
        self.assertIsNone(self.acao(), "ação sem texto novo não muda nada")
        self.sync(self.acao("Agora rodo os testes do checkout."))
        self.assertEqual(self.itens()[0][-1], ("Agora rodo os testes do checkout", 0))
        self.sync(self.fim())
        self.assertEqual(self.fake.tasks, {}, "o Stop com tudo feito tira a tarefa do TickTick")
        self.assertIsNone(self.estado()["task"])

    def test_chamadas_em_paralelo_nao_repetem_etapa(self):
        self.pedido("x y z")
        self.acao("Vou ler os dois arquivos do projeto.")
        st = self.estado()
        # segunda ferramenta da mesma resposta: mesmo id de mensagem
        self.d.handle_diario("claude", json.dumps(dict(
            self.comum(), hook_event_name="PostToolUse", tool_name="Read", tool_input={}, tool_response={},
            tool_use_id="toolu_1")).encode())
        self.assertEqual(len(self.estado()["steps"]), len(st["steps"]))

    def test_narracao_gravada_atrasada_entra_na_acao_seguinte(self):
        """Visto ao vivo: o Claude Code pode gravar a linha no transcript depois de rodar o gancho."""
        self.pedido("x y z")
        self.acao("Vou listar os arquivos do projeto.")
        # o gancho roda ANTES de o texto e a ferramenta chegarem ao transcript
        atrasadas = [{"type": "assistant", "message": {"id": "msg_late", "content": [
            {"type": "text", "text": "O teste falha por causa da subtração. Vou ler o calc.py."}]}},
            {"type": "assistant", "message": {"id": "msg_late", "content": [
                {"type": "tool_use", "id": "toolu_late", "name": "Read", "input": {}}]}}]
        p = dict(self.comum(), hook_event_name="PostToolUse", tool_name="Read", tool_input={}, tool_response={},
                 tool_use_id="toolu_late")
        self.d.handle_diario("claude", json.dumps(p).encode())
        self.assertEqual(len(self.estado()["steps"]), 1)
        with open(self.tr, "a") as f:
            for ln in atrasadas:
                f.write(json.dumps(ln) + "\n")
        self.acao()  # próxima ação, sem texto próprio
        self.assertEqual([s["text"] for s in self.estado()["steps"]],
                         ["Vou listar os arquivos do projeto", "Vou ler o calc.py"])

    def test_comando_que_falha_tambem_traz_a_narracao(self):
        self.pedido("x y z")
        self.acao("Vou listar os arquivos do projeto.")
        with open(self.tr, "a") as f:
            f.write(json.dumps({"type": "assistant", "message": {"id": "msg_f", "content": [
                {"type": "text", "text": "Vou rodar o teste para confirmar a falha."},
                {"type": "tool_use", "id": "toolu_f", "name": "Bash", "input": {"command": "false"}}]}}) + "\n")
        p = dict(self.comum(), hook_event_name="PostToolUseFailure", tool_name="Bash", tool_input={"command": "false"},
                 tool_use_id="toolu_f", error="exit 1")
        self.d.handle_diario("claude", json.dumps(p).encode())
        self.assertEqual(self.estado()["steps"][-1]["text"], "Vou rodar o teste para confirmar a falha")

    def test_resposta_final_nao_vira_etapa(self):
        self.pedido("x y z")
        self.acao("Vou listar os arquivos do projeto.")
        with open(self.tr, "a") as f:  # resposta final do turno: texto sem ferramenta
            f.write(json.dumps({"type": "assistant", "message": {"id": "msg_fim", "content": [
                {"type": "text", "text": "Pronto, terminei tudo e os testes passaram."}]}}) + "\n")
        self.fim()
        self.pedido("outro pedido aqui")
        self.acao()  # primeira ação do turno novo, sem texto
        self.assertNotIn("Pronto, terminei tudo e os testes passaram", [s["text"] for s in self.estado()["steps"]])

    def test_pedido_novo_depois_do_fim_abre_outra_tarefa(self):
        self.pedido("primeiro pedido aqui")
        self.acao("Vou fazer a parte um.")
        self.sync(self.acao("Agora a parte dois."))
        self.sync(self.fim())
        self.pedido("segundo pedido aqui")
        self.acao("Vou começar pelo banco.")
        self.sync(self.acao("Agora o site, depois o deploy."))
        titulos = [t["title"] for t in self.fake.tasks.values()]
        self.assertEqual(titulos, ["🟠 meu-site: segundo pedido aqui"], "a primeira saiu")
        self.assertEqual([s["text"] for s in self.estado()["steps"]], ["Vou começar pelo banco", "Agora o site, depois o deploy"])

    def test_stop_com_trabalho_em_segundo_plano_nao_conclui(self):
        self.pedido("x y z")
        self.acao("Vou subir o servidor em segundo plano.")
        self.sync(self.acao("Agora espero o build terminar."))
        self.assertIsNone(self.fim(background_tasks=[{"id": "b1"}]))
        self.assertEqual(self.itens()[1]["status"], 0)

    def test_subagente_fica_fora(self):
        p = dict(self.comum(), hook_event_name="PostToolUse", tool_name="Bash", tool_input={}, tool_use_id="t",
                 agent_id="sub-1")
        self.assertEqual(self.d.handle_diario("claude", json.dumps(p).encode()), (None, False))

    def test_junta_as_etapas_antigas(self):
        self.pedido("x y z")
        for i in range(self.d.MAX_ETAPAS + 5):
            self.acao(f"Vou fazer a etapa número {i}.")
        steps = self.estado()["steps"]
        self.assertEqual(len(steps), self.d.MAX_ETAPAS)
        self.assertEqual(steps[0]["text"], "… 6 etapas anteriores")
        self.assertEqual(steps[-1]["text"], f"Vou fazer a etapa número {self.d.MAX_ETAPAS + 4}")

    def test_lista_propria_da_ia_assume(self):
        """Se a IA montar a lista por conta própria, o diário sai da frente."""
        f = [dict(p, session_id="s1") for p in fixtures("claude")]
        self.pedido("x y z")
        self.acao("Vou fazer a parte um.")
        self.sync(self.acao("Agora a parte dois."))
        for p in f[:3]:  # três TaskCreate reais
            key = self.d.handle_diario("claude", json.dumps(p).encode())[0]
        self.sync(key)
        self.assertEqual([i for i, _ in self.itens()[0]], ["passo um", "passo dois", "passo tres"])
        self.acao("Vou seguir com outra coisa.")
        self.assertEqual(len(self.estado()["steps"]), 3, "texto da IA não entra quando há lista própria")
        self.assertEqual(len(self.fake.tasks), 1)


class TestAgyECodex(DiarioBase):
    def agy(self, resumo, ts, nome="run_command", evento="PostToolUse", **extra):
        p = {"conversationId": "c1", "cwd": "/srv/x/loja", "hookEventName": evento,
             "lastUserInput": "arruma o feed de ofertas", "transcriptPath": "/nao/existe", **extra}
        if evento == "PostToolUse":
            p["toolCall"] = {"name": nome, "args": {"CommandLine": "x", "toolSummary": resumo}}
        ev = self.d.parse_diario("agy", p)
        path = self.m.session_path("agy-c1")
        st = self.m.read_json(path, None) or self.m.new_state("agy-c1", "agy", ev)
        self.d.apply_diario(st, ev, ts)
        self.m.write_json(path, st)
        return st

    def test_agy_usa_o_resumo_do_comando_no_maximo_um_por_minuto(self):
        self.agy("Git status and log", 1000)
        self.agy("Tail codex history", 1010)       # menos de 60 s: não vira etapa
        st = self.agy("Run pnpm test", 1070)
        self.assertEqual([s["text"] for s in st["steps"]], ["Git status and log", "Run pnpm test"])
        self.assertEqual(st["prompt"], "arruma o feed de ofertas")
        self.sync("agy-c1")
        t = self.fake.tasks[self.estado("agy-c1")["task"]["id"]]
        self.assertEqual(t["title"], "🔵 loja: arruma o feed de ofertas")
        st = self.agy("", 1100, evento="Stop", terminationReason="NO_TOOL_CALL", fullyIdle=True)
        self.assertTrue(all(s["done"] for s in st["steps"]))

    def test_agy_stop_por_erro_nao_conclui(self):
        self.agy("Git status and log", 1000)
        self.agy("Run pnpm test", 1070)
        st = self.agy("", 1100, evento="Stop", terminationReason="ERROR")
        self.assertFalse(st["steps"][-1]["done"])

    def test_codex_le_o_comentario_do_arquivo_de_sessao(self):
        self.tr.write_text("\n".join(json.dumps(x) for x in [
            {"type": "response_item", "payload": {"type": "message", "role": "assistant", "phase": "commentary",
             "id": "msg_a", "content": [{"type": "output_text", "text": "Vou conferir o estado da branch e o Git."}]}},
            {"type": "response_item", "payload": {"type": "custom_tool_call", "name": "exec", "input": "..."}},
        ]) + "\n")
        p = {"session_id": "cx", "turn_id": "t", "transcript_path": str(self.tr), "cwd": "/srv/x/lab",
             "hook_event_name": "PostToolUse", "tool_name": "exec_command", "tool_input": {"cmd": "git status"},
             "tool_response": "", "tool_use_id": "exec-1"}
        self.d.handle_diario("codex", json.dumps(p).encode())
        self.assertEqual([s["text"] for s in self.estado("codex-cx")["steps"]], ["Vou conferir o estado da branch e o Git"])
        self.d.handle_diario("codex", json.dumps(dict(p, tool_use_id="exec-2")).encode())
        self.assertEqual(len(self.estado("codex-cx")["steps"]), 1, "mesmo comentário não repete")


class TestIaBarata(DiarioBase):
    def test_ia_troca_o_diario_por_uma_lista_limpa(self):
        self.pedido("corrigir o checkout")
        self.acao("Vou reproduzir o erro primeiro.")
        self.acao("Agora corrijo a validação.")
        falso = Path(self.tmp.name) / "ia_falsa.py"
        falso.write_text(
            "import sys, json\n"
            "assert 'Registro das ações' in sys.stdin.read()\n"
            "print(json.dumps({'result': json.dumps({'etapas': [{'texto': 'Reproduzir o erro', 'feita': True},"
            " {'texto': 'Corrigir a validação', 'feita': False}, {'texto': 'Rodar os testes', 'feita': False}],"
            " 'agora': 'corrigindo'}), 'usage': {'input_tokens': 900, 'output_tokens': 200}, 'total_cost_usd': 0.0003}))\n")
        etapas, uso = self.d.chamar_ia(self.d.prompt_ia(self.estado()), cmd=f"{sys.executable} {falso}")
        self.assertEqual([e["text"] for e in etapas], ["Reproduzir o erro", "Corrigir a validação", "Rodar os testes"])
        self.assertEqual(uso["entrada"], 900)

    def test_passada_da_ia_grava_no_estado_e_o_stop_conclui(self):
        falso = Path(self.tmp.name) / "ia_falsa.py"
        falso.write_text(
            "import json\n"
            "print(json.dumps({'etapas': [{'texto': 'Reproduzir o erro', 'feita': True},"
            " {'texto': 'Corrigir a validação', 'feita': False}, {'texto': 'Rodar os testes', 'feita': False}]}))\n")
        os.environ["TICKTICK_ETAPAS_IA_CMD"] = f"{sys.executable} {falso}"
        try:
            self.d = importlib.reload(self.d)
            self.pedido("corrigir o checkout")
            self.acao("Vou reproduzir o erro primeiro.")
            self.acao("Agora corrijo a validação.")
            self.assertEqual(self.d.cmd_ia("claude-s1"), 0)
            st = self.estado()
            self.assertEqual(st["fonte"], "ia")
            self.assertEqual([(s["text"], s["done"]) for s in st["steps"]],
                             [("Reproduzir o erro", True), ("Corrigir a validação", False), ("Rodar os testes", False)])
            self.acao("Agora rodo os testes.")
            self.assertEqual(len(self.estado()["steps"]), 3, "com a IA barata ligada, o texto vai só para o registro")
            self.assertIn("texto da IA: Agora rodo os testes.", self.estado()["log"])
            self.sync(self.fim())
            self.assertEqual(self.fake.tasks, {})
        finally:
            os.environ.pop("TICKTICK_ETAPAS_IA_CMD", None)

    def test_ia_com_defeito_nao_derruba(self):
        self.assertEqual(self.d.chamar_ia("x", cmd="exit 3"), ([], {}))
        self.assertEqual(self.d.chamar_ia("x", cmd="echo isto-nao-e-json"), ([], {}))


class TestProcessoDoGancho(DiarioBase):
    def roda(self, programa, payload):
        env = dict(os.environ)
        t0 = time.monotonic()
        r = subprocess.run([sys.executable, str(ROOT / "ticktick_diario.py"), "hook", programa],
                           input=payload, capture_output=True, env=env, timeout=10)
        return r, time.monotonic() - t0

    def test_nao_imprime_nada_e_sai_com_zero(self):
        """O que o gancho imprime pode entrar no contexto do modelo (UserPromptSubmit). Tem que ser vazio."""
        for ev in ("UserPromptSubmit", "PostToolUse", "Stop"):
            p = dict(self.comum(), hook_event_name=ev, prompt="um pedido qualquer", tool_name="Bash",
                     tool_input={"command": "ls"}, tool_use_id="t1")
            r, dt = self.roda("claude", json.dumps(p).encode())
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, b"", b""), ev)
            self.assertLess(dt, 2)

    def test_agy_recebe_objeto_vazio(self):
        r, _ = self.roda("agy", b'{"conversationId":"c","hookEventName":"PostToolUse","toolCall":{"name":"x","args":{}}}')
        self.assertEqual((r.returncode, r.stdout.strip()), (0, b"{}"))

    def test_lixo_na_entrada(self):
        r, _ = self.roda("codex", b"\x00\xff nao e json")
        self.assertEqual((r.returncode, r.stdout), (0, b""))


def test_narracao_agy_le_texto_com_ferramenta(tmp_path):
    import json as _json
    import ticktick_diario as d
    f = tmp_path / "transcript_full.jsonl"
    linhas = [
        {"step_index": "0", "type": "USER_INPUT", "content": "<USER_REQUEST>faz</USER_REQUEST>"},
        {"step_index": "2", "type": "PLANNER_RESPONSE", "content": "Vou começar pela **etapa 1**: criar o [notas.txt](file:///tmp/x/notas.txt).",
         "tool_calls": [{"name": "write_file", "args": {}}]},
        {"step_index": "4", "type": "PLANNER_RESPONSE", "content": "Pronto, terminei.", "tool_calls": []},
    ]
    f.write_text("\n".join(_json.dumps(x) for x in linhas))
    narrs = d.narracao_agy(str(f))
    assert narrs == [("2", linhas[1]["content"])]
    assert d.etapa_de(narrs[0][1]) == "Vou começar pela etapa 1: criar o notas.txt"
    assert d.narracao_agy(str(f), "2") == []
