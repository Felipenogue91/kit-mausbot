"""Leitura do perfil e da equipe, compartilhada pelos dois geradores."""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
CONFIG = Path.home() / ".config" / "kit-mausbot"
sys.path.insert(0, str(RAIZ))

from kit.ciclo.comum import PERFIL, ler_dados
from kit.instalar import juntar, ler_perfil


def render(texto: str, campos: dict) -> str:
    def substituir(campo):
        nome = campo.group(1)
        if nome not in campos:
            raise ValueError(f"campo sem valor: {nome}")
        return campos[nome]

    resultado = re.sub(r"\{\{\s*([A-Z_]+)\s*\}\}", substituir, texto)
    if "{{" in resultado:
        raise ValueError("sobrou um campo {{...}} por preencher")
    return resultado


def ler_equipe(arquivo: Path, caminho_perfil: Path):
    perfil, campos = ler_perfil(caminho_perfil)
    equipe = ler_dados(arquivo)
    dono = perfil["dono"]
    chefe = perfil.get("chefe", {})
    padrao = equipe["chefe_padrao"]
    nome = (chefe.get("nome") or padrao["nome"]).strip()
    foto = chefe.get("foto", padrao["foto"])
    opcionais = perfil.get("equipe", {}).get("opcionais", [])
    bots = [
        bot for bot in equipe["bots"]
        if bot["obrigatorio"] or (
            bot["nome"] in opcionais and (bot.get("pasta") != "{{VAULT}}" or campos["VAULT"])
        )
    ]
    for campo in ("PROJETOS", "VAULT"):
        if campos[campo]:
            campos[campo] = Path(campos[campo]).absolute().as_posix()
    campos.update(
        NOME_DO_CHEFE=nome,
        CHEFE=nome,
        SILENCIO=dono.get("silencio", "22:00–07:00"),
        HORA_BRIEFING=dono.get("hora_briefing", "07:00"),
        HORA_BOA_NOITE=dono.get("hora_boa_noite", "21:30"),
        LISTA_CURTA_DA_EQUIPE=juntar([
            bot["nome"] for bot in bots if bot["nome"] != "{{NOME_DO_CHEFE}}"
        ]),
    )
    return bots, campos, foto
