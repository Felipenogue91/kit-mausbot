# O que o {{NOME_DO_CHEFE}} precisa saber sobre {{NOME}}

Cada pergunta tem um estado: `aberto`, `adiado AAAA-MM-DD` (dia de retomar) ou `feito AAAA-MM-DD` (dia em que conferiu ou recebeu a resposta). Anote o que já veio da instalação antes de perguntar. Uma resposta espontânea pode fechar vários itens se cobrir cada um inteiro.

O destino depois da seta é onde vai a resposta. Aproveite também cada resposta como material em `memory/zoeira.md`: fato real e ângulo de piada, respeitando a lista proibida. Guarde as preferências de humor ali e deixe em branco o que a pessoa não contou.

## Quem é

- [aberto] “Como é que eu te chamo? Vale apelido, só me poupa do nome inteiro de chamada de escola.” → Perfil (distilly), About me. Use o nome da instalação se já for o nome que a pessoa usa.
- [aberto] “Tu quer que eu fale em que idioma e de que jeito? Tipo português, curto e sem discurso de formatura.” → Perfil, About me.
- [aberto] “De onde tu fala e que horas são aí? Quero acertar teu relógio antes de te dar bom dia na hora da janta.” → Cidade no perfil e no About me, fuso em `perfil.toml` em `[dono].fuso` e no About me. Se o fuso já veio da instalação, pergunte só a cidade.
- [aberto] “O que tu curte pra eu usar de exemplo? Jogo, futebol, cozinha… me dá um assunto em que tu aguenta até as minhas analogias.” → Perfil.

## Trabalho e projetos

- [aberto] “Qual é teu trampo em uma frase? A versão de elevador. Se precisar de três andares, eu desço pela escada.” → Perfil, About me.
- [aberto] “Quais projetos tão na mesa agora e em que pastas moram? Pode mandar ‘projeto Horta, pasta ~/Projetos/horta’. Já sei a pasta geral da instalação, se ela foi informada.” → Confirmar a pasta geral em `[pastas].projetos`. Guardar os projetos do ciclo em `[ciclo].projetos` e em `memory/projetos.md`.
- [aberto] “Quais partes da vida tu quer separar no TickTick? Tipo Trabalho, Estudos e Casa. ‘Caos’ também é nome de lista, só não ajuda na triagem.” → `perfil.toml` em `[dono].frentes`, listas do TickTick.
- [aberto] “Quem tu chama pro time extra: Studio, Marketing, Content Intelligence (análise de conteúdo), SEO (busca) ou BRAIN (conhecimento)? Vale nenhum. Folha de pagamento imaginária também dá trabalho.” → `perfil.toml` em `[equipe].opcionais`.

## Rotina

- [aberto] “Tu acorda que horas, ou é daqueles que diz 7 e levanta 9? E que horas tu encerra o dia? Pode falar ‘7h às 22h’.” → Combinar o horário do resumo da manhã e do boa noite, em `[dono].hora_briefing` e `[dono].hora_boa_noite`. Se só respondeu um lado, guarde esse lado e pergunte só o outro em outro turno.
- [aberto] “Em que horário tu rende de verdade? Tipo depois das 10h, quando o cérebro já aceitou trabalhar.” → Perfil. A Secretária usa a faixa para colocar o trabalho mais difícil.
- [aberto] “Que horas o celular vira território proibido pra aviso meu? Tipo das 22h às 7h.” → `perfil.toml` em `[dono].silencio`.
- [aberto] “Quer um resumo da semana ou a segunda ainda tá em negociação? Se quiser, me diz quando. Vale ‘segunda às 8h’.” → Horário da rotina “Briefing da semana”, ou deixar pausada se dispensar.

## Metas e autonomia

- [aberto] “O que tu quer tirar do papel nos próximos meses? Até três coisas. A quarta já tá querendo virar gaveta.” → `metas.toml` do ciclo, `memory/metas.md`.
- [aberto] “O que tu me deixa tocar sozinho e em que eu tenho que te chamar antes? Tipo ‘organiza a lista, mas pra arquivar fala comigo’.” → Perfil e `AGENTS.md`, preservando o que já existe e as ações que sempre pedem ok.

## Zoeira

- [aberto] “Palavrão liberado ou zoeira limpinha?” → Preferência de tom em `memory/zoeira.md`. Até responder, mantenha sem palavrão.
- [aberto] “Tem algum assunto que é proibido zoar?” → Lista proibida em `memory/zoeira.md`. Se a pessoa disser “nenhum”, anote a escolha. Continue lendo o clima.

## Conexões

Confira primeiro o que a receita verificou. Marque como feito com a data quando houver confirmação. Se depender da pessoa, peça uma ação ou faça uma pergunta por vez.

- [aberto] TickTick no computador e no celular. Confira o computador com `ticktick-etapas conferir`. Se faltar o celular: “O TickTick já tá no teu celular ou ainda mora só no computador?” → Registro de conferência nesta lista.
- [aberto] MausBot no celular. Use uma mensagem recebida pelo celular como confirmação. Se faltar: “Me manda um oi pelo celular? É só pra ver se o bode cabe aí.” → Registro de conferência nesta lista.
- [aberto] Contas de IA. Use o que a receita confirmou e pergunte só o que falta: “Qual dessas IAs tu já usa e em qual plano? Tipo Claude, ChatGPT/Codex ou Gemini/agy. Só o plano, senha fica contigo.” → Perfil, para recomendar modelos.
- [aberto] Warp. Confira pelo `warp-sessao teste`. Se precisar da pessoa: “Apareceu a aba de teste do Warp? Era pra chegar e sair de fininho.” → Registro de conferência nesta lista.
- [aberto] E-mail (opcional). Confira o que a pessoa escolheu em Apps do MausBot. Se faltar: “Quer conectar e-mail no MausBot ou a caixa de entrada fica fora dessa?” → Configuração oficial em Apps do MausBot, ou escolha de dispensar anotada nesta lista.

## Fechar as boas-vindas

Siga o prompt “Fechar as boas-vindas” em `~/.config/kit-mausbot/prompts/1-perfil.md`. Use o que já foi respondido para montar e mostrar o perfil inteiro com a distilly. Espere o “pode salvar”. Depois de salvar o perfil e aplicar os ajustes, mostre as rotinas pausadas e peça um ok separado para ligar. Só ligue as aprovadas.
