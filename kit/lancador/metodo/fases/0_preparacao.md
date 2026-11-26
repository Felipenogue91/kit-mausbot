# Fase 0: preparação

Tudo o que precisa existir antes de a primeira pessoa ser convidada.

## Quando usar
- Do momento em que o lançamento é criado até o começo do aquecimento.
- Enquanto o lançamento está "sem data". A fase 0 não tem prazo: ela dura até os obrigatórios fecharem.

## O que precisa estar pronto antes
- O contexto do produto (`00_FONTES.md` a `05_REGRAS.md`), com os campos obrigatórios.
- As travas do produto, lidas na hora no arquivo que o `ESTADO.md` aponta.

## Estrutura

### O que a fase entrega
O guia de referência reserva os cinco primeiros dias para isto: definir a oferta, escrever a promessa central, montar a página de vendas e o checkout e preparar a captação [1]. Nesta pasta a fase entrega sete coisas. A ordem é orientação própria: cada passo depende do anterior.

| # | Entrega | Como fazer | Quem decide |
|---|---|---|---|
| 1 | Tipo, formato de CPL e canais | `01_ESCOLHER.md` | {{NOME}}, com a recomendação do Lançador |
| 2 | Oferta | `02_OFERTA.md`. O Lançador propõe | {{NOME}} decide e registra na fonte de decisão |
| 3 | Checkout testado | Uma compra real, do pagamento até o acesso liberado | {{NOME}} confirma |
| 4 | Narrativa | `03_NARRATIVA.md` | {{NOME}} aprova |
| 5 | Provas | `03_PROVAS.md` do produto, com permissão de uso | {{NOME}} confirma as permissões |
| 6 | Meta e conta da lista | `04_NUMEROS.md` | {{NOME}} diz a meta |
| 7 | Datas e calendário | Abertura e fechamento na fonte de decisão. Depois o `CALENDARIO.md`, de trás para frente | {{NOME}} |

### Por que o checkout vem antes da data
Orientação desta pasta: não se manda gente para um pagamento que pode não liberar o acesso. O teste é uma compra real, de ponta a ponta, sem ajuda manual. Enquanto esse teste não passa, o lançamento fica "sem data". Se o produto tem uma trava registrada no `projeto.toml`, ela aparece na seção "Travas" do `ESTADO.md` e é lida na hora.

### O que dá para adiantar sem data
Enquanto a data não existe, o Lançador adianta o que não depende dela:
- A proposta de oferta, para {{NOME}} decidir.
- A narrativa e a grande ideia.
- O rascunho da página de captura e da página de vendas, com os valores marcados como "ler da fonte".
- A lista de provas a colher e o roteiro das perguntas.
- A conta da lista, com o número do dia.

O que não se adianta: qualquer peça com data, prazo ou valor que ainda não está na fonte.

### Marcar a data
A data só é marcada quando:
1. O checkout passou no teste.
2. A oferta está na fonte de decisão.
3. A conta das horas fecha (`04_NUMEROS.md`, seção 4).
4. {{NOME}} está disponível todos os dias da janela.

Com a data registrada, o campo `situacao` passa a `com data` e a rotina diária pode ser ligada (`docs/ROTINAS.md` na raiz da pasta).

## Checklist
Os itens da fase vêm da receita do tipo. Antes de propor a saída da fase, confira:
- [ ] Todo valor que aparece no `PLANO.md` foi lido da fonte, com a data da leitura.
- [ ] O motivo real do prazo está escrito em uma frase.
- [ ] A lista de hoje tem data de medição.
- [ ] Nenhuma trava do produto está aberta.
- [ ] As horas por semana foram ditas por {{NOME}}, e não supostas.
- [ ] O `CALENDARIO.md` não tem dia com mais peças do que as horas permitem.

## Erros comuns
- Marcar a data antes de testar o checkout.
- Escrever peça com valor que ainda não foi decidido.
- Copiar para o `ESTADO.md` o status de uma trava, em vez de ler na hora.
- Tratar a fase 0 como burocracia e sair dela com obrigatório aberto sem registrar.
- Começar o aquecimento sem ter para onde mandar as pessoas (a página de captura).

## Fontes
1. HeroSpark, guia "Lançamento digital" (atualizado em 11/11/2026; lido cerca de 70% do texto): https://herospark.com/guias/lancamento-digital
