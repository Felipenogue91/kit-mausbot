# Receita: Meteórico

Oferta feita dentro de grupos de WhatsApp, em um fluxo de cinco dias, com cerca de um dia de venda.

## Quando usar
- Já existe público para levar ao grupo. Sem isso, pode não haver interessados e o efeito é o contrário do esperado [1].
- O público está no WhatsApp e aceita entrar em um grupo.
- O produto está pronto e a oferta é simples de entender.
- Há pouco tempo de produção. Quase tudo é mensagem curta e vídeo curto.

O método foi criado por Talles Quinderé, por volta de novembro de 2016, para uma Black Friday [1][2]. Ele pode ser feito em qualquer época do ano [2]. Usa três gatilhos: antecipação, escassez e pertencimento [1][2].

## O que precisa estar pronto antes
- O produto pronto, a página de vendas no ar e o checkout testado. Confira se a plataforma de venda aguenta o número de pessoas antes do dia da venda [1].
- A condição do grupo (bônus, turma ou valor) registrada na fonte de decisão, com o motivo real.
- Alguém para moderar o grupo nos cinco dias. O moderador precisa conduzir as interações e evitar mensagem indesejada [1][2].
- Consentimento: a pessoa entra no grupo porque quis, pelo link, sabendo que haverá uma oferta (`canais/whatsapp.md`).

## Estrutura

### Como funciona
1. **Captação.** De uma a duas semanas antes, conteúdo e convite levam os interessados para o grupo pelo link [1][2].
2. **O grupo.** Uma fonte diz no máximo 150 pessoas por grupo, com grupo novo ao passar disso [1]. Outra diz no mínimo 150 [2]. Esta pasta segue a primeira: grupos de até 150.
3. **Cinco dias** [2]:

| Dia | O que acontece |
|---|---|
| 1 e 2 | Boas-vindas em vídeo, regras do grupo, apresentação do produto. Avisa que a condição do grupo será anunciada nos próximos dias, sem adiantar detalhes [1][2] |
| 3 | Anuncia a condição e responde dúvidas. Avisa que a venda abre no dia seguinte, com hora marcada [1][2] |
| 4 | Abre a venda na hora marcada e envia o link. O prazo costuma ser de 24 horas, no máximo dois dias [1]. Quem compra vai para um segundo grupo, só de compradores [1][2] |
| 5 | Agradece e encerra o grupo. Se fizer sentido, oferece antes uma segunda chance a quem não comprou, com condição menor que a do dia 4 [1] |

4. **Moderação.** Deixe os comentários fechados e abra em alguns momentos do dia [2].

### O que fecha
A condição do grupo, na hora marcada. Só quem está no grupo recebe a condição: esse é o pertencimento. As fontes não dizem que a escassez precisa ser real. Esta pasta exige:
- A condição existe na fonte de decisão e acaba na hora anunciada.
- Se for desconto, o preço cheio é o que se cobra de verdade fora do grupo.
- A segunda chance do dia 5 é anunciada como segunda chance, com condição menor. Ela não é a mesma oferta reaberta.

Com venda contínua, o produto continua à venda depois. O que acabou foi a condição do grupo.

### Calendário relativo
D0 é o dia da abertura da venda, o dia 4 do grupo.

| Dias | Fase | O que acontece |
|---|---|---|
| D-17 a D-11 | 0 preparação | Oferta e condição decididas, checkout testado, mensagens e vídeos escritos |
| D-10 a D-4 | 1 aquecimento | Convite para o grupo. As pessoas entram pelo link |
| D-3 a D-1 | 2 pré-lançamento | Dias 1, 2 e 3 do grupo |
| D0 | 3 carrinho | Dia 4: venda aberta por cerca de 24 horas |
| D+1 em diante | 4 pós | Dia 5: segunda chance ou encerramento. Depois, entrega, números e retro |

## Checklist
Cole no `ESTADO.md` do lançamento. Um item que não se aplica sai, com uma linha no "Registro".

