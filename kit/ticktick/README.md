# ticktick-etapas

Cada sessão de IA (Claude Code, Codex ou agy) vira uma tarefa na lista **🤖 Em andamento** do TickTick. O pedido vira o título. As etapas saem do que a IA já escreve antes de agir ("Vou rodar os testes") e vão sendo marcadas conforme ela avança.

**O TickTick mostra só o que está aberto.** Cada etapa concluída vira uma linha no diário do vault, e a tarefa do terminal sai da lista quando o turno termina com tudo feito.

O título começa com a cor da IA que abriu a sessão: 🟠 Claude Code, 🟢 Codex, 🔵 agy. Depois vem a pasta e o pedido (ex.: `🟢 meu-site: corrigir o checkout`).

**Não gasta token.** O gancho (hook) é chamado pelo programa, não pelo modelo, e só lê o que já está escrito no arquivo da sessão. O gancho não faz rede. Ele grava o estado e dispara um processo em segundo plano que fala com a API, então volta em milissegundos, sai sempre com código 0 e nunca derruba a sessão.

## Diário no vault

Cada etapa concluída, do terminal, vira uma linha na nota do dia, sem IA:

`<pasta do diário>/AAAA-MM-DD.md`, na pasta do campo `[diario].pasta` do perfil (data e hora no fuso `[dono].fuso`). Pasta vazia (`""`) desliga o diário.

```markdown
## Etapas concluídas

### 🟠 ticktick-etapas: <pedido>
- 14:02 Vou rodar os testes
```

- **Um bloco por sessão.** O título é o do primeiro registro do dia. Duas sessões com o mesmo título ganham `(2)`.
- **Só acrescenta.** A linha entra no fim do bloco dela; um bloco novo entra no fim de "## Etapas concluídas". A gravação começa no ponto de inserção, então o que vem antes não é regravado. Pode anotar na nota à vontade. Se ela for salva durante a escrita, o programa lê de novo (uma edição no mesmo instante ainda pode ser perdida).
- **Uma vez só.** O estado da sessão guarda o que já foi escrito (`diario_visto`), e uma linha idêntica no bloco não se repete.
- **Etapa que não foi concluída não entra** (turno interrompido).
- **Nunca derruba nada.** Se não der para escrever, vai para o log e fica em `diario_fila`, para o próximo gancho. Se a pasta-mãe do diário não existir, nada é criado.
- A nota nasce com um frontmatter curto (título, data, etiqueta `diario`). O programa não faz commit no vault.
- Outra pasta: variável `TICKTICK_ETAPAS_DIARIO_DIR`.

**Como desligar o diário:** `touch ~/.local/state/ticktick-etapas/sem-diario` (apague o arquivo para religar). Desligado, nenhuma tarefa é apagada: a do terminal volta a ser só concluída no fim do turno.

## Quando a tarefa sai do TickTick

| Origem | Regra |
|---|---|
| Terminal (🟠🟢🔵) | o turno termina com todas as etapas feitas: a tarefa é **apagada** (o registro está no diário) |
| Terminal com etapa por fazer, turno interrompido ou trabalho em segundo plano | a tarefa fica |

- Só são apagadas tarefas criadas por este sistema (o id guardado no estado da sessão).
- **Nunca é apagada** a tarefa com uma linha começando em "Falta" ("Falta você", "Falta de você", "Falta:") no `content` ou no `desc`. Ela fica aberta, com as etapas atualizadas.
- Não sai se o diário daquela sessão ainda não foi escrito.
- Turno novo numa sessão cuja tarefa saiu abre uma tarefa nova; o id apagado é esquecido.
- Se apagar falhar, vai para o log. Com 404 o id é esquecido; nos outros erros o próximo fim de turno tenta de novo (não há nova tentativa sozinha).
- A lista própria da IA (`TaskCreate`, `update_plan`, `update_steps`) segue a mesma regra: só sai no fim do turno.

## Como as etapas são montadas (`ticktick_diario.py`, comando `ticktick-diario`)

| Programa | De onde vem a etapa | Eventos | Onde está o gancho |
|---|---|---|---|
| Claude Code 2.1.331 | texto escrito junto com cada ferramenta, lido do transcript | `UserPromptSubmit`, `PostToolUse`, `PostToolUseFailure`, `Stop` | `~/.claude/settings.json` |
| Codex 0.171.0 | comentários (`phase: commentary`) do transcript | `UserPromptSubmit`, `PostToolUse`, `Stop` | `~/.codex/hooks.json` (o Codex pede uma vez para confiar nos ganchos novos) |
| agy 1.5.16 | `PLANNER_RESPONSE` com ferramenta, do `transcript_full.jsonl`; na falta, o `toolSummary` do comando (no máximo um por minuto) | `PostToolUse`, `Stop` | `~/.gemini/config/hooks.json`, grupo `ticktick-etapas` |

- Só vira etapa a frase de intenção ("vou…", "agora…", verbo na 1ª pessoa, gerúndio no início). Constatações ficam de fora.
- Pedido curto ou de continuação ("pera", "sim", "pode") mantém o título anterior.
- A tarefa só é criada com 2 etapas ou mais. O TickTick mostra as 12 últimas; as antigas viram "… N etapas anteriores".
- Se a IA montar a própria lista (`TaskCreate`/`TaskUpdate`, `update_plan`, `update_steps`), a lista dela manda e o diário sai da frente.
- Opcional, desligado: `TICKTICK_ETAPAS_IA=1` chama um modelo barato separado para resumir as etapas. Esse caminho gasta token fora da sessão principal.
- Simular numa sessão antiga sem tocar no TickTick: `ticktick-diario simular <transcript>`.

