# Escolher: tipo de lançamento, formato de CPL e canais

## Quando usar
- Ao abrir um lançamento novo (item F0-01 de toda receita).
- Quando {{NOME}} pergunta "qual lançamento eu faço?".

## O que precisa estar pronto antes
- `01_PRODUTO.md` e `00_FONTES.md` do produto preenchidos.
- O tamanho de cada canal, medido no dia.
- As horas por semana que {{NOME}} dá a este lançamento. Se não se sabe, pergunte. Não suponha.

## Estrutura

### Passo 1. Isto pede um lançamento?
Orientação desta pasta. Não faça lançamento quando:

| Situação | O que fazer no lugar |
|---|---|
| A compra pede pouca persuasão (preço baixo, decisão rápida) | Venda contínua com página e conteúdo leve. Produto de preço baixo se vende com conteúdo leve; o conteúdo denso é para preço maior ou assinatura [7] |
| Não existe motivo real para um prazo | Não invente um. Venda contínua, ou espere ter uma turma ou um bônus real |
| Não existe lista nem audiência | Primeiro o aquecimento (`fases/1_aquecimento.md`), sem data de abertura |
| O produto não consegue entregar o que a promessa diz | Resolver o produto, ou vender como Semente dizendo o que ainda não existe |

### Passo 2. Seis perguntas
1. O produto está pronto e já foi vendido?
2. Qual é o tamanho da lista e ela é quente (já acompanha) ou fria?
3. Que provas reais existem (`03_PROVAS.md`)?
4. Quantas horas por semana {{NOME}} dá a isto, e por quantas semanas?
5. Qual é o motivo real do prazo?
6. Onde a base já está: e-mail, WhatsApp, comunidade, rede social?

### Passo 3. O tipo
| Tipo | Use quando | Lista | Produto | Duração da janela | Receita |
|---|---|---|---|---|---|
| **Semente** | O produto não está pronto, ou é a primeira venda. É o formato indicado para quem está começando [5][6] | Pequena: de 100 a 300 contatos [6] | Vendido antes de existir e produzido enquanto as aulas acontecem [6] | Curta, definida pelo começo da turma | `tipos/semente.md` |
| **Interno** | O produto está pronto e há uma base engajada [2]. Costuma vir depois de um Semente e pede mais recursos [1] | Do tamanho que a meta pede (`04_NUMEROS.md`) | Pronto, com página de vendas [3] | De 4 a 7 dias [4] | `tipos/interno.md` |
| **Relâmpago** | A base já conhece o produto e existe um motivo claro e plausível para a pressa [1]. Pede base engajada [2] | A própria base, por e-mail [2] | Pronto | De 3 a 10 dias [1], em geral de 5 a 7 [2] | `tipos/relampago.md` |
| **Meteórico** | Já existe público e ele está no WhatsApp [8] | Grupos de até 150 pessoas [8] | Pronto | Fluxo de 5 dias, com cerca de 24 horas de venda [8][9] | `tipos/meteorico.md` |

Regra de decisão, na ordem. Vale a primeira que servir:
1. Produto não pronto ou nunca vendido: **Semente**.
2. Produto pronto, base que já conhece, motivo real para janela curta e pouco tempo de produção: **Relâmpago** se a base está no e-mail, **Meteórico** se está no WhatsApp.
3. Produto pronto, provas reais, lista do tamanho da meta e tempo para produzir os três conteúdos: **Interno**.
4. Nada serve: não lance. Volte ao passo 1.

Tipos que as fontes citam e não têm receita aqui: Semi-interno e Externo (com parceiros e afiliados; o Externo só depois de um Interno) [1][2], Perpétuo (funil sempre aberto) [1][2], Passariano (segunda chance para quem se cadastrou e não comprou, de Luiz Passari; aparece em `fases/4_pos.md`) [1][2] e Desafio (pequenas tarefas por alguns dias, com a oferta como próximo passo) [5]. Para usar um deles, o método precisa ganhar uma receita antes.

