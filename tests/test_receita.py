"""Confere a estrutura e os limites da receita de instalação da v3."""

from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parents[1]
# O texto de instalação e o LEIA-ME ficam fora do GitHub: o dono manda direto às pessoas.
PROMPT = RAIZ / "privado" / "PROMPT.md"
precisa_prompt = pytest.mark.skipif(not PROMPT.exists(), reason="texto de instalação fica só no PC do dono")
SISTEMAS = {"linux", "mac", "windows"}
PASSOS = (
    "olhar", "prerequisitos", "mausbot", "cli-mausbot", "ai-memory", "kit",
    "conectores-mausbot", "equipe", "rotinas", "ticktick", "celular", "conferencia",
)

# Portas e ajustes da lista de encaixes que pertencem à instalação de origem.
ENCAIXES = (
    "8799", "8800", ".openmausbot\\", ".openmausbot/", ".openmausbot-profiles", "messages.db", "bots.json",
    "openmausbot.service", "openmausbot.service.d", "modulos-nativos.conf",
    "pastas-do-app.conf", "sem-conectores-claudeai.conf",
    "OMB_DUCKDB_DIR", "OMB_RESOURCES_PATH", "OMB_SKILLS_DIR",
    "OMB_CLAUDE_INHERIT_USER_CONFIG", "openmausbot-atualizou.", "reiniciar-apos-atualizar.sh",
    "openmausbot.desktop", "config.json.bak.", "server.env", "secrets.env",
    "trava-espera", "trava-sistema", "mausbot-conferir", "webhook-conferir",
    "mausbot-memoria", "mausbot-conserto-tokens", "openmausbot-task-workspaces-",
    "ticktick-mausbot", "sessoes.py", "briefing-voz", "skills/.revisions",
    "vigia-contas", "juntar-copia", "medicao-tokens",
)


@pytest.fixture(scope="module")
def receita():
    return yaml.safe_load((RAIZ / "receita.yaml").read_text(encoding="utf-8"))


def test_os_doze_passos_tem_campos_e_dependencias_validas(receita):
    assert receita["versao"] == 3
    passos = receita["passos"]
    assert tuple(p["id"] for p in passos) == PASSOS
    anteriores = set()
    for passo in passos:
        ident = passo["id"]
        assert passo["quem"] in {"ia", "pessoa", "juntos"}, ident
        assert passo["por_onde"] in {"app", "cli-oficial", "kit", "site-oficial", "sistema"}, ident
        assert isinstance(passo["titulo"], str) and passo["titulo"].strip(), ident
        assert isinstance(passo["faz"], dict) and passo["faz"], ident
        assert isinstance(passo["conferir"], list) and passo["conferir"], ident
        assert isinstance(passo["se_der_erro"], list) and passo["se_der_erro"], ident
        assert all(isinstance(tentativa, str) and tentativa.strip() for tentativa in passo["se_der_erro"]), ident
        for prova in passo["conferir"]:
            assert prova.get("comando") or prova.get("acao"), ident
        assert isinstance(passo["precisa_de"], list), ident
        assert set(passo["precisa_de"]) <= anteriores, ident
        anteriores.add(ident)


def test_comandos_por_sistema_cobrem_linux_mac_e_windows(receita):
    for passo in receita["passos"]:
        comandos = [passo["faz"], *(prova.get("comando") for prova in passo["conferir"])]
        for comando in comandos:
            if isinstance(comando, dict):
                assert set(comando) in (SISTEMAS, {"todos"}), passo["id"]
                assert all(comando.values()), passo["id"]


def test_comandos_nao_usam_encaixes_e_a_porta_so_aparece_na_proibicao(receita):
    for passo in receita["passos"]:
        for campo in ("antes", "faz", "depois", "conferir", "se_der_erro"):
            instrucoes = str(passo.get(campo, "")).casefold()
            for encaixe in ENCAIXES:
                assert encaixe.casefold() not in instrucoes, (passo["id"], campo, encaixe)
    fora_das_regras = {chave: valor for chave, valor in receita.items() if chave != "regras"}
    assert "8799" not in str(fora_das_regras)
    proibicoes = [regra for regra in receita["regras"] if "8799" in regra]
    assert len(proibicoes) == 1 and "proibido" in proibicoes[0].lower()


