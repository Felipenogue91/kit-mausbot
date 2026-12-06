# Prompt 2: criar os bots

Antes: rode o instalador (veja o LEIA-ME.md). Ele grava o `equipe.yaml` já com os seus dados em `~/.config/kit-mausbot/equipe.yaml`.

Cole o texto abaixo no MausBot, na conversa com o bot padrão.

---

```
Quero criar a minha equipe de bots a partir do arquivo ~/.config/kit-mausbot/equipe.yaml (no Windows: %USERPROFILE%\.config\kit-mausbot\equipe.yaml).

1. Leia o arquivo inteiro. Se ainda houver algum campo {{...}} sem trocar, pare e me diga qual: o instalador precisa rodar de novo com o perfil.toml preenchido.
2. Me mostre uma tabela: nome do bot, para que serve, se é obrigatório ou opcional, modelo. Pergunte quais opcionais eu quero (o campo opcionais do meu perfil já diz o que escolhi; confirme).
3. Você (o bot padrão) é o Chief of Staff: em vez de criar outro, atualize as suas próprias instruções, o seu modelo (Sonnet 5.5 alto, para conversar) e os seus MCPs com os dados do primeiro bot da lista e mude o seu nome para o dele, se eu concordar.
4. Para cada bot que entra, crie com as ferramentas do MausBot de criar bot, usando exatamente os campos do arquivo: nome, título, descrição, modelo (motor, modelo, esforço), modo de aprovação, aprovação automática (campo aprovar_sozinho), cor, pasta de trabalho, seção, se é chefe e os MCPs (campo mcps). As instruções vão como estão no campo "instrucoes", sem resumir nem reescrever.
   MCPs: ligue no bot só os da lista dele. O ai-memory entra só se estiver instalado; um MCP que não existe no meu computador fica de fora, e você me diz qual.
   Se o MausBot não aceitar algum campo (por exemplo, um modelo que não existe na minha conta), use o mais próximo, me diga qual trocou e por quê.
   Se não houver ferramenta para criar bot, me entregue um bloco por bot com os campos, pronto para eu colar no app.
5. Antes de criar cada bot, me mostre o nome e a primeira linha das instruções e espere o meu ok. Pode pedir um ok único para todos, se eu disser "pode criar todos".
6. No fim, liste os bots criados e, para cada um, o campo "precisa" do arquivo, marcando o que já está pronto no computador (confira os arquivos) e o que falta.
```
