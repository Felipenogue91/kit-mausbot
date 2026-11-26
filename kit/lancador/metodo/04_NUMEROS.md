# Números

## Quando usar
- Na fase 0, para fazer a conta da meta para a lista (`PLANO.md`, seção 5).
- Em cada fase, para saber o que medir.
- Na fase 4, para fechar a retro.

## O que precisa estar pronto antes
- A meta de vendas, dita por {{NOME}}.
- O tamanho da lista, medido no dia. Não use número de arquivo antigo.
- A tabela "Números dos lançamentos anteriores" em `00_FONTES.md` do produto, se já houve lançamento.

## Estrutura

### 1. A conta de trás para frente
```
lista necessária = meta de vendas ÷ taxa de conversão da lista
```

Qual taxa usar, nesta ordem:
1. **A taxa real do último lançamento deste produto** (`00_FONTES.md`). É a única que vale de verdade.
2. **Sem lançamento anterior: a faixa de mercado, de 1% a 5%** [1]. A fonte chama de média de mercado e não diz de onde tirou o número. Um guia usa 3% como premissa de exemplo [2].

Faça a conta com as duas pontas e mostre as duas:

| Lista | Com 1% | Com 3% | Com 5% |
|---|---|---|---|
| 300 | 3 vendas | 9 vendas | 15 vendas |
| 1.000 | 10 vendas | 30 vendas | 50 vendas |
| 2.000 | 20 vendas | 60 vendas | 100 vendas |

Uma lista pequena e muito quente pode converter acima da faixa. Não há fonte para dizer quanto. Só o primeiro lançamento mede. Não planeje contando com isso.

Se a lista de hoje é menor que a necessária, há três saídas: baixar a meta, alongar a captação ou adiar a data. Escolher é decisão de {{NOME}}.

### 2. O funil e o que se perde em cada passo
| Passo | Referência | Cuidado |
|---|---|---|
| Lista → presença na aula ao vivo | 57% dos inscritos comparecem ao vivo, em média [2] | O dado é de eventos online entre empresas (relatório ON24, dados de 2024), não de lançamento |
| Compra iniciada → compra concluída | Cerca de 70% dos carrinhos são abandonados [2] | O dado é de comércio eletrônico em geral (Baymard Institute) |
| Venda → venda que fica | Conte com reembolso nos 7 dias legais (`02_OFERTA.md`) | Sem referência. Meça |

Use as referências para não se assustar com a perda. Não use como meta.

Uma fonte diz que o último dia da janela costuma trazer metade das vendas [3]. Outra, de um fornecedor de ferramenta, fala em até 30% de conversão em oferta feita em grupo de WhatsApp [4]. Nenhuma das duas mostra a origem do número. Não planeje com elas.

### 3. O que medir em cada fase
As medidas por fase são do guia [2]. A coluna da prova é desta pasta.

| Fase | Medir | De onde vem o número |
|---|---|---|
| 1 Aquecimento | Pessoas na lista, por dia. Custo por inscrito, se houver anúncio | Ferramenta de lista, número do dia |
| 2 Pré-lançamento | Presença e engajamento: quem assistiu, quem respondeu, quem perguntou | Plataforma da aula, respostas |
| 3 Carrinho | Visitas na página, compras iniciadas, vendas por dia, conversão da lista, valor médio da compra | Checkout, número do dia |
| 4 Pós | Pagamentos aprovados, compras recuperadas, reembolsos | Checkout |

Orientação desta pasta: no e-mail, prefira a taxa de clique à de abertura, porque a abertura é mal medida pelos aplicativos de e-mail.

Na fase 3, o número do dia vai para a tabela "Números do dia" do `ESTADO.md`. O bot pede o número. Ele não guarda nem estima.

### 4. A conta das horas
Orientação desta pasta. Antes de marcar a data:
1. Liste as peças que o plano exige (`PLANO.md`, seção 6).
2. Estime as horas de cada uma, somando escrever, gravar, revisar e publicar.
3. Compare com as horas por semana que {{NOME}} confirmou, multiplicadas pelas semanas até a abertura.
4. Se não cabe, corte (ver `01_ESCOLHER.md`, passo 6) ou mude a data.

As horas por semana só valem se {{NOME}} disse o número. Sem o número, a conta fica aberta e vira pergunta no `ESTADO.md`.

### 5. Depois do lançamento
A retro (`RETRO.md`) registra os números reais. A linha de resumo vai para `00_FONTES.md` do produto e passa a ser a taxa do próximo lançamento. A partir do segundo lançamento, a régua de comparação é a do próprio produto.

## Checklist
- [ ] A meta de vendas veio de {{NOME}}.
- [ ] A lista de hoje tem data de medição.
- [ ] A conta foi feita com a taxa real do produto ou, na falta, com as duas pontas da faixa.
- [ ] A diferença entre a lista de hoje e a necessária está escrita, com a saída escolhida.
- [ ] A conta das horas fecha, ou está aberta como pergunta.
- [ ] Cada fase tem a medida e de onde vem o número.

## Erros comuns
- Planejar com conversão de dois dígitos porque "a lista é quente".
- Usar o tamanho de lista de um arquivo antigo.
- Tratar a faixa de mercado como promessa.
- Medir visualização no lugar de inscrito e de venda.
- Estimar depois o número que não foi medido na hora.

## Fontes
1. HeroSpark, "Taxa média de conversão em lançamento digital": https://herospark.com/blog/taxa-media-de-conversao-em-lancamento-digital/
2. HeroSpark, guia "Lançamento digital" (atualizado em 11/11/2026; lido cerca de 70% do texto): https://herospark.com/guias/lancamento-digital
3. systeme.io, resumo do Product Launch Formula: https://systeme.io/blog/product-launch-summary
4. SendPulse, "Como fazer um lançamento meteórico?": https://sendpulse.com/br/blog/lancamento-meteorico