Na instalação do kit, os ganchos entram no `~/.claude/settings.json`, no `~/.codex/hooks.json` e no `~/.gemini/config/hooks.json` (o instalador guarda uma cópia de cada arquivo antes de mexer).

No v3, o TickTick acompanha as sessões do terminal. Os chats do MausBot ficam para a v3.1.

## Resumo do que mexeu (`ticktick-diario resumo`)

Gera, sem IA e sem rede, um Markdown curto com o fim de cada conversa, para outro bot (a Secretária, às 06:00) dizer o que ficou esperando {{NOME}} sem reler conversas inteiras. O comando só gera o arquivo: o agendamento e o bot ficam no MausBot.

```sh
ticktick-diario resumo   # imprime o caminho: ~/.local/state/ticktick-etapas/resumo/AAAA-MM-DD.md (data ({{FUSO}}))
```

- **Quais tarefas entram:** as ainda abertas (🟠🟢🔵 do terminal que tenham o transcript no estado) cuja conversa mexeu desde o último resumo. Na primeira vez, as últimas 24 h.
- **"Aberta" é pelo estado local.** Uma tarefa concluída à mão no app continua entrando se a conversa mexer.
- **Um bloco por tarefa:** id no TickTick, título, hora da última atividade, se o último turno terminou ou foi interrompido (ou ainda está rodando), a última mensagem de {{NOME}} (até 600 caracteres) e o fim da resposta da IA (até 1200 caracteres, só texto, sem saída de ferramenta).
- **Mensagem de {{NOME}}:** sai sem avisos do sistema. Recados de agentes, avisos de tarefa e o `/compact` não contam.
- **Nada mexeu:** o arquivo diz isso numa linha. Conversa cujo arquivo não existe ou não abre aparece numa linha no fim, com o id da tarefa.
- **Hora do último resumo:** em `~/.local/state/ticktick-etapas/resumo.json`. Cada execução avança essa hora e reescreve o arquivo do dia, então uma segunda execução no mesmo dia só traz o que mexeu depois da primeira. Apague o `resumo.json` para voltar às últimas 24 h.

## Descrição da tarefa (`content`)

A sincronização escreve a descrição **uma vez só, quando cria a tarefa** (programa, pasta e sessão). Depois disso o texto é de quem editar: é ali que entra a linha "Falta você: …". Todo update (ganchos e `ticktick-etapas etapa`) lê a tarefa e devolve `content` e `desc` exatamente como estão. Se não conseguir ler a tarefa, não atualiza e registra no log. Uma edição feita no mesmo instante, entre a leitura e a gravação, ainda pode ser perdida.

## Arquivos

- Scripts: `ticktick_etapas.py` (base e uso manual, `~/.local/bin/ticktick-etapas`) e `ticktick_diario.py` (ganchos, `~/.local/bin/ticktick-diario`), só biblioteca padrão
- Token: `~/.config/ticktick-etapas/token`, uma linha só com o token pessoal da Open API (o `~/.config/ticktick` é do app, não mexa)
- Estado: `~/.local/state/ticktick-etapas/` (`sessoes/` guarda sessão → tarefa; `lista.json` guarda o id da lista; `manuais/` as tarefas criadas à mão; `resumo/` os resumos diários e `resumo.json` a hora do último)
- Log de erros: `~/.local/state/ticktick-etapas/log`. O token nunca é impresso nem registrado.
- Captura de payloads, para depuração: `touch ~/.local/state/ticktick-etapas/capturar` grava cada payload em `capturas/`. Apague o arquivo para desligar.

## Uso manual (outros agentes)

```sh
id=$(ticktick-etapas iniciar --titulo "Migrar banco" --etapas "backup;migrar;validar")
ticktick-etapas etapa "$id" 1 --feita      # --desfeita desmarca; marcar a última conclui a tarefa
ticktick-etapas concluir "$id"
```

## Como desligar

- **Claude Code:** em `~/.claude/settings.json`, apague os blocos com `ticktick-diario hook claude`.
- **Codex:** em `~/.codex/hooks.json`, apague os blocos com `ticktick-diario hook codex`. Os índices dos ganchos seguintes mudam e o Codex pede para confiar neles de novo.
- **agy:** em `~/.gemini/config/hooks.json`, apague a chave `"ticktick-etapas"`.
- **Tudo de uma vez, sem editar config:** `rm ~/.local/bin/ticktick-diario`. Os ganchos passam a dar erro não bloqueante (comando inexistente) e as sessões continuam normais. Limpe as configs depois.

## Windows

- A trava entre processos usa `msvcrt.locking` (o `fcntl` não existe no Windows). O teste `TestTravaWindows` exercita esse caminho com um msvcrt de mentira.
- O processo em segundo plano sai sem janela (`DETACHED_PROCESS | CREATE_NO_WINDOW`).
- O Python do Windows não traz a base de fusos: sem o pacote `tzdata` (`py -m pip install tzdata`), vale o fuso do computador.

## Testes

```sh
python3 -m unittest discover -s tests -v
```

Usam payloads reais capturados (`tests/fixtures/`) e um servidor falso da API em localhost. Nenhum teste fala com o TickTick de verdade nem escreve no vault.
