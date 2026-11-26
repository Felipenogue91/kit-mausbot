# Receita: Relâmpago

Campanha curta para quem já conhece o produto. Não tem conteúdo de pré-lançamento.

## Quando usar
- A base já conhece a marca e o produto, e está engajada [2].
- Existe um motivo claro e plausível para a curta duração [1].
- O objetivo é caixa rápido ou levar a base para uma oferta que ela já entende [1].
- Há pouco tempo de produção. É o tipo de menor duração [1].

Não use para apresentar um produto novo a quem não o conhece. Sem os conteúdos, não há tempo para criar desejo.

## O que precisa estar pronto antes
- O produto pronto, a página de vendas no ar e o checkout testado.
- Uma base de e-mails selecionada [2], ou outro canal em que o contato é seu.
- O motivo real do prazo, escrito em uma frase (`02_OFERTA.md`, seção 5).

## Estrutura

### Como funciona
1. **Aviso curto.** Dois ou três dias antes, a base fica sabendo que algo abre em um dia marcado. Orientação desta pasta: o aviso cria antecipação sem precisar de conteúdo longo.
2. **Janela.** As fontes falam em 3 a 10 dias [1] e em 5 a 7 dias [2]. A oferta pode trazer bônus ou condição especial [2]. O que ela traz é o que está na fonte de decisão.
3. **Fechamento na hora marcada.**
4. **Pós curto:** entrega, números e uma retro de uma página.

### O que fecha
O Relâmpago vive do motivo do prazo. Motivos reais: uma turma que começa, um bônus com capacidade limitada, uma condição que muda na data. "Promoção" sem motivo não é Relâmpago, é desconto.

Orientação desta pasta: no máximo um Relâmpago entre dois lançamentos maiores. Usado com frequência, ele ensina a base a esperar a próxima condição.

### Calendário relativo
D0 é o dia da abertura. O exemplo usa uma janela de 5 dias.

| Dias | Fase | O que acontece |
|---|---|---|
| D-7 a D-4 | 0 preparação | Oferta e motivo do prazo decididos, checkout testado, peças escritas |
| D-3 a D-1 | 1 aquecimento | Aviso à base: o que abre, para quem e quando |
| (não tem) | 2 pré-lançamento | Este tipo pula a fase 2 |
| D0 a D+4 | 3 carrinho | Abertura, prova, objeção, último dia |
| D+5 em diante | 4 pós | Entrega, números, retro |

## Checklist
Cole no `ESTADO.md` do lançamento. Um item que não se aplica sai, com uma linha no "Registro".

```markdown
## Fase 0: preparação
- [ ] F0-01 Tipo e canais escolhidos, com o motivo real do prazo em uma frase · prova: arquivo (PLANO.md, seções 1 e 3) · obrigatório
- [ ] F0-02 Contexto do produto com os campos obrigatórios preenchidos (01, 02 e 05) · prova: arquivo · obrigatório
- [ ] F0-03 Oferta registrada na fonte de decisão: o que se compra, preço, pagamento, o que fecha · prova: fonte · obrigatório
- [ ] F0-04 Uma compra real passou pelo checkout de ponta a ponta · prova: {{NOME}} · obrigatório
- [ ] F0-05 Meta de vendas e conta da lista feitas · prova: arquivo (PLANO.md, seção 5) · obrigatório
- [ ] F0-06 Datas de abertura e de fechamento registradas · prova: fonte · obrigatório
- [ ] F0-07 Uma prova real com permissão de uso em 03_PROVAS.md · prova: arquivo · obrigatório
- [ ] F0-08 Mensagens do aviso e da janela escritas e aprovadas · prova: arquivo (pecas/) · obrigatório
- [ ] F0-09 Página de vendas conferida com a fonte de decisão · prova: {{NOME}} · obrigatório
- [ ] F0-10 CALENDARIO.md montado · prova: arquivo
- [ ] F0-11 Rotina "Lançamento: o dia" ligada · prova: {{NOME}}
**Sai da fase quando:** todos os obrigatórios estão marcados e {{NOME}} confirma.

## Fase 1: aquecimento
- [ ] F1-01 Aviso enviado à base: o que abre, para quem e quando · prova: {{NOME}} · obrigatório
- [ ] F1-02 Lista medida no dia do aviso · prova: {{NOME}} · obrigatório
- [ ] F1-03 Rotina "Lançamento: fecho do dia" ligada · prova: {{NOME}}
**Sai da fase quando:** todos os obrigatórios estão marcados e {{NOME}} confirma. Este tipo pula a fase 2: passe a `fase: 3`.

## Fase 2: pré-lançamento
Este tipo não tem fase 2.

## Fase 3: carrinho
- [ ] F3-01 Abertura na data e na hora prometidas, com mensagem nos canais escolhidos · prova: {{NOME}} · obrigatório
- [ ] F3-02 Número do dia anotado todos os dias da janela · prova: arquivo (ESTADO.md, "Números do dia") · obrigatório
- [ ] F3-03 Mensagem de prova e mensagem de objeção enviadas · prova: {{NOME}}
- [ ] F3-04 Mensagens do último dia enviadas · prova: {{NOME}} · obrigatório
- [ ] F3-05 Fechamento na data e na hora marcadas · prova: {{NOME}} · obrigatório
**Sai da fase quando:** o prazo fechou na data marcada.

## Fase 4: pós
- [ ] F4-01 Boas-vindas enviadas a quem comprou, com o primeiro passo · prova: {{NOME}} · obrigatório
- [ ] F4-02 Números fechados, com reembolsos dos 7 dias, e RETRO.md escrita · prova: arquivo · obrigatório
- [ ] F4-03 Linha de resumo copiada para 00_FONTES.md do produto · prova: arquivo · obrigatório
- [ ] F4-04 Rotinas do lançamento desligadas, ou nunca foram ligadas · prova: {{NOME}} · obrigatório
**Sai da fase quando:** a retro está escrita. O lançamento passa para `situacao: encerrado`.
```

## Erros comuns
- Prazo curto sem motivo que a base consiga entender [1].
- Usar o Relâmpago para produto que a base não conhece.
- Repetir a cada mês.
- Desconto que não está na fonte de decisão, ou preço "de" que nunca foi cobrado.
- Mandar para a base inteira quando a oferta serve só a uma parte dela.

## Fontes
1. HeroSpark, "Tipos de Lançamento: conheça 8 estratégias": https://herospark.com/blog/tipos-de-lancamento/
2. Tray, "Tipos de lançamento: conheça os 8 principais": https://tray.com.br/escola/tipos-de-lancamento/
