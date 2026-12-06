# Ciclo diário

Duas peças, sem IA e sem depender de outro programa:

1. **`ciclo-diario` (06:15, agendado pelo instalador como `kit-ciclo-diario`)**: mede os repositórios de `[ciclo].projetos` do perfil e grava a pasta do dia em `~/.local/state/ciclo-diario/AAAA-MM-DD/` (`status.json`, `medicao.json`, `lista.json`, `briefing.md`).
2. **`ciclo-secretaria` (06:20, chamado pela Secretária no MausBot)**: a trava. A Secretária lê o TickTick e propõe um plano; o script confere o plano contra as regras (no máximo 5 no Hoje, e até 3 delas vindas da medição; só tarefa sem data ganha a data de hoje, nada é apagado, só o Inbox é triado) e diz exatamente o que aplicar. Depois confere o resultado e grava `recibo.json`, que o briefing das 07:00 lê.

## O que a medição olha

| Pendência | Estado | Id |
|---|---|---|
| mudanças sem commit no checkout principal | incompleto | `git:<repo>:sujo` |
| commits sem push numa branch com upstream | incompleto | `git:<repo>:push:<branch>` |
| worktree com mudanças ou commits fora da main/master | incompleto | `git:<repo>:worktree:<pasta>` |
| registro de worktree cuja pasta sumiu | incompleto | `git:<repo>:worktree-sumiu:<pasta>` |
| repositório que não existe ou não é git | quebrado | `repo:<repo>:faltando` |
| item de `precisa_para_avancar` cuja prova falhou | do zero | `item:<projeto>:<item>` |

Itens declarados: veja `projeto.exemplo.toml`. Metas pessoais com check-in: `metas.exemplo.toml`. O primeiro passo de cada pendência vem do "## Próximo passo exato" do `docs/estado/<branch>.md`.

Ordem do dia: só entra o que pode começar hoje (nada bloqueando); ganha quem destrava mais pendências; desempate por estado (quebrado, incompleto, do zero), projeto que gera receita e o mais antigo; uma vaga é reservada para pessoa esperando; de 3 a 5 tarefas.

## Diferenças do sistema de origem

- A medição era lida de um banco de outro programa (vigia do computador). Aqui ela é feita na hora, por git, então não existe "medição velha".
- A prova `canon` (conferir preço do vault contra o código) ficou de fora: o kit não guarda preço.
- A lista do TickTick para cada projeto vem do `ticktick-listas.json` (`projeto_lista`), gravado pelo prompt 4.

## Comandos

```sh
ciclo-diario            # mede agora (o timer roda às 06:15)
ciclo-diario --pasta    # imprime a pasta do dia
ciclo-secretaria prompt # o que a Secretária roda às 06:20
```

Pausar tudo: crie `~/.local/state/ciclo-diario/PAUSADO`.

## Testes

```sh
python3 -m unittest discover -s tests -v
```
