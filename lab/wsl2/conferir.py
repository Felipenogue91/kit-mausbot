"""Conta o intervalo observado sem confundir tempo desligado com atividade."""
import argparse
from datetime import datetime
from pathlib import Path

def instant(value):
    result = datetime.fromisoformat(value)
    if not result.tzinfo:
        raise ValueError("inclua o fuso horário")
    return result

def medir(pulsos, inicio, fim):
    if fim <= inicio:
        raise ValueError("fim deve vir depois do início")
    amostra = [t for t in pulsos if inicio <= t <= fim]
    pontos = [inicio, *amostra, fim]
    intervalos = [(b-a).total_seconds() for a, b in zip(pontos, pontos[1:])]
    duracao = (fim-inicio).total_seconds()
    maior = max(intervalos)
    passou = duracao >= 1800 and maior <= 75 and min(intervalos) >= 0 and len(amostra) >= 30
    return len(amostra), duracao, maior, passou

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("arquivo", type=Path, help="pulso.log do Ubuntu")
    parser.add_argument("inicio", type=instant, help="fechamento da última janela, ISO com fuso")
    parser.add_argument("fim", type=instant, help="antes de reabrir o Ubuntu, ISO com fuso")
    args = parser.parse_args()
    valores = [instant(x) for x in args.arquivo.read_text().splitlines() if x.strip()]
    n, segundos, buraco, ok = medir(valores, args.inicio, args.fim)
    print(f"{n} pulsos em {segundos:.1f} s. Maior intervalo incluindo bordas {buraco:.1f} s.")
    raise SystemExit(0 if ok else 1)
