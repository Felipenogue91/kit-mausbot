"""Testes do ciclo diário do kit (medição e trava da Secretária).

Rodar: python3 -m unittest discover -s tests -v   (dentro de kit/ciclo)
Usa repositórios git temporários e um perfil de teste; nada fala com o TickTick.
"""
import datetime as dt
import importlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from zoneinfo import ZoneInfo

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

TZ = ZoneInfo("America/Sao_Paulo")  # UTC-3, sem horário de verão desde 2019


def sh(cwd, *args):
    r = subprocess.run(list(args), cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{args}: {r.stderr}")
    return r.stdout.strip()


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.t = Path(self.tmp.name)
        self.env_antes = dict(os.environ)
        os.environ.update({
            "KIT_MAUSBOT_PERFIL": str(self.t / "perfil.toml"),
            "KIT_MAUSBOT_LISTAS": str(self.t / "listas.json"),
            "CICLO_SAIDA": str(self.t / "saida"),
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "teste", "GIT_AUTHOR_EMAIL": "teste@example.invalid",
            "GIT_COMMITTER_NAME": "teste", "GIT_COMMITTER_EMAIL": "teste@example.invalid",
        })
        self.perfil(projetos=[])
        import comum
        import ciclo_diario
        import ciclo_secretaria
        self.comum = importlib.reload(comum)
        self.c = importlib.reload(ciclo_diario)
        self.s = importlib.reload(ciclo_secretaria)
        self.agora = dt.datetime(2026, 11, 25, 6, 15, tzinfo=TZ)  # quarta-feira

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.env_antes)
        self.tmp.cleanup()

    def perfil(self, projetos, metas=""):
        linhas = ['[dono]', 'nome = "Ana"', 'fuso = "America/Sao_Paulo"', '[ciclo]',
                  "projetos = [" + ", ".join(json.dumps(str(p)) for p in projetos) + "]",
                  f"metas = {json.dumps(str(metas))}"]
        (self.t / "perfil.toml").write_text("\n".join(linhas) + "\n", encoding="utf-8")

    def repo(self, nome):
        r = self.t / nome
        r.mkdir()
        sh(r, "git", "init", "-q", "-b", "main")
        (r / "LEIA.md").write_text("oi\n")
        sh(r, "git", "add", ".")
        sh(r, "git", "commit", "-q", "-m", "início")
        return r


