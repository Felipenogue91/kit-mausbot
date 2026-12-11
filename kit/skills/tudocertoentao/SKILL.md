---
name: tudocertoentao
description: Confere a conversa atual em busca de pendências e propõe resolver a mais importante primeiro. Ative somente pelo comando /tudocertoentao no Claude Code ou no MausBot, ou $tudocertoentao no Codex.
disable-model-invocation: true
---

# Tudo certo então?

Confira a conversa do começo, usando o resumo ou o histórico da própria sessão se houve compactação. Responda no idioma e no tom da pessoa. Verifique o que der por leitura e espere a aprovação antes de resolver pendências.

## O que procurar

- Pedidos ou etapas pela metade e decisões que ficaram sem resposta.
- Trabalho local ainda sem salvar ou compartilhar, quando o fluxo do projeto pedir isso. Nos repositórios usados, confira `git status --short` e `git log --oneline @{u}..HEAD` se houver uma referência remota configurada.
- Testes que faltaram ou falharam, débitos técnicos e decisões importantes que ficaram sem registro.
- Rotinas, processos, sessões ou arquivos temporários que ficaram para trás. Confira entregas pendentes em outras sessões e resultados que ainda precisam ser validados.
- O que depende da pessoa, como acesso, pagamento, publicação ou outra aprovação.

## Como responder

Abra com o veredito em uma linha. Se estiver tudo em ordem, diga “Tudo certo”. Se houver pendências, mostre até três com consequência concreta e até três decisões que só a pessoa pode tomar, com o motivo de cada uma. Se houver melhorias menores, conte quantas são. Só registre em gerenciador de tarefas se o fluxo da pessoa já autorizar isso. Nesse caso, agrupe em uma tarefa com checklist e confirme a gravação antes de dizer que guardou.

Diga quantos passos relevantes ainda faltam, priorize a ação que resolve ou destrava mais e pergunte se pode começar por ela. Pare e espere. Depois de cada passo aprovado, confira o resultado e proponha o próximo.

## Exemplo

> Quase. Falta um passo antes de compartilhar a planilha.
>
> A cópia nova abriu, mas os totais ainda precisam ser conferidos antes do envio.
>
> Quer que eu compare os totais com a planilha original agora?
