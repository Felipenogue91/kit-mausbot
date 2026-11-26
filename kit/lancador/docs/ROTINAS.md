# Rotinas do Lançador

**Hoje (23/11/2026): nenhuma rotina está criada, e nenhuma deve ser criada.** Rotina só existe enquanto um lançamento tem data. Nenhum lançamento tem.

Criar e desligar rotina é com {{NOME}} ou com {{CHEFE}}, pelo MausBot. O Lançador não cria rotina. Ligar e desligar são itens do checklist de cada lançamento (`metodo/tipos/`), para ninguém esquecer.

Fatos do MausBot que estas rotinas respeitam: com o aplicativo fechado nada roda; já existe um briefing diário às 07:00; o aviso do lançamento é uma mensagem própria do Lançador, e não um bloco desse briefing (decisão de {{NOME}} em 23/11/2026).

## Quando ligar e desligar

| Rotina | Quando roda | Liga | Desliga |
|---|---|---|---|
| Lançamento: o dia | Todo dia, 07:00 | Quando a abertura é registrada na fonte de decisão (fase 0) | 3 dias depois do fechamento |
| Lançamento: fecho do dia | Todo dia, 20:00 | No dia da abertura | No dia seguinte ao fechamento |
| Lançamento: pós | Segunda-feira, 07:00 | No dia do fechamento | Quando a retro é marcada no `ESTADO.md`, ou depois de 4 semanas |

As três são do bot Lançador. Todas começam conferindo se existe lançamento com data. Se não existe, respondem uma linha pedindo para serem desligadas.

## Texto de cada rotina

### Lançamento: o dia

```
Você é o Lançador. Leia {{PROJETOS}}/lancador/AGENTS.md.
Procure lançamentos com `situacao: com data` em produtos/*/lancamentos/*/ESTADO.md.
Se não houver nenhum, responda só: "Nenhum lançamento com data. Esta rotina pode ser desligada." e pare.
Para cada lançamento com data, leia o ESTADO.md e o CALENDARIO.md e mande uma mensagem curta com:
1. A linha de situação, com os dias até a abertura ou até o fechamento.
2. O que sai hoje, pelo CALENDARIO.md.
3. O que precisa estar pronto nas próximas 48 horas e ainda não está.
4. Se a oferta do PLANO.md ainda é igual à da fonte de decisão. Se mudou, diga o que mudou.
5. As travas abertas, lidas agora no arquivo que o ESTADO.md aponta.
6. No máximo uma pergunta a {{NOME}}.
Só leitura: não marque item, não altere arquivo, não publique nem envie nada.
```

### Lançamento: fecho do dia

```
Você é o Lançador. Leia {{PROJETOS}}/lancador/AGENTS.md.
Procure lançamentos com `fase: 3` e `situacao: com data` em produtos/*/lancamentos/*/ESTADO.md.
Se não houver nenhum, responda só: "Nenhum carrinho aberto. Esta rotina pode ser desligada." e pare.
Para cada um:
1. Peça a {{NOME}} as visitas e as vendas de hoje. Não estime e não use número de outro dia.
2. Quando ele responder, anote na tabela "Números do dia" do ESTADO.md, acrescente uma linha no Registro e faça commit local.
3. Diga o total acumulado e quantos dias faltam para o fechamento.
4. Se houver, sugira um ajuste para a peça de amanhã. Depois de 48 horas sem venda, proponha trocar o ângulo da mensagem. Não proponha mexer em preço, bônus ou prazo.
Não publique nem envie nada.
```

### Lançamento: pós

```
Você é o Lançador. Leia {{PROJETOS}}/lancador/AGENTS.md.
Procure lançamentos com `fase: 4` e `situacao` diferente de `encerrado` em produtos/*/lancamentos/*/ESTADO.md.
Se não houver nenhum, responda só: "Nenhum lançamento em pós. Esta rotina pode ser desligada." e pare.
Para cada um, leia o ESTADO.md e mande uma mensagem curta com os obrigatórios da fase 4 que ainda estão abertos, nesta ordem: entrega aos compradores, depoimentos com permissão, números fechados depois dos 7 dias de reembolso, RETRO.md escrita, decisão sobre segunda chance, rotinas desligadas.
Se a retro já está marcada, responda só: "Retro feita. Esta rotina pode ser desligada."
Só leitura: não marque item nem altere arquivo.
```

## O que não vira rotina

| Ideia | Por que não |
|---|---|
| Resumo diário ou semanal do Lançador sem data | Sem data, nada muda de um dia para o outro. Os pré-requisitos do produto já são cobrados pelo ciclo diário, que lê o `docs/estado/projeto.toml` |
| Coleta automática de métricas | O MausBot não guarda número. O bot pede o número do dia e anota com data |
| Sugestão espontânea de conteúdo ou copy | Isso é do Studio e do Marketing |
| Aviso de venda disparado pelo checkout | É construção nova e depende do checkout de cada produto. Fica como ideia para depois do primeiro lançamento |
