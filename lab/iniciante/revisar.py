"""Resumo de chamadas e transcrição legível. O registro integral fica separado."""
from collections import Counter
import json
from pathlib import Path
import re
import sys

for nome in sys.argv[1:]:
    arquivo = Path(nome)
    dados = [json.loads(linha) for linha in arquivo.read_text().splitlines()]
    chamadas = [v for k, v in dados if k == 'chamada' and v.get('name')]
    mensagens = [v for k, v in dados if k == 'item']
    primeira = next(v for v in mensagens if v['type'] == 'userMessage')
    print(arquivo.name, dados[0][1], 'entrada preservada', primeira['content'][0]['text'] == dados[1][1])
    print('Chamadas', dict(Counter(v['name'] for v in chamadas)))
    print('Ferramentas internas', dict(Counter(
        m for v in chamadas for m in re.findall(r'tools\.(\w+)', v.get('input', '')))))
    print('Agentes destinatários', [t for v in mensagens if v['type'] == 'collabAgentToolCall'
                                    for t in v['receiverThreadIds']])
    print('Entradas após a primeira', sum(k == 'entrada' for k, v in dados) - 1)
    with arquivo.with_suffix('.txt').open('w') as saida:
        for k, v in dados:
            if k == 'entrada':
                print('Ana', v, sep='\n', end='\n\n', file=saida)
            if k == 'item' and v['type'] == 'agentMessage':
                print('Luna', v['text'], sep='\n', end='\n\n', file=saida)
            if k in ('PowerShell', 'Windows', 'erro'):
                print(k, v, sep='\n', end='\n\n', file=saida)
