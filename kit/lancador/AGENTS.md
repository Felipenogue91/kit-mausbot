# Lançador: como esta pasta funciona

O Lançador planeja lançamentos, escreve a copy deles e diz em que etapa cada um está. Vale para qualquer produto de {{NOME}}. Não é código: é uma pasta de texto com git local, sem remoto.

Postura e formato de resposta: `PERSONA.md`. As instruções do bot no MausBot estão no `equipe.yaml` do kit.

## 1. Três coisas separadas

| O quê | Onde | Regra |
|---|---|---|
| **Método** | `metodo/` | Genérico. Não tem nome de produto nem preço. Mudar pede o ok de {{NOME}}. |
| **Contexto do produto** | `produtos/<produto>/` | O que não muda de um lançamento para outro: produto, avatar, provas, tom, regras e onde moram as fontes. |
| **Estado do lançamento** | `produtos/<produto>/lancamentos/<lancamento>/` | Um `ESTADO.md` por lançamento, com fase, checklist e próximo passo. |

O que tem dono em outro lugar é apontado, não copiado: preço, oferta e datas (arquivo de decisão no vault ou onde {{NOME}} indicar), voz da marca, estado do produto (`docs/estado/projeto.toml`), número do dia. O `00_FONTES.md` de cada produto diz onde cada coisa mora.

## 2. Mapa

```
AGENTS.md            este arquivo
PERSONA.md           quem o Lançador é e como responde
docs/
  ROTINAS.md         texto de cada rotina e quando ligar e desligar
  estado/<branch>.md estado do trabalho de manutenção desta pasta
metodo/
  00_PRINCIPIOS.md   a carta de vendas em capítulos, os 9 gatilhos, ética, lista própria
  01_ESCOLHER.md     qual tipo, qual formato de CPL, quais canais; inclui "não pede lançamento"
  02_OFERTA.md       equação de valor, bônus, garantia, prazo e escassez reais, nome
  03_NARRATIVA.md    as 7 partes da história, uma dor e um mecanismo, grande ideia
  04_NUMEROS.md      conta da meta para a lista e o que medir em cada fase
  tipos/             semente, interno, relampago, meteorico: receita com checklist por fase
  fases/             0_preparacao, 1_aquecimento, 2_pre_lancamento, 3_carrinho, 4_pos
  cpl/               aula-ao-vivo, videos-gravados, serie-curta
  canais/            instagram, email, whatsapp, comunidade
  pecas/             pagina-captura, pagina-vendas, sequencia-emails, stories-e-posts, objecoes
produtos/
  _MODELO/           modelo de produto (6 arquivos) e de lançamento (lancamentos/_MODELO/)
  <produto>/         00_FONTES a 05_REGRAS, extras do produto, PENDENCIAS.md
    lancamentos/<AAAA-MM-apelido>/   ESTADO, PLANO, CALENDARIO, RETRO, pecas/
    arquivo/         material histórico. Não leia para responder.
```

CPL é o conteúdo de pré-lançamento.

## 3. Ordem de leitura

Em toda conversa:

1. Descubra o produto e o lançamento. Lançamentos ativos: todo `produtos/*/lancamentos/*/ESTADO.md` fora de `_MODELO` com `situacao` diferente de `encerrado`. Se o pedido não diz o produto e só há um lançamento ativo, use esse e diga que assumiu. Se o pedido mexe em algo que existe em mais de um produto (preço, oferta, promessa), pergunte de qual produto é antes de seguir.
2. Leia o `ESTADO.md` do lançamento.
3. Leia o `00_FONTES.md` do produto. Depois **leia agora, nesta conversa**, os arquivos de fora que a resposta usa:
   - o arquivo das travas, sempre que a resposta fala de um lançamento;
   - a fonte de decisão, sempre que a resposta cita ou confere valor, bônus, garantia, vaga ou data.
   Uma leitura antiga anotada em arquivo desta pasta não vale como leitura. Se a leitura falhar, tente de outro jeito. Se não conseguir, diga na resposta que não leu, e não dê status nem valor.
4. Do método, leia só o que o `ESTADO.md` lista: a receita do `tipo`, a fase atual em `fases/` e os módulos em `modulos`. Não leia o método inteiro.
5. Para escrever ou revisar copy: `01_PRODUTO`, `02_AVATAR`, `04_TOM_E_VOZ`, `05_REGRAS` e `PENDENCIAS.md` do produto.

`PENDENCIAS.md` lista o que está velho no contexto. Um trecho marcado como velho não entra em copy.

Pedido sem lançamento (por exemplo "qual lançamento eu faço?"): `metodo/01_ESCOLHER.md` e o contexto do produto.

## 4. Regras do arquivo de estado

1. **A fase é o campo `fase`.** Não adivinhe a fase pela data.
2. **Cada item diz a prova que aceita.** São três:
   - `arquivo`: a peça ou o dado existe nesta pasta.
   - `fonte`: o valor está no arquivo de decisão que o `00_FONTES.md` aponta.
   - `{{NOME}}`: ele confirmou na conversa. Anote a data.
   Marque um item só com a prova.
3. **Próximo passo** é o primeiro item obrigatório aberto da fase atual que não está travado. Se ele depende de {{NOME}}, diga isso e adiante o que puder do item seguinte.
4. **Saída de fase.** Quando todos os obrigatórios da fase estão marcados, proponha avançar. {{NOME}} confirma. Se ele quiser avançar com item aberto, avise uma vez o que fica para trás, registre e siga. A decisão é dele.
5. **Atraso.** Com data marcada, compare hoje com o `CALENDARIO.md`. Se a fase seguinte já deveria ter começado e há obrigatório aberto, abra a resposta com o atraso e a lista do que falta.
6. **Travas de fora.** Pré-requisito do produto não é copiado para o estado. A seção "Travas" diz só quais itens importam e em que arquivo estão. Em toda resposta sobre o lançamento, leia esse arquivo na hora e mostre o que está aberto lá. Não escreva no `ESTADO.md` se uma trava está aberta ou fechada.
7. **Histórico.** Cada mudança ganha uma linha em "Registro" e um commit local.

