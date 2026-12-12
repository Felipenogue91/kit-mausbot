---
name: rodada-noturna
description: Trabalho longo sem a pessoa por perto (madrugada ou várias horas seguidas), com várias unidades de um plano e hora de parar. Use quando a pessoa digitar "/rodada-noturna" ou pedir "roda de madrugada", "deixa rodando", "faz as unidades X a Y até as 6h30", "toca isso enquanto eu durmo". Também ao retomar uma rodada dessas que foi cortada por limite de uso ou falta de crédito.
---

# Rodada noturna

Ao voltar, a pessoa precisa encontrar o trabalho salvo de acordo com as regras do projeto e um relatório atualizado mesmo se a sessão tiver sido cortada. Encerre os processos da rodada até a hora combinada.

## Antes de começar

Conferir e mostrar, em lista curta:

1. **Modelo.** Dizer em qual modelo a sessão está. Se a pessoa citou um modelo pelo nome, é aquele exato. Se a sessão estiver em outro, avisar agora e não começar.
2. **Hora de parar**, no fuso do perfil. Se a hora ou o fuso estiverem indefinidos, pergunte uma vez.
3. **Unidades, em ordem**, com a mais valiosa primeiro, e o que conta como pronta em cada uma (tipos, testes, build, conferência visual).
4. **Acessos.** Testar agora cada token, MCP e permissão que a rodada vai usar. Resolva acessos pendentes antes de começar as unidades que dependem deles.
5. **Commit.** Dizer se o projeto permite commit por unidade. Se não permitir, o trabalho fica no disco e o relatório registra isso.

Publicar, gastar dinheiro, mexer em produção e apagar continuam fora da rodada, a menos que a pessoa tenha aprovado aquela ação para aquela rodada.

## Durante

- Criar o relatório logo no início, em `docs/estado/rodada-<AAAA-MM-DD>.md`, com todas as unidades como pendentes. Atualizar a cada unidade, junto com o arquivo de estado da branch.
- Uma unidade por vez: fazer, conferir a saída real, atualizar o relatório e o estado da branch, salvar em commit se permitido e seguir.
- Unidade só conta como pronta com a saída conferida: testes e build passaram de verdade, arquivo gerado existe e tem o tamanho esperado, tela conferida com captura.
- Unidade que travou: registrar no relatório o que foi tentado e o erro, deixar o trabalho dela fora do commit das outras e seguir para a próxima que não dependa dela.
- Espera por processo: acompanhar pelo número do processo (PID) e com tempo máximo. Não usar laço com `pgrep -f`, que pode encontrar o próprio laço e nunca terminar.
- GPU: olhar `nvidia-smi` antes de lançar, processar um item por vez e conferir cada saída (existe, tamanho, duração pelo `ffprobe`) antes de contar como pronta. Erro de falta de memória no log é falha, mesmo que o comando termine sem erro.
- Verificar a hora com `date` ao fechar cada unidade. Ao chegar ao limite, pare os processos da rodada e registre a unidade parcial. Faltando 30 minutos para a hora de parar, não começar unidade nova: terminar ou registrar a atual e fechar o relatório.

## Retomada depois de um corte

- Ler o relatório da rodada, o arquivo de estado da branch e o `git log`. Continuar da primeira unidade não concluída.
- Mesmo modelo de antes. Uma mensagem da pessoa, como "voltou", quer dizer retomar de onde parou, no mesmo modelo. Se a sessão voltou em outro modelo, avisar e esperar a resposta da pessoa.
- A hora de parar continua a mesma. Se ela já passou, não retomar: fechar o relatório e avisar.

## Relatório final

Tabela com uma linha por unidade: situação (pronta, falhou, não começou), commit, e como foi conferida. Abaixo dela, o que ficou pendente e por quê. Se a pessoa pediu onde anotar as pendências, use esse destino.
