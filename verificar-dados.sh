#!/bin/sh
# verificar-dados.sh: procura dados pessoais no repositório do kit, nos arquivos e em todo o histórico do git.
#
#   ./verificar-dados.sh                    varre o repositório desta pasta
#   ./verificar-dados.sh --termos ARQ       acrescenta termos seus (um por linha; # = comentário)
#   VERIFICAR_TERMOS="Ana,Minha Marca" ./verificar-dados.sh
#   ./verificar-dados.sh --repo DIR         varre outro repositório
#
# O que procura (sem diferenciar maiúsculas):
#   - os nomes, o login e as marcas e clientes do dono original do kit (guardados codificados aqui,
#     para o script não achar a si mesmo), mais os termos que você passar;
#   - o nome padrão do orquestrador só é permitido nos caminhos previstos pelo kit;
#   - e-mails (o único aceito é o do autor genérico @example.invalid);
#   - tokens e chaves (padrões de sk-, ghp_, github_pat_, xox*, AKIA, AIza, JWT, chave privada, Bearer...);
#   - preços (o símbolo do real e valores com centavos depois da vírgula, como mil e duzentos e cinquenta);
#   - caminhos de pasta pessoal do Linux (a pasta home na raiz, com barra antes e depois).
# Onde: todos os arquivos que iriam no repositório (git ls-files, incluindo os não rastreados que não
# são ignorados) e o histórico inteiro: conteúdo de cada commit, mensagens, autor e committer.
# Sai com 0 se não achou nada e com 1 se achou (mostrando arquivo/commit, linha e categoria).
set -eu

REPO="$(cd "$(dirname "$0")" && pwd)"
TERMOS_ARQ=""
while [ $# -gt 0 ]; do
  case "$1" in
    --termos) TERMOS_ARQ="$2"; shift 2 ;;
    --repo) REPO="$(cd "$2" && pwd)"; shift 2 ;;
    -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "opção desconhecida: $1" >&2; exit 2 ;;
  esac
done
command -v python3 >/dev/null || { echo "precisa do python3" >&2; exit 2; }
git -C "$REPO" rev-parse --git-dir >/dev/null 2>&1 || { echo "$REPO não é um repositório git" >&2; exit 2; }

exec python3 - "$REPO" "$TERMOS_ARQ" <<'PY'
import base64, os, re, subprocess, sys
from pathlib import Path

repo, termos_arq = Path(sys.argv[1]), sys.argv[2]
d = lambda s: base64.b64decode(s).decode("utf-8")

# Termos do dono original (codificados de propósito: o texto literal não aparece no repositório).
TERMOS = [d(x) for x in (
    "ZmVsaXBl bm9ndWVpcmE= bm9ndGVjaA== emVyb29uZQ== emVyb29uZWdn emVybyBvbmU= Y2FtaWxh dGhpYWdv "
    "Ynl0eg== YXR0ZW50aW9ub3M= b3BlbnJlcGx5 b3Blbi1yZXBseQ== ZGl3ZW5uZQ== Zm9ydGFsZXph emVueQ== Zm4gaHVudGVy "
    "ejEgdHJpbGhhcw== ejEgbGF1bmNo ejEgcWE= "
    "VERBSA== VGlpbW8= "
    "VmVudmFuc2U= Z2FtZXI= "
    "L2hvbWUvZmVsaXBlLW5vZ3VlaXJh Lm9wZW5tYXVzYm90L3dvcmtzcGFjZXMvYzdjOWZhNmMtYjA3MC00NTdhLTk5YjgtYmUwMTU4YTViNGVj "
    "Lm9wZW5tYXVzYm90L3Rhc2std29ya3NwYWNlcy9jN2M5ZmE2Yy1iMDcwLTQ1N2EtOTliOC1iZTAxNThhNWI0ZWM= LmNvbmZpZy9vcGVubWF1c2JvdC1zZXJ2aWNvLw== "
    "V29ya3NwYWNlL3J1bnMvMjAyNi0xMi0xMS0xNzE1MDcta2l0LW1hdXNib3QtdjM= LmxvY2FsL2Jpbi9yZ2JvZGUtYnJpZWZpbmctdHY= "
    "V29ya3NwYWNlL3Byb2plY3RzL2hvbWUtYXNzaXRhbnQvcmdib2RlLw==").split()]
NOME_PADRAO = d("cmdib2Rl")
PASTAS_DO_NOME_PADRAO = ("kit/orquestrador/", "kit/skills/modo-zoeira/", "docs/")
ARQUIVOS_DO_NOME_PADRAO = {"kit/assets/" + NOME_PADRAO + "-avatar.png",
                          "perfil.exemplo.toml", "equipe.yaml", "LEIA-ME.md"}
extras = [t.strip() for t in os.environ.get("VERIFICAR_TERMOS", "").split(",") if t.strip()]
if termos_arq:
    extras += [ln.strip() for ln in Path(termos_arq).read_text(encoding="utf-8").splitlines()
               if ln.strip() and not ln.lstrip().startswith("#")]