```markdown
## Fase 0: preparação
- [ ] F0-01 Tipo e canais escolhidos, com o motivo real da condição em uma frase · prova: arquivo (PLANO.md, seções 1 e 3) · obrigatório
- [ ] F0-02 Contexto do produto com os campos obrigatórios preenchidos (01, 02 e 05) · prova: arquivo · obrigatório
- [ ] F0-03 Oferta e condição do grupo registradas na fonte de decisão · prova: fonte · obrigatório
- [ ] F0-04 Uma compra real passou pelo checkout de ponta a ponta · prova: {{NOME}} · obrigatório
- [ ] F0-05 Meta de vendas e conta da lista feitas · prova: arquivo (PLANO.md, seção 5) · obrigatório
- [ ] F0-06 Data e hora da abertura e do fechamento registradas · prova: fonte · obrigatório
- [ ] F0-07 Uma prova real com permissão de uso em 03_PROVAS.md · prova: arquivo · obrigatório
- [ ] F0-08 Mensagens e roteiros dos vídeos dos cinco dias escritos e aprovados · prova: arquivo (pecas/) · obrigatório
- [ ] F0-09 Moderador definido e regras do grupo escritas · prova: arquivo (PLANO.md) · obrigatório
- [ ] F0-10 CALENDARIO.md montado · prova: arquivo
- [ ] F0-11 Rotina "Lançamento: o dia" ligada · prova: {{NOME}}
**Sai da fase quando:** todos os obrigatórios estão marcados e {{NOME}} confirma.

## Fase 1: aquecimento
- [ ] F1-01 Grupo criado, com descrição que diz o que vai acontecer e quando · prova: {{NOME}} · obrigatório
- [ ] F1-02 Convite com o link publicado nos canais escolhidos · prova: {{NOME}} · obrigatório
- [ ] F1-03 Pessoas no grupo contadas no fim da fase e comparadas com a lista necessária · prova: {{NOME}} · obrigatório
**Sai da fase quando:** todos os obrigatórios estão marcados e {{NOME}} confirma.

## Fase 2: pré-lançamento
- [ ] F2-01 Dias 1 e 2: boas-vindas, regras e apresentação do produto enviadas · prova: {{NOME}} · obrigatório
- [ ] F2-02 Dia 3: condição anunciada, igual à da fonte de decisão, com a hora da abertura · prova: {{NOME}} · obrigatório
- [ ] F2-03 Dúvidas do grupo respondidas e objeções anotadas em 02_AVATAR.md · prova: arquivo
- [ ] F2-04 Grupo de compradores criado · prova: {{NOME}} · obrigatório
- [ ] F2-05 Rotina "Lançamento: fecho do dia" ligada · prova: {{NOME}}
**Sai da fase quando:** todos os obrigatórios estão marcados e {{NOME}} confirma.

## Fase 3: carrinho
- [ ] F3-01 Venda aberta na hora marcada, com o link no grupo · prova: {{NOME}} · obrigatório
- [ ] F3-02 Compradores levados para o grupo de compradores · prova: {{NOME}} · obrigatório
- [ ] F3-03 Número do dia anotado · prova: arquivo (ESTADO.md, "Números do dia") · obrigatório
- [ ] F3-04 Condição encerrada na hora marcada · prova: {{NOME}} · obrigatório
**Sai da fase quando:** o prazo fechou na hora marcada.

## Fase 4: pós
- [ ] F4-01 Dia 5: segunda chance decidida e feita, ou agradecimento enviado · prova: {{NOME}} · obrigatório
- [ ] F4-02 Grupo de captação encerrado · prova: {{NOME}} · obrigatório
- [ ] F4-03 Boas-vindas enviadas a quem comprou, com o primeiro passo · prova: {{NOME}} · obrigatório
- [ ] F4-04 Números fechados, com reembolsos dos 7 dias, e RETRO.md escrita · prova: arquivo · obrigatório
- [ ] F4-05 Linha de resumo copiada para 00_FONTES.md do produto · prova: arquivo · obrigatório
- [ ] F4-06 Rotinas do lançamento desligadas, ou nunca foram ligadas · prova: {{NOME}} · obrigatório
**Sai da fase quando:** a retro está escrita. O lançamento passa para `situacao: encerrado`.
```

## Erros comuns
- Fazer sem público. O grupo fica vazio [1].
- Grupo sem moderação: conversa paralela e mensagem indesejada [1][2].
- Uma condição que desvaloriza o produto. A oferta precisa fazer sentido [1].
- Adiantar a condição antes do dia 3 [2].
- Preço cheio inventado para o desconto parecer maior.
- Manter o grupo aberto depois do dia 5 como canal de venda.
- Colocar gente no grupo sem ela ter pedido.

## Fontes
1. HeroSpark, "Lançamento Meteórico: o que é e como fazer?": https://herospark.com/blog/lancamento-meteorico
2. SendPulse, "Como fazer um lançamento meteórico?": https://sendpulse.com/br/blog/lancamento-meteorico
