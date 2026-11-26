---
produto: <produto>
lancamento: <AAAA-MM-apelido>
tipo: <semente | interno | relampago | meteorico>
situacao: sem data          # sem data | com data | pausado | encerrado
fase: 0                     # 0 preparação · 1 aquecimento · 2 pré-lançamento · 3 carrinho · 4 pós
abertura: sem data          # AAAA-MM-DD quando estiver na fonte de decisão
fechamento: sem data
modulos:
  cpl: <aula-ao-vivo | videos-gravados | serie-curta | nenhum>
  canais: []                # instagram, email, whatsapp, comunidade
  pecas: []                 # pagina-captura, pagina-vendas, sequencia-emails, stories-e-posts, objecoes
meta: { vendas: null, lista_necessaria: null }
atualizado_em: <AAAA-MM-DD>
---

<!-- Regras deste arquivo: AGENTS.md, seção 4. -->

## Próximo passo
<primeiro item obrigatório aberto da fase atual que não está travado, e de quem ele depende>

## Travas
<!-- Pré-requisitos do produto. Escreva só quais itens importam e o que cada um trava. Não escreva se está aberto ou fechado: isso é lido na hora. -->
Ler na hora em `<caminho do projeto.toml>`.
- <item do arquivo> · trava: <itens do checklist que dependem dele>

## Fase 0: preparação
<!-- Cole aqui os itens da receita do tipo (metodo/tipos/<tipo>.md). -->
**Sai da fase quando:** todos os obrigatórios estão marcados e {{NOME}} confirma.

## Fase 1: aquecimento
**Sai da fase quando:** todos os obrigatórios estão marcados e {{NOME}} confirma.

## Fase 2: pré-lançamento
**Sai da fase quando:** todos os obrigatórios estão marcados e {{NOME}} confirma.

## Fase 3: carrinho
**Sai da fase quando:** o prazo fechou na data marcada.

## Fase 4: pós
**Sai da fase quando:** a retro está escrita. O lançamento passa para `situacao: encerrado`.

## Números do dia
<!-- Só com o carrinho aberto. Uma linha por dia, com o número que {{NOME}} passou. -->
| Data | Visitas | Vendas | Observação |
|---|---|---|---|

## Perguntas abertas
<!-- O que ainda não se sabe e muda o plano. Não vire suposição. -->

## Decisões esperando {{NOME}}

## Registro
<!-- Uma linha por mudança: data · o que mudou · por quê. -->
