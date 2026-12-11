#!/usr/bin/env python3
"""Gera uma mensagem por bot para criar suas rotinas pausadas no MausBot."""
import argparse
import re
from pathlib import Path

from comum import CONFIG, PERFIL, RAIZ, ler_dados, ler_equipe, render


def montar_mensagens(rotinas: list[dict], bots: list[dict], campos: dict) -> dict[str, str]:
    nomes = {render(bot["nome"], campos).strip() for bot in bots}
    campos = campos.copy()
    for campo in ("BRIEFING", "BOA_NOITE"):
        horario = campos[f"HORA_{campo}"]
        if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", horario):
            raise ValueError(f"hora_{campo.lower()} precisa estar no formato HH:MM")
        hora, minuto = map(int, horario.split(":"))
        campos[f"CRON_{campo}"] = f"{minuto} {hora}"

    por_bot = {}
    for rotina in rotinas:
        nome = render(rotina["bot"], campos).strip()
        if nome not in nomes:
            if rotina.get("opcional"):
                continue
            raise ValueError(f"bot de rotina não está na equipe: {nome}")

        quando = rotina["quando"]
        if quando["tipo"] == "cron":
            cron = render(quando["expressao"], campos)
            fuso = render(quando["fuso"], campos)
            agenda = f"Cron `{cron}`, fuso `{fuso}`"
        elif quando["tipo"] == "limit_reset":
            agenda = f"Retorno da cota de `{quando['motor']}` (`{quando['repetir']}`)"
        else:
            raise ValueError(f"tipo de agenda desconhecido: {quando['tipo']}")

        blocos = [
            f"## {render(rotina['nome'], campos)}",
            f"- Agenda: {agenda}",
            f"- Estado ao criar: **PAUSADA**",
            f"- Duração prevista: {rotina['duracao_min']} min",
        ]
        if rotina.get("limite_min") is not None:
            blocos.append(f"- Limite por execução: {rotina['limite_min']} min")
        if rotina.get("depende_de"):
            blocos.append("- Depende de: " + ", ".join(render(item, campos) for item in rotina["depende_de"]))
        if rotina["ligada"]:
            blocos.append("- Sugerir ativação depois das boas-vindas e com o ok do dono.")
        blocos.extend(("", "Instruções da rotina", "", render(rotina["instrucoes"], campos).rstrip()))
        por_bot.setdefault(nome, []).append("\n".join(blocos))

    inicio = (
        "Crie as rotinas abaixo no MausBot, todas **PAUSADAS**. "
        "Se uma rotina com o mesmo nome já existir, confira e ajuste a existente sem duplicar. "
        "Não execute nenhuma agora. Confira no cartão que cada rotina ficou pausada, "
        "com a agenda e o fuso pedidos, e me avise se alguma não puder ser configurada."
    )
    return {bot: "\n\n".join([inicio, *blocos]) + "\n" for bot, blocos in por_bot.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--perfil", type=Path, default=PERFIL)
    parser.add_argument("--equipe", type=Path, default=RAIZ / "equipe.yaml")
    parser.add_argument("--automacoes", type=Path, default=RAIZ / "automacoes.yaml")
    parser.add_argument("--saida", type=Path, default=CONFIG)
    args = parser.parse_args()
    try:
        bots, campos, _ = ler_equipe(args.equipe.expanduser(), args.perfil.expanduser())
        rotinas = ler_dados(args.automacoes.expanduser())["automacoes"]
        mensagens = montar_mensagens(rotinas, bots, campos)
        saida = args.saida.expanduser()
        arquivos = {}
        for bot, mensagem in mensagens.items():
            nome = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", bot)
            caminho = saida / f"rotinas-{nome}.md"
            chave = caminho.name.casefold()
            if chave in arquivos:
                raise ValueError(f"dois bots geram o arquivo {caminho.name}")
            arquivos[chave] = (caminho, mensagem)
        saida.mkdir(parents=True, exist_ok=True)
        for caminho, mensagem in arquivos.values():
            caminho.write_text(mensagem, encoding="utf-8")
            print(caminho)
    except (OSError, RuntimeError, ValueError) as erro:
        parser.exit(1, f"{erro}\n")


if __name__ == "__main__":
    main()
