#!/usr/bin/env python3
"""Gera o arquivo oficial do team apply ou um departamento para importar pelo app."""
import argparse
import shutil
from pathlib import Path

from comum import CONFIG, PERFIL, RAIZ, ler_equipe, render

AVATAR_EXTENSOES = {".png", ".jpg", ".webp"}
AVATAR_LIMITE = 64 * 1024


def montar_equipe(originais: list[dict], campos: dict, raiz: Path):
    principal = originais[0]["secao"]
    secoes_com_chefe = {bot["secao"] for bot in originais if bot["chefe"]}
    bots, nomes = [], set()
    for original in originais:
        nome = render(original["nome"], campos).strip()
        if not nome or nome.casefold() in nomes:
            raise ValueError(f"nome de bot vazio ou repetido: {nome}")
        nomes.add(nome.casefold())
        arquivo_soul = original.get("soul")
        texto = (raiz / arquivo_soul).read_text(encoding="utf-8") if arquivo_soul else original["instrucoes"]
        soul = render(texto, campos).rstrip()
        if len(soul.encode("utf-8")) >= 24000:
            raise ValueError(f"soul de {nome} precisa ter menos de 24.000 bytes")
        secao = original["secao"]
        bot = {
            "name": nome,
            "team": secao if secao in secoes_com_chefe else principal,
            "title": render(original["titulo"], campos),
            "description": render(original["descricao"], campos),
            "soul": soul,
            "model": original["modelo"],
            "computer": "local",
            "chief": original["chefe"],
            "tools": original["tools"],
        }
        for origem, destino in (("esforco", "effort"), ("aprovacao", "approval"), ("pasta", "cwd")):
            valor = original.get(origem)
            if valor:
                bot[destino] = render(valor, campos)
        bots.append(bot)

    secoes = list(dict.fromkeys(bot["team"] for bot in bots))
    for secao in secoes:
        if sum(bot["chief"] for bot in bots if bot["team"] == secao) != 1:
            raise ValueError(f"{secao} precisa ter exatamente um chefe")
    outras_secoes = [secao for secao in secoes if secao != principal]
    if outras_secoes:
        bots[0]["manages"] = outras_secoes
    return {"version": 1, "teams": [{"name": secao} for secao in secoes], "bots": bots}


def arquivo_equipe(saida, equipe, originais, skills):
    from yaml import safe_dump

    pasta_skills = f"{saida.stem}-skills"
    saida.parent.mkdir(parents=True, exist_ok=True)
    for bot, original in zip(equipe["bots"], originais):
        nomes = original.get("skills", [])
        if nomes:
            bot["skills"] = []
        for nome in nomes:
            relativo = Path(pasta_skills) / nome / "SKILL.md"
            destino = saida.parent / relativo
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(skills[nome], encoding="utf-8")
            bot["skills"].append({"file": relativo.as_posix(), "enabled": True})
    saida.write_text(safe_dump(equipe, sort_keys=False, allow_unicode=True), encoding="utf-8")


def template_departamento(saida, equipe, originais, skills, foto):
    from yaml import safe_dump

    agentes = [
        {
            "key": f"bot-{i}",
            "name": bot["name"],
            "title": bot["title"],
            "description": bot["description"],
            "soul": bot["soul"],
            "appearance": {"color": original["cor"]},
            **({"skills": original["skills"]} if original.get("skills") else {}),
        }
        for i, (bot, original) in enumerate(zip(equipe["bots"], originais), start=1)
    ]
    template = {
        "botmrr": 2,
        "id": "kit-mausbot",
        "name": "Kit MausBot",
        "tagline": "Uma equipe para organizar o dia e acompanhar seu trabalho",
        "summary": "Importe o orquestrador e os assistentes escolhidos no perfil do kit.",
        "category": "Produtividade",
        "author": {"name": "Kit MausBot"},
        "license": "Não especificada",
        "outcomes": ["Organizar o dia e encaminhar pedidos aos assistentes da equipe"],
        "setupMinutes": 5,
        "team": {"name": "Kit MausBot", "leader": agentes[0]["key"]},
        "agents": agentes,
    }
    saida.mkdir(parents=True, exist_ok=True)
    for nome, texto in skills.items():
        destino = saida / "skills" / nome / "SKILL.md"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8")
    incluiu_foto = bool(foto and foto.is_file() and foto.suffix.lower() in AVATAR_EXTENSOES
                        and foto.stat().st_size <= AVATAR_LIMITE)
    if incluiu_foto:
        relativo = Path("avatars") / f"chefe{foto.suffix.lower()}"
        destino = saida / relativo
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(foto, destino)
        agentes[0]["appearance"].update(avatar=relativo.as_posix(), avatarCrop="circle")
    cabecalho = safe_dump(template, allow_unicode=True, sort_keys=False)
    (saida / "team.md").write_text(
        f"---\n{cabecalho}---\n\n# Kit MausBot\n\nImporte pelo menu + → Importar.\n",
        encoding="utf-8",
    )
    return incluiu_foto


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--perfil", type=Path, default=PERFIL)
    parser.add_argument("--equipe", type=Path, default=RAIZ / "equipe.yaml")
    parser.add_argument("--template", action="store_true", help="gera a pasta para + → Importar")
    parser.add_argument("--saida", type=Path, help="arquivo da equipe ou pasta do template")
    args = parser.parse_args()
    try:
        originais, campos, foto = ler_equipe(args.equipe.expanduser(), args.perfil.expanduser())
        raiz = args.equipe.expanduser().resolve().parent
        equipe = montar_equipe(originais, campos, raiz)
        skills = {
            nome: render((raiz / "kit" / "skills" / nome / "SKILL.md").read_text(encoding="utf-8"), campos)
            for bot in originais for nome in bot.get("skills", [])
        }
        foto = raiz / Path(foto).expanduser() if foto else None
        padrao = "departamento" if args.template else "equipe-mausbot.yaml"
        saida = (args.saida or CONFIG / padrao).expanduser()
        incluiu_foto = False
        if args.template:
            incluiu_foto = template_departamento(saida, equipe, originais, skills, foto)
        else:
            arquivo_equipe(saida, equipe, originais, skills)
        print(saida)
        if foto and not incluiu_foto:
            print(f"Foto de {campos['NOME_DO_CHEFE']}: abra as configurações do bot, clique no avatar, "
                  f"use Enviar com {foto} e escolha Formato → Círculo.")
    except (OSError, RuntimeError, ValueError) as erro:
        parser.exit(1, f"{erro}\n")


if __name__ == "__main__":
    main()