### Passo 4. O formato de CPL
| Formato | Use quando | Custo de produção | Arquivo |
|---|---|---|---|
| **Aula ao vivo** | Uma pessoa só produz, a lista é quente, o produto dá para demonstrar | Baixo: um roteiro e uma transmissão | `cpl/aula-ao-vivo.md` |
| **Vídeos gravados** | Lista maior ou mais fria, que precisa dos três conteúdos completos, e há tempo ou equipe para gravar e editar | Alto: três vídeos, capas, cortes | `cpl/videos-gravados.md` |
| **Série curta** | Lista muito quente e canal diário (stories, e-mail, grupo). A mesma história em pedaços pequenos | Médio: muitas peças pequenas | `cpl/serie-curta.md` |

O formato não muda a história. Os três conteúdos podem ser e-mail, áudio, vídeo ou transmissão ao vivo [10]. O critério de escolha desta tabela é orientação desta pasta.

### Passo 5. Os canais
Orientação desta pasta:
- Escolha os canais onde a base já está. Não abra canal novo para um lançamento.
- Tenha pelo menos um canal em que o contato é seu (e-mail ou WhatsApp) e um de alcance (rede social).
- Cada canal a mais é mais peça para escrever. Conte as horas (passo 6).

Arquivos: `canais/instagram.md`, `canais/email.md`, `canais/whatsapp.md`, `canais/comunidade.md`.

### Passo 6. Cabe em uma pessoa?
Liste as peças do plano e as horas de cada uma (`PLANO.md`, seção 6). Compare com as horas que {{NOME}} confirmou. Se não cabe, corte nesta ordem: canais, formato de CPL (troque por aula ao vivo), número de peças por dia. Não corte o teste do checkout nem a página de vendas.

### Produto sempre à venda
Se a venda é contínua (`00_FONTES.md`), o lançamento não fecha o acesso. Ele abre e fecha uma condição: uma turma com data, um bônus com prazo ou uma condição de estreia. Todos os tipos funcionam assim. Ver `02_OFERTA.md`, seção 5.

## Checklist
- [ ] As seis perguntas têm resposta escrita no `PLANO.md`, seção 1.
- [ ] O tipo saiu da regra de decisão, e a regra usada está escrita.
- [ ] O formato de CPL e os canais cabem nas horas confirmadas.
- [ ] O motivo real do prazo está escrito.

## Erros comuns
- Escolher o tipo pelo que os outros fazem. Escolher o tipo errado para o momento é o erro mais comum de quem está começando [5].
- Fazer um Interno completo para uma lista pequena e sem produto pronto.
- Tratar o Semente como definitivo. Ele valida a primeira turma; o produto vem depois [5].
- Supor as horas disponíveis.

## Fontes
1. HeroSpark, "Tipos de Lançamento: conheça 8 estratégias": https://herospark.com/blog/tipos-de-lancamento/
2. Tray, "Tipos de lançamento: conheça os 8 principais": https://tray.com.br/escola/tipos-de-lancamento/
3. HeroSpark, "O que é CPL, PPL, PL e mais": https://herospark.com/blog/o-que-e-cpl/
4. systeme.io, resumo do Product Launch Formula: https://systeme.io/blog/product-launch-summary
5. HeroSpark, guia "Lançamento digital" (atualizado em 11/11/2026; lido cerca de 70% do texto): https://herospark.com/guias/lancamento-digital
6. Hotmart, "Como lançar um curso online": https://hotmart.com/pt-br/blog/como-lancar-curso-online
7. HeroSpark, "Raiz e Nutella": https://herospark.com/blog/raiz-e-nutella/
8. HeroSpark, "Lançamento Meteórico: o que é e como fazer?": https://herospark.com/blog/lancamento-meteorico
9. SendPulse, "Como fazer um lançamento meteórico?": https://sendpulse.com/br/blog/lancamento-meteorico
10. Shortform, resumo de *Launch* (lido só o trecho aberto): https://www.shortform.com/blog/launch-by-jeff-walker/