EMAIL = re.compile(d("W0EtWmEtejAtOS5fJSstXStAW0EtWmEtejAtOS1dKyg/OlwuW0EtWmEtejAtOS1dKykqXC5bQS1aYS16XXsyLH0="))
EMAIL_OK = d("QGV4YW1wbGUuaW52YWxpZA==")
TOKENS = [re.compile(d(x)) for x in (
    "XGJzay1bQS1aYS16MC05Xy1dezIwLH0=", "XGJnaFtwb3Vzcl1fW0EtWmEtejAtOV17MzAsfQ==",
    "XGJnaXRodWJfcGF0X1tBLVphLXowLTlfXXsyMCx9", "XGJ4b3hbYWJwcnNdLVtBLVphLXowLTktXXsxMCx9",
    "XGJBS0lBWzAtOUEtWl17MTZ9XGI=", "XGJBSXphWzAtOUEtWmEtel8tXXszNX0=",
    "XGJleUpbQS1aYS16MC05Xy1dezE1LH1cLltBLVphLXowLTlfLV17MTAsfQ==", "LS0tLS1CRUdJTiBbQS1aIF0qUFJJVkFURSBLRVktLS0tLQ==",
    "KD9pKVxiYmVhcmVyXHMrKD8hXCRceylbQS1aYS16MC05Ll9+Ky8tXXsyMCx9",
    "KD9pKVxiKGFwaVtfLV0/a2V5fHNlY3JldHx0b2tlbnxzZW5oYXxwYXNzd29yZClbIiddP1xzKls6PV1ccypbIiddW14iJ1xzJF17MTYsfVsiJ10=")]
PRECO = [re.compile(re.escape(d("Ulwk").replace("\\", ""))), re.compile(d("KD88IVtcdyQuLF0pXGR7MSwzfSg/OlwuXGR7M30pKixcZHsyfSg/IVtcdyxdKQ=="))]
CASA = d("L2hvbWUv")
PADROES = [("dono", re.compile("|".join(re.escape(t) for t in TERMOS), re.I))]
PADRAO_NOME = re.compile(re.escape(NOME_PADRAO), re.I)
if extras:
    PADROES.append(("termo seu", re.compile("|".join(re.escape(t) for t in extras), re.I)))
PADROES += [("token", p) for p in TOKENS] + [("preço", p) for p in PRECO] + [("pasta pessoal", re.compile(re.escape(CASA)))]


def achados_na_linha(linha: str, caminho=""):
    if caminho not in ARQUIVOS_DO_NOME_PADRAO and not caminho.startswith(PASTAS_DO_NOME_PADRAO):
        m = PADRAO_NOME.search(linha)
        if m:
            yield "dono", m.group(0)
    for cat, p in PADROES:
        m = p.search(linha)
        if m:
            yield cat, m.group(0)
    for m in EMAIL.finditer(linha):
        if not m.group(0).lower().endswith(EMAIL_OK):
            yield "e-mail", m.group(0)


def git_bytes(*args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True).stdout


def git(*args):
    return git_bytes(*args).decode("utf-8", "replace")


def conferir_conteudo(dado, caminho, origem):
    if b"\0" in dado[:8000]:
        return  # binário
    for n, linha in enumerate(dado.decode("utf-8", "replace").splitlines(), 1):
        for cat, txt in achados_na_linha(linha, caminho):
            achou.append(f"{origem}:{n}: [{cat}] {txt}")


achou = []
ignorar = {Path(termos_arq).resolve()} if termos_arq else set()

# 1. arquivos
arquivos = [f for f in git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0") if f]
for rel in arquivos:
    f = repo / rel
    if not f.is_file() or f.resolve() in ignorar:
        continue
    conferir_conteudo(f.read_bytes(), rel, f"arquivo {rel}")
    for cat, txt in achados_na_linha(rel, rel):
        achou.append(f"nome de arquivo {rel}: [{cat}] {txt}")

# 2. autor, committer e mensagens de todos os commits
revisoes = ["--all"]
if subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", "HEAD"],
                  capture_output=True).returncode == 0:
    revisoes.append("HEAD")
commits = git("rev-list", *revisoes).split()
metadados_commits = git("log", *revisoes, "--format=%H%x00%an%x00%ae%x00%cn%x00%ce%x00%B%x01") if commits else ""
for bloco in metadados_commits.split("\x01"):
    if not bloco.strip():
        continue
    h, an, ae, cn, ce, msg = (bloco.strip("\n").split("\0") + [""] * 6)[:6]
    h = h.strip()[:10]
    for papel, nome, email in (("autor", an, ae), ("committer", cn, ce)):
        if not email.lower().endswith(EMAIL_OK):
            achou.append(f"commit {h}: [{papel}] e-mail {email}")
        for cat, txt in achados_na_linha(nome):
            achou.append(f"commit {h}: [{papel} {cat}] {txt}")
    for n, linha in enumerate(msg.splitlines(), 1):
        for cat, txt in achados_na_linha(linha):
            achou.append(f"commit {h} mensagem linha {n}: [{cat}] {txt}")

# 3. Caminhos e conteúdo em todo o histórico, inclusive renomes e arquivos binários.
versoes = set()
caminhos = set()
for commit in commits:
    for entrada in git("ls-tree", "-rz", commit).split("\0"):
        if not entrada:
            continue
        metadados, caminho = entrada.split("\t", 1)
        _, tipo, objeto = metadados.split()
        if (repo / caminho).resolve() in ignorar:
            continue
        origem = f"histórico {commit[:10]} {caminho}"
        if caminho not in caminhos:
            caminhos.add(caminho)
            for cat, txt in achados_na_linha(caminho, caminho):
                achou.append(f"{origem} (nome de arquivo): [{cat}] {txt}")
        if tipo == "blob" and (objeto, caminho) not in versoes:
            versoes.add((objeto, caminho))
            conferir_conteudo(git_bytes("cat-file", "blob", objeto), caminho, origem)

vistos = list(dict.fromkeys(achou))
print(f"Repositório: {repo.name}")
print(f"Arquivos varridos: {len(arquivos)}; commits: {len(commits)}; "
      f"termos do dono: {len(TERMOS) + 1}; termos seus: {len(extras)}")
if vistos:
    print(f"\nAchei {len(vistos)} ocorrência(s):")
    print("\n".join("  " + x for x in vistos))
    sys.exit(1)
print("Nada encontrado: sem nomes, marcas, e-mails (fora o @example.invalid), tokens, preços nem pastas pessoais.")
PY