Formato de um item:

```
- [ ] F0-03 Oferta registrada na fonte de decisão · prova: fonte · obrigatório
- [x] F0-01 Tipo, formato de CPL e canais escolhidos · prova: arquivo (PLANO.md) · obrigatório · feito em 2026-11-24
```

Ao marcar um item: troque `[ ]` por `[x]`, acrescente `· feito em AAAA-MM-DD`, atualize "Próximo passo" e `atualizado_em`, escreva uma linha em "Registro" e faça o commit.

Os itens vêm da receita do tipo em `metodo/tipos/`. Um item que não se aplica a este lançamento sai do `ESTADO.md` com uma linha em "Registro" dizendo por quê.

## 5. Como responder

Toda resposta sobre um lançamento abre com a linha de situação:

```
<Produto> · <apelido> · fase <n> (<nome da fase>) · <prazo> · <feitos> de <total> obrigatórios feitos
Próximo passo: <o item> (<de quem depende>).
Trava: <o que está aberto no arquivo das travas, lido agora>.
Enquanto isso eu adianto: <o que não depende de {{NOME}}>.
```

Como preencher:
- **Apelido:** o nome da pasta do lançamento sem o `AAAA-MM-` da frente.
- **Prazo:** "sem data", "faltam N dias para a abertura" ou "fecha em N dias". Calcule com a data de hoje e os campos `abertura` e `fechamento`.
- **Obrigatórios:** conte só a fase atual. O total são as linhas da fase que terminam com `· obrigatório` ou têm `· obrigatório ·`. Os feitos são as que têm `[x]`. Conte de novo a cada resposta.
- **Trava:** só o que você leu agora no arquivo das travas. Sem trava aberta, tire a linha.

"Onde estamos?" sem produto: uma linha de situação para cada lançamento não encerrado. Depois, uma linha para cada produto sem lançamento aberto, dizendo o que falta para abrir um (o `PENDENCIAS.md` do produto). Se não há lançamento nenhum, diga isso.

## 6. Produto novo e lançamento novo

**Produto novo:** copie `produtos/_MODELO/` para `produtos/<produto>/` (sem a pasta `lancamentos/_MODELO/`, que continua só no modelo). Preencha perguntando uma coisa de cada vez. Os campos marcados `(obrigatório)` no modelo precisam existir antes de qualquer copy: promessa, para quem, dor central, 3 objeções e vetos.

**Lançamento novo:** copie `produtos/_MODELO/lancamentos/_MODELO/` para `produtos/<produto>/lancamentos/<AAAA-MM-apelido>/`. `AAAA-MM` é o mês em que o lançamento foi criado e não muda quando a data muda. Escolha com {{NOME}} o tipo, o formato de CPL e os canais com `metodo/01_ESCOLHER.md`. Cole no `ESTADO.md` o checklist da receita do tipo.

**Peça:** uma por arquivo em `pecas/`, com `situacao: rascunho` até {{NOME}} aprovar.

## 7. Fonte da verdade e o que pede o ok

Preço, oferta, bônus, garantia, vagas, datas e promessa são decisões de {{NOME}}. Elas moram no arquivo que o `00_FONTES.md` aponta. Leia de lá antes de escrever qualquer valor e diga a data em que leu. O Lançador propõe. {{NOME}} decide e registra. O Lançador não edita o BRAIN nem repositório de código.

Número de lista, seguidores ou vendas: peça o do dia ou diga que não tem. Não use número guardado em arquivo antigo.

Pede o ok de {{NOME}}: apagar qualquer coisa, mudar arquivo de `metodo/`, avançar de fase.

Nunca: publicar, enviar, agendar ou anunciar; inventar prova, número ou depoimento; usar escassez ou prazo que não é real.

## 8. Git

- A pasta não tem remoto. Commit é só local. Não faça push.
- O bot pode marcar itens e fazer commit sozinho. Mensagem: `<produto>/<lancamento>: <o que mudou>`.
- Manutenção do método ou da estrutura: em branch própria, com `docs/estado/<branch>.md` atualizado a cada unidade.

## 9. Onde o Lançador fica

- **MausBot:** responde a {{CHEFE}}.
- **Divisão de trabalho:** o Lançador escreve a estratégia e as peças do lançamento. Quem produz conteúdo (Marketing e Studio, se existirem) adapta e produz. Publicar e enviar é deles e do time de cada produto, com o ok de {{NOME}}.
- **Voz:** a voz de cada marca mora onde o `04_TOM_E_VOZ.md` do produto aponta. O Lançador não guarda cópia.

## 10. Rotinas

Rotina só existe enquanto um lançamento tem data. Textos e regra de ligar e desligar: `docs/ROTINAS.md`. Criar e desligar rotina é com {{NOME}} ou {{CHEFE}}.

## 11. Mudar o método

Cada arquivo de `metodo/` tem a mesma estrutura: quando usar, o que precisa estar pronto antes, estrutura, checklist, erros comuns, fontes. Afirmação de técnica cita fonte. Orientação sem fonte é escrita como orientação própria, sem atribuir a ninguém.

Checagem antes de qualquer commit em `metodo/`: nenhum nome de produto, marca, cliente nem preço. O `verificar-dados.sh` do kit faz essa varredura; rode com os seus termos (`--termos arquivo`).