class TestMedicao(Base):
    def test_repo_limpo_nao_tem_pendencia(self):
        r = self.repo("limpo")
        m = self.c.medir([str(r)], self.agora)
        self.assertEqual(m["pendencias"], [])
        self.assertEqual(m["projetos"][0]["nome"], "limpo")

    def test_sujo_push_worktree_e_faltando(self):
        r = self.repo("site")
        (r / "novo.txt").write_text("x")
        # remoto local: um commit sem push
        remoto = self.t / "remoto.git"
        sh(self.t, "git", "init", "-q", "--bare", str(remoto))
        sh(r, "git", "remote", "add", "origin", str(remoto))
        sh(r, "git", "push", "-q", "-u", "origin", "main")
        (r / "LEIA.md").write_text("mudou\n")
        sh(r, "git", "commit", "-q", "-am", "local")
        # worktree com um commit fora da main
        wt = self.t / "site-feat"
        sh(r, "git", "worktree", "add", "-q", "-b", "feat/x", str(wt))
        (wt / "f.txt").write_text("f")
        sh(wt, "git", "add", ".")
        sh(wt, "git", "commit", "-q", "-m", "feat")
        (wt / "docs" / "estado").mkdir(parents=True)
        (wt / "docs" / "estado" / "feat-x.md").write_text("# Estado\n\n## Próximo passo exato\n- rodar os testes\n")
        m = self.c.medir([str(r), str(self.t / "nao-existe")], self.agora)
        ids = {p["id"]: p for p in m["pendencias"]}
        self.assertIn("git:site:sujo", ids)
        self.assertEqual(ids["git:site:sujo"]["estado"], "incompleto")
        self.assertIn("git:site:push:main", ids)
        self.assertIn("1 commit(s) sem push em main", ids["git:site:push:main"]["titulo"])
        w = ids["git:site:worktree:site-feat"]
        self.assertIn("1 commit(s) fora da main", w["titulo"])
        self.assertIn("mudanças sem commit", w["titulo"])  # a pasta docs/ ainda não tem commit
        self.assertEqual(w["primeiro_passo"], "rodar os testes")
        self.assertEqual(ids["repo:nao-existe:faltando"]["estado"], "quebrado")

    def test_worktree_que_sumiu(self):
        r = self.repo("app")
        wt = self.t / "app-velho"
        sh(r, "git", "worktree", "add", "-q", "-b", "velho", str(wt))
        import shutil
        shutil.rmtree(wt)
        m = self.c.medir([str(r)], self.agora)
        self.assertIn("git:app:worktree-sumiu:app-velho", {p["id"] for p in m["pendencias"]})

    def projeto(self, r, texto):
        d = r / "docs" / "estado"
        d.mkdir(parents=True, exist_ok=True)
        (d / "projeto.toml").write_text(texto, encoding="utf-8")
        sh(r, "git", "add", ".")
        sh(r, "git", "commit", "-q", "-m", "projeto")

    def test_itens_do_projeto_e_grafo(self):
        r = self.repo("loja")
        self.projeto(r, '''nome = "Loja"
gera_receita_hoje = true

[[precisa_para_avancar]]
item = "Checkout testado"
prova = {tipo = "arquivo", caminho = "docs/checkout-ok.md"}

[[precisa_para_avancar]]
item = "Página de vendas"
prova = {tipo = "manual"}
depois_de = ["Checkout testado"]

[[precisa_para_avancar]]
item = "Anúncio"
prova = {tipo = "manual"}
depois_de = ["Página de vendas"]

[[precisa_para_avancar]]
item = "Logo"
prova = {tipo = "manual", feito_em = "2026-11-01"}

[[precisa_para_avancar]]
item = "Preço conferido"
prova = {tipo = "canon"}
''')
        m = self.c.medir([str(r)], self.agora)
        ids = {p["id"]: p for p in m["pendencias"]}
        check = ids["item:Loja:Checkout testado"]
        self.assertEqual(check["estado"], "do_zero")
        self.assertEqual(sorted(check["destrava"]), ["item:Loja:Anúncio", "item:Loja:Página de vendas"])
        self.assertEqual(ids["item:Loja:Página de vendas"]["bloqueada_por"], ["item:Loja:Checkout testado"])
        self.assertEqual([x["titulo"] for x in m["resolvidos"]], ["Logo"])
        self.assertTrue(any("canon" in a for a in m["avisos"]), m["avisos"])
        l = self.c.ordenar(m, self.agora)
        self.assertEqual(l["tarefas"][0]["pendencia_id"], "item:Loja:Checkout testado")
        self.assertTrue(l["tarefas"][0]["titulo"].startswith("1ª · Loja · do zero · Checkout"))
        self.assertIn("destrava 2", l["tarefas"][0]["motivo"])
        self.assertEqual(l["tarefas"][0]["prioridade"], 5)
        bloq = [f for f in l["fora"] if f["motivo"].startswith("bloqueada por")]
        self.assertEqual(len(bloq), 2)
        self.assertEqual(l["status"], "curta")
        # prova passa: o item sai e os outros destravam
        (r / "docs" / "checkout-ok.md").write_text("ok")
        m2 = self.c.medir([str(r)], self.agora)
        self.assertNotIn("item:Loja:Checkout testado", {p["id"] for p in m2["pendencias"]})

    def test_estacionado_nao_entra(self):
        r = self.repo("parado")
        self.projeto(r, 'nome = "Parado"\nestacionado = true\n')
        (r / "sujo.txt").write_text("x")
        self.assertEqual(self.c.medir([str(r)], self.agora)["pendencias"], [])

    def test_projeto_fora_do_formato_vira_erro_no_briefing(self):
        r = self.repo("ruim")
        self.projeto(r, 'objetivo_atual = "sem nome"\n')
        m = self.c.medir([str(r)], self.agora)
        self.assertIn("falta o campo nome", m["projetos"][0]["erro"])
        txt = self.c.briefing(self.c.ordenar(m, self.agora), m, self.agora)
        self.assertIn("falta o campo nome", txt)


class TestOrdenacao(Base):
    def p(self, pid, **kw):
        base = self.c.pendencia(pid, "x", pid, kw.pop("estado", "incompleto"), "ev", self.agora)
        base.update(kw)
        return base

    def test_vaga_reservada_para_pessoa_esperando(self):
        ps = [self.p(f"a{i}") for i in range(6)] + [self.p("cliente", pessoa_esperando=True, desde="2026-11-01T10:00:00-03:00")]
        l = self.c.ordenar({"pendencias": ps, "data": "2026-11-25", "gerado_em": "x"}, self.agora)
        self.assertEqual(len(l["tarefas"]), 5)
        self.assertEqual(l["tarefas"][-1]["pendencia_id"], "cliente")
        self.assertIn("posição reservada", l["tarefas"][-1]["motivo"])
        self.assertEqual(l["status"], "ok")

    def test_quebrado_antes_de_incompleto(self):
        ps = [self.p("inc"), self.p("que", estado="quebrado")]
        l = self.c.ordenar({"pendencias": ps, "data": "2026-11-25", "gerado_em": "x"}, self.agora)
        self.assertEqual([t["pendencia_id"] for t in l["tarefas"]], ["que", "inc"])


