"""Após conferir Windows e Ubuntu, registre a máquina pronta nas duas cópias."""
import json
import os
import tempfile
from pathlib import Path


def salvar(arquivo, dados):
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=arquivo.parent, delete=False, mode="w", encoding="utf8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    os.replace(f.name, arquivo)


def atualizar(pasta, casa):
    nome = "receita-estado.json"
    origem = pasta / nome
    destino = casa / ".config/kit-mausbot" / nome
    # A conta Ubuntu guarda as confirmações pessoais após a primeira transferência.
    fonte = destino if destino.exists() else origem
    dados = json.loads(fonte.read_text(encoding="utf-8-sig")) if fonte.exists() else {}
    if dados.get("passo_atual") not in (None, "olhar", "prerequisitos", "mausbot") or dados.get("ia_conectada"):
        return
    # Se a pessoa já adiou o login, preserve a orientação e a pendência originais.
    if dados.get("passo_atual") == "mausbot" and "prerequisitos" in dados.get("passos_conferidos", []):
        if not destino.exists():
            salvar(destino, dados)
        elif not origem.exists():
            salvar(origem, dados)
        return
    passos = dados.setdefault("passos_conferidos", [])
    if "prerequisitos" not in passos:
        passos.append("prerequisitos")
    dados.update(passo_atual="mausbot", ia_conectada=False,
                 retomar="Abra o MausBot e confirme o login pela tela antes de continuar.")
    for chave in ("rotinas", "celular"):
        dados.setdefault(chave, False)
    dados.setdefault("erros", [])
    login = "Confirmar login pela tela do MausBot"
    if login not in dados.setdefault("pendencias", []):
        dados["pendencias"].append(login)
    for arquivo in (destino, origem):
        salvar(arquivo, dados)


if __name__ == "__main__":
    atualizar(Path.cwd(), Path.home())
