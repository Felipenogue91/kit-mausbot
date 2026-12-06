# Prompt 4: conectar as suas contas e conferir tudo

Antes: rode o instalador e os prompts 1 a 3.

Cole o texto abaixo no MausBot, na conversa com o bot padrão. Ele confere o que está ligado e pede para você entrar nas contas. Senha você digita só na tela de login de cada serviço, nunca no chat.

Uma conta por programa basta. Várias contas do mesmo programa, com rodízio de cota, não fazem parte do kit (veja `docs/COMO-FUNCIONA.md`, seção 9).

---

```
Quero conectar as minhas contas e conferir se o kit está funcionando. Vá item por item, me dizendo o que fazer quando depender de mim. Não peça senha nem token no chat: login é sempre na tela do próprio serviço.

1. TickTick
   a) Confira se você tem as ferramentas do MCP ticktick. Se não tiver ou pedir login: no Claude Code, /mcp → ticktick → autorizar; no Codex, `codex mcp login ticktick`. Espere eu fazer e confira de novo.
   b) Liste as minhas listas do TickTick. Proponha o papel de cada uma: inbox, uma lista por frente do meu perfil, "Débito técnico", "⏳ Aguardando", "💡 Ideias", "🗄 Algum dia" e "🤖 Em andamento". Se faltar alguma, pergunte se pode criar.
   c) Com o meu ok, grave ~/.config/kit-mausbot/ticktick-listas.json neste formato (é o que a Secretária e o ciclo diário leem):
      {"em_andamento": {"nome": "🤖 Em andamento", "id": "<id>"},
       "listas": [{"nome": "<nome>", "id": "<id>", "papel": "inbox|frente|debito|aguardando|destino", "descricao": "<o que vai nela, em poucas palavras>", "candidata_hoje": true|false}],
       "projeto_lista": {"<pasta do projeto>": "<nome da lista>"},
       "lista_padrao_ciclo": "Débito técnico"}
      O Inbox tem id que começa com "inbox". Aguardando, Ideias e Algum dia têm candidata_hoje false.
   d) Para as etapas das sessões no TickTick (ticktick-etapas), o programa precisa de um token próprio da API aberta do TickTick (developer.ticktick.com), guardado em ~/.config/ticktick-etapas/token (só o token, uma linha, permissão só para mim). Me explique como gerar e onde colar; eu mesmo colo o token no arquivo. Depois rode `ticktick-etapas conferir` e me diga se funcionou.
2. E-mail e agenda: veja quais conectores do MausBot eu tenho (Gmail, Outlook, Google Agenda...). Para cada um que eu quiser, me diga como conectar no app e confira depois com uma leitura simples (ex.: os 3 e-mails mais recentes, só o assunto).
3. MCPs dos terminais: rode `mcp-sync --check` e me mostre o resultado. Se estiver fora de sincronia, me pergunte se pode rodar `mcp-sync`.
4. Timers do computador: rode `kit-status` e me mostre o que está agendado (medição das 06:15 e passada do MausBot a cada 3 minutos).
5. Warp: se eu uso o Warp, rode `warp-sessao teste` (abre duas tarefas de mentira, não gasta sessão) e me pergunte se as abas apareceram. Se eu não uso, pule.
6. Ciclo diário: rode `ciclo-diario --agora` e me mostre a primeira parte do briefing.md que ele gravar.
7. No fim, uma tabela: item, ok ou falta, e o que falta fazer.
```
