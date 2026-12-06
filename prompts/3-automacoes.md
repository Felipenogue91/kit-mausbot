# Prompt 3: criar as automações

Antes: os bots do prompt 2 já existem. O instalador grava o `automacoes.yaml` com os seus dados em `~/.config/kit-mausbot/automacoes.yaml`.

Cole o texto abaixo no MausBot, na conversa com o bot padrão (o Chief of Staff).

---

```
Quero criar as minhas automações (rotinas) a partir do arquivo ~/.config/kit-mausbot/automacoes.yaml (no Windows: %USERPROFILE%\.config\kit-mausbot\automacoes.yaml).

1. Leia o arquivo inteiro. Se houver campo {{...}} sem trocar, pare e me diga qual.
2. Onde as instruções citam "<id do ...>" (a pasta de trabalho de um bot no MausBot), troque pelo id real daquele bot. Confira que a pasta existe antes de gravar; se o caminho for diferente no meu computador, use o certo e me avise.
3. Me mostre uma tabela: nome, bot, quando roda (no meu fuso), ligada ou pausada, e o que ela precisa (campo depende_de), marcando o que já existe no computador. Automação marcada como opcional só entra se o bot dela existir.
   As que vêm pausadas (boa noite, conferência de SEO e retomada da madrugada) são escolha minha: pergunte se quero ligar alguma.
4. Crie cada uma com as ferramentas do MausBot de criar rotina, com o bot, o horário (cron e fuso), a duração e o limite de tempo do arquivo. As instruções vão exatamente como estão no campo "instrucoes". A que tem ligada: false fica criada e pausada.
   Se não houver ferramenta para criar rotina, me entregue um bloco por rotina pronto para colar no app.
5. Antes de criar, mostre a lista e espere o meu ok ("pode criar todas" vale para todas).
6. No fim, para cada rotina, diga o próximo horário em que ela roda.
```