class TestCheckIn(Base):
    def test_gramatica(self):
        self.assertEqual(self.c.ler_cadencia("weekly mon 06:00"), {"tipo": "weekly", "dia": 0, "hora": 6, "minuto": 0})
        self.assertEqual(self.c.ler_cadencia("monthly 31 09:30")["dia"], 31)
        self.assertIsNone(self.c.ler_cadencia("weekly segunda 06:00"))
        self.assertIsNone(self.c.ler_cadencia("daily 25:00"))

    def test_ultimo_vencido(self):
        qua = self.agora  # quarta 06:15
        self.assertEqual(self.c.ultimo_vencido(self.c.ler_cadencia("weekly mon 06:00"), qua).date(), dt.date(2026, 11, 23))
        self.assertEqual(self.c.ultimo_vencido(self.c.ler_cadencia("daily 07:00"), qua).date(), dt.date(2026, 11, 24))
        fev = dt.datetime(2027, 3, 1, 8, 0, tzinfo=TZ)
        self.assertEqual(self.c.ultimo_vencido(self.c.ler_cadencia("monthly 31 09:00"), fev).date(), dt.date(2027, 2, 28))

    def test_aparece_uma_vez_por_cadencia(self):
        cand = [{"chave": "pessoal:ler", "origem": "pessoal", "nome": "ler", "check_in": "weekly mon 06:00",
                 "pergunta": "Como está a leitura?", "estacionada": False}]
        ci, _, est = self.c.check_ins(cand, {}, self.agora)
        self.assertEqual(len(ci), 1)
        ci2, _, est2 = self.c.check_ins(cand, est, self.agora + dt.timedelta(hours=2))  # mesmo dia: continua
        self.assertEqual(len(ci2), 1)
        self.assertEqual(est2, est)
        ci3, _, _ = self.c.check_ins(cand, est, self.agora + dt.timedelta(days=1))  # dia seguinte: some
        self.assertEqual(ci3, [])
        ci4, _, _ = self.c.check_ins(cand, est, self.agora + dt.timedelta(days=5))  # segunda seguinte: volta
        self.assertEqual(len(ci4), 1)