@precisa_prompt
def test_prompt_unico_e_orientacoes_por_programa(receita):
    programas = receita["por_programa"]
    assert set(programas) == {"claude", "codex", "agy"}
    for programa, orientacoes in programas.items():
        for chave in ("abrir", "permissoes", "ajudante", "sessao_longa", "ganchos"):
            assert orientacoes.get(chave), (programa, chave)
    campo = "{{" + "ENDERECO_DO_KIT" + "}}"
    assert PROMPT.read_text(encoding="utf-8").count(campo) == 1
    for caminho in ("receita.yaml", "docs/ANDAMENTO.md", "docs/COMO-FUNCIONA.md"):
        assert campo not in (RAIZ / caminho).read_text(encoding="utf-8"), caminho


def test_windows_usa_ubuntu(receita):
    passos = {p["id"]: p for p in receita["passos"]}
    assert "instalar.ps1" in str(passos["prerequisitos"]["faz"]["windows"])
    assert "--maquina" in str(passos["prerequisitos"]["faz"]["linux"])
    for etapa in ("kit", "ai-memory"):
        comandos = passos[etapa]["faz"]
        assert comandos["windows"] == comandos["linux"]
    assert "conferir.ps1" in str(passos["conferencia"]["conferir"])
    assert "winget" not in str(receita)


@precisa_prompt
def test_windows_assistido_nao_espera_consentimento(receita):
    entrada = (RAIZ / "instalar.ps1").read_text()
    assistido = entrada.split("if ($Assistido) {", 1)[1].split("$principal =", 1)[0]
    assert "Start-Process powershell.exe" in assistido
    assert "-Wait" not in assistido and "-Verb RunAs" not in assistido
    assert "return" in assistido
    for texto in (receita["passos"][1]["faz"]["windows"], PROMPT.read_text()):
        assert texto.index("clicar Sim") < texto.index("instalar.ps1 -Assistido")


def test_administrador_em_qualquer_idioma_e_sem_repetir():
    """No Windows em português o grupo é Administradores e a janela reabria sem parar."""
    codigo = (RAIZ / "instalar.ps1").read_text()
    assert "IsInRole('" not in codigo and 'IsInRole("' not in codigo
    assert "S-1-5-32-544" in codigo
    elevar = codigo.split("if (!$principal.IsInRole($admin)) {", 1)[1]
    trava = elevar.split("if ($Elevado) {", 1)[1]
    assert trava.index("exit 1") < trava.index("-Verb RunAs")
    assert '" -Elevado' in elevar.split("-Verb RunAs", 1)[0]


def test_windows_limpo_nao_chama_atalho_interativo():
    codigo = (RAIZ / "conferir.ps1").read_text()
    antes = codigo.split("wsl.exe --list", 1)[0]
    assert r'Test-Path -LiteralPath "$env:ProgramFiles\WSL\wsl.exe"' in antes
    assert "exit 1" in antes


def test_andamento_antes_de_abrir_janela():
    texto = (RAIZ / "instalar.ps1").read_text().split("if ($Assistido) {")[1]
    assert texto.index("Test-Path -LiteralPath $estado") < texto.index("New-Item -Path $estado")
    assert texto.index("New-Item -Path $estado") < texto.index("Start-Process powershell.exe")
    assert "passos_conferidos = @()" in texto


def test_conferencia_aguarda_instalacao_sem_iniciar_ubuntu():
    entrada = (RAIZ / "instalar.ps1").read_text()
    teste = (RAIZ / "conferir.ps1").read_text()
    assert "instalador.lock" in entrada and "instalador.lock" in teste
    assert entrada.index("$trava =") < entrada.index("try { Instalar }") < entrada.index("$trava.Dispose()")
    assert teste.index("OpenRead($trava)") < teste.index("exit 2") < teste.index("wsl.exe --list")


def test_instrucoes_fora_do_repositorio():
    for nome in ("LEIA-ME.md", "PROMPT.md", "COLE-NA-IA.txt"):
        assert not (RAIZ / nome).exists(), nome
    assert "privado/" in (RAIZ / ".gitignore").read_text()