class TestRodar(Base):
    def test_grava_a_pasta_do_dia(self):
        r = self.repo("site")
        (r / "x.txt").write_text("x")
        metas = self.t / "metas.toml"
        metas.write_text('[[metas]]\nmeta = "Correr 3x por semana"\ncheck_in = "daily 06:00"\n', encoding="utf-8")
        self.perfil([r], metas)
        pasta, st = self.c.rodar(agora=self.agora)
        self.assertEqual(st["estado"], "ok", st)
        self.assertEqual(pasta.name, "2026-11-25")
        for f in ("status.json", "medicao.json", "lista.json", "briefing.md"):
            self.assertTrue((pasta / f).exists(), f)
        txt = (pasta / "briefing.md").read_text()
        self.assertTrue(txt.startswith("Prioridades de 25/11 · medição das 06:15"))
        self.assertIn("Check-in\n- Como está Correr 3x por semana?", txt)
        self.assertNotIn("Números da semana", txt)

    def test_domingo_tem_numeros_da_semana(self):
        dom = dt.datetime(2026, 11, 29, 6, 15, tzinfo=TZ)
        pasta, st = self.c.rodar(agora=dom)
        self.assertIn("Números da semana", (pasta / "briefing.md").read_text())

    def test_erro_vai_para_o_status(self):
        (self.t / "perfil.toml").write_text('[ciclo]\nprojetos = "não é lista"\n')
        self.c = importlib.reload(self.c)
        pasta, st = self.c.rodar(agora=self.agora)
        self.assertEqual(st["estado"], "erro")
        self.assertIn("precisa ser uma lista", st["erro"])
        self.assertEqual(json.loads((pasta / "status.json").read_text())["estado"], "erro")

    def test_pasta_e_pausado(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(self.c.main(["--pasta"]), 0)
        self.assertTrue(out.getvalue().strip().startswith(str(self.t / "saida")))
        (self.t / "saida").mkdir(exist_ok=True)
        (self.t / "saida" / "PAUSADO").write_text("")
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(self.c.main([]), 0)
        self.assertIn("ciclo pausado", out.getvalue())


LISTAS = {
    "em_andamento": {"nome": "🤖 Em andamento", "id": "and"},
    "listas": [
        {"nome": "Inbox", "id": "inbox123", "papel": "inbox", "candidata_hoje": True},
        {"nome": "💼 Trabalho", "id": "trab", "papel": "frente", "descricao": "clientes e projetos", "candidata_hoje": True},
        {"nome": "🏠 Pessoal", "id": "pess", "papel": "frente", "descricao": "casa e saúde", "candidata_hoje": True},
        {"nome": "Débito técnico", "id": "debi", "papel": "debito", "candidata_hoje": True},
        {"nome": "⏳ Aguardando", "id": "agu", "papel": "aguardando", "candidata_hoje": False},
        {"nome": "💡 Ideias", "id": "ide", "papel": "destino", "candidata_hoje": False},
    ],
    "projeto_lista": {"site": "💼 Trabalho"},
    "lista_padrao_ciclo": "Débito técnico",
}


class TestSecretaria(Base):
    HOJE = "2026-11-25"

    def setUp(self):
        super().setUp()
        (self.t / "listas.json").write_text(json.dumps(LISTAS), encoding="utf-8")
        self.L = self.s.carregar_listas()
        self.pasta = self.t / "saida" / self.HOJE
        self.pasta.mkdir(parents=True)
        self.lista = {"status": "ok", "tarefas": [
            {"titulo": "1ª · site · incompleto · 2 commit(s) sem push em main", "pendencia_id": "git:site:push:main",
             "descricao": "d", "prioridade": 5, "motivo": "m"},
            {"titulo": "2 · app · quebrado · repositório não existe", "pendencia_id": "repo:app:faltando",
             "descricao": "d", "prioridade": 0, "motivo": "m"}], "fora": []}

    def t_(self, id_, pid, **kw):
        return {"id": id_, "projectId": pid, "title": id_, "dueDate": kw.get("due"), "tags": kw.get("tags", []),
                "priority": 0, "chave": kw.get("chave")}

    def test_regras_do_dia(self):
        plano = {"tarefas": [
            self.t_("sem-data", "trab"),
            self.t_("com-data", "trab", due="2026-11-30T00:00:00.000-0300"),
            self.t_("aguardando", "agu"),
            self.t_("caixa", "inbox123"),
            self.t_("caixa2", "inbox123"),
            self.t_("velha-ciclo", "debi", tags=["ciclo"], chave="git:site:sujo"),
            self.t_("hoje-do-dono", "pess", due="2026-11-25T00:00:00.000-0300"),
        ], "mover": [{"id": "caixa", "para": "💡 Ideias"}, {"id": "sem-data", "para": "🏠 Pessoal"},
                     {"id": "caixa2", "para": "Lista que não existe"}],
            "hoje": [{"ref": "com-data"}, {"ref": "aguardando"}, {"ref": "sem-data", "motivo": "prazo"},
                     {"ref": "ciclo:1", "motivo": "push"}, {"ref": "fantasma"}]}
        e = self.s.compilar(self.HOJE, self.pasta, self.lista, plano, self.L, False)
        ops = e["ops"]
        por_op = {}
        for o in ops:
            por_op.setdefault(o["op"], []).append(o)
        # pendência que a medição não vê mais: concluída; as duas novas: criadas com a chave
        self.assertEqual([o["id"] for o in por_op["concluir"]], ["velha-ciclo"])
        criadas = por_op["criar"]
        self.assertEqual(len(criadas), 2)
        self.assertEqual(criadas[0]["task"]["projectId"], "trab", "projeto_lista manda o site para Trabalho")
        self.assertEqual(criadas[1]["task"]["projectId"], "debi", "sem mapeamento vai para a lista padrão")
        self.assertIn("chave-ciclo: git:site:push:main", criadas[0]["task"]["content"])
        # só move o que está no Inbox, para destino válido
        self.assertEqual([(o["id"], o["para"]) for o in por_op["mover"]], [("caixa", "ide")])
        # hoje: com data não, aguardando não, sem data sim, ciclo:1 sim
        av = " | ".join(e["resumo"]["avisos"])
        self.assertIn("tem data sua", av)
        self.assertIn("lista não permitida", av)
        self.assertIn("tarefa desconhecida", av)
        self.assertIn("não é do Inbox", av)
        self.assertIn("destino inválido", av)
        self.assertEqual([x.get("id") or x.get("ref") for x in e["escolhidas"]], ["sem-data", "ciclo:1"])
        self.assertEqual(e["resumo"]["vagas"], 4, "uma vaga já é da tarefa de hoje do dono")
        upd = next(o for o in ops if o["op"] == "atualizar" and o["id"] == "sem-data")
        self.assertEqual(upd["task"]["dueDate"], "2026-11-25T00:00:00.000-0300")
        self.assertIn("ia-hoje", upd["task"]["tags"])
        self.assertEqual(criadas[0]["task"]["timeZone"], "America/Sao_Paulo")
        self.assertFalse(any(o["op"] == "apagar" for o in ops))

    def test_dono_redatou_perde_etiqueta_e_sobra_volta(self):
        (self.t / "saida" / "2026-11-24").mkdir()
        (self.t / "saida" / "2026-11-24" / "recibo.json").write_text(json.dumps(
            {"datas_ia": {"adiada": "2026-11-24", "sobra": "2026-11-24"}}))
        plano = {"tarefas": [
            self.t_("adiada", "trab", tags=["ia-hoje"], due="2026-11-28T00:00:00.000-0300"),
            self.t_("sobra", "trab", tags=["ia-hoje"], due="2026-11-24T00:00:00.000-0300"),
        ], "mover": [], "hoje": []}
        e = self.s.compilar(self.HOJE, self.pasta, {"status": "ok", "tarefas": [], "fora": []}, plano, self.L, False)
        upd = {o["id"]: o for o in e["ops"] if o["op"] == "atualizar"}
        self.assertEqual(upd["adiada"]["task"]["tags"], [])
        self.assertNotIn("dueDate", upd["adiada"]["task"], "a data do dono fica")
        self.assertIsNone(upd["sobra"]["task"]["dueDate"], "sobra de ontem volta a ser candidata")

    def test_limite_de_tres_do_ciclo(self):
        lista = {"status": "ok", "fora": [], "tarefas": [
            {"titulo": f"{i} · p · x · t{i}", "pendencia_id": f"repo:p{i}:faltando", "descricao": "", "motivo": ""}
            for i in range(1, 6)]}
        plano = {"tarefas": [], "mover": [], "hoje": [{"ref": f"ciclo:{i}"} for i in range(1, 6)]}
        e = self.s.compilar(self.HOJE, self.pasta, lista, plano, self.L, False)
        self.assertEqual(len(e["escolhidas"]), 3)

    def test_conferir(self):
        plano = {"tarefas": [self.t_("sem-data", "trab"), self.t_("caixa", "inbox123")],
                 "mover": [{"id": "caixa", "para": "💡 Ideias"}], "hoje": [{"ref": "sem-data"}]}
        e = self.s.compilar(self.HOJE, self.pasta, {"status": "ok", "tarefas": [], "fora": []}, plano, self.L, False)
        r = {"resultados": [{"n": i, "op": o["op"], "id": o.get("id"), "ok": True} for i, o in enumerate(e["ops"])],
             "depois": [{"id": "sem-data", "projectId": "trab", "dueDate": "2026-11-25T03:00:00.000+0000",
                         "tags": ["ia-hoje"]}, {"id": "caixa", "projectId": "ide"}]}
        rec = self.s.conferir(self.HOJE, e, r)
        self.assertEqual(rec["conferencia"], "ok")
        self.assertEqual(rec["datas_ia"], {"sem-data": self.HOJE})
        r["depois"][1]["projectId"] = "inbox123"
        rec = self.s.conferir(self.HOJE, e, r)
        self.assertIn("não foi movida", rec["conferencia"])

    def test_prompt_e_ja_feito(self):
        (self.pasta / "lista.json").write_text(json.dumps(self.lista))
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(self.s.main(["prompt", "--dia", self.HOJE]), 0)
        txt = out.getvalue()
        self.assertTrue(txt.startswith(f"PASTA: {self.pasta}"))
        self.assertIn("secretária da manhã de Ana", txt)
        self.assertIn("ciclo:1: site · incompleto · 2 commit(s) sem push em main", txt)
        self.assertIn("💼 Trabalho = clientes e projetos", txt)
        (self.pasta / "recibo.json").write_text("{}")
        out = io.StringIO()
        with redirect_stdout(out):
            self.s.main(["prompt", "--dia", self.HOJE])
        self.assertIn("já feito hoje", out.getvalue())

    def test_medicao_com_erro_para(self):
        (self.pasta / "status.json").write_text(json.dumps({"estado": "erro", "erro": "x"}))
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(self.s.main(["prompt", "--dia", self.HOJE]), 0)
        self.assertIn("medição com erro", out.getvalue())


if __name__ == "__main__":
    unittest.main()
