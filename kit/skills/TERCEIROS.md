# Skills de terceiros (o kit não copia)

Estas skills são de outras pessoas e não vêm no kit. Instale cada uma pela fonte, que é quem mantém a versão certa. Antes de instalar qualquer skill, leia o SKILL.md: skill é instrução que o agente vai seguir.

Onde elas ficam depois de instaladas: `~/.agents/skills/<nome>/`. O instalador do kit liga essa pasta ao Claude Code (`~/.claude/skills`).

| Skill | Para que serve | Fonte (conferida no PC de origem em 26/11/2026) | Como instalar |
|---|---|---|---|
| distilly | monta o perfil do dono (prompt 1 do kit) | https://github.com/titanwings/distilly | `git clone https://github.com/titanwings/distilly ~/.agents/skills/distilly` (veja o INSTALL do repositório) |
| find-skills | procura e instala outras skills | https://github.com/vercel-labs/skills | `npx skills add vercel-labs/skills` (CLI `npx skills`, citada no próprio SKILL.md) |
| security-audit | revisão de segurança | https://github.com/cloudflare/security-audit-skill | `npx skills add cloudflare/security-audit-skill` |
| last30days | pesquisa do que saiu nos últimos 30 dias (Content Intelligence) | https://github.com/mvanhorn/last30days-skill | `npx skills add mvanhorn/last30days-skill` |
| search-first | pesquisar antes de programar | repositório `affaan-m/everything-claude-code`, pasta `.kiro/skills/search-first` | copie a pasta para `~/.agents/skills/search-first` |
| playwright-cli | navegador e testes (bot QA) | vem com o `playwright-cli` do Playwright | instale o `playwright-cli` pela documentação do Playwright; a fonte exata não foi conferida |
| ai-memory-* (6) | memória de longo prazo por projeto | vêm com o ai-memory | o instalador do ai-memory coloca as skills e o servidor MCP (`127.0.0.1:49374`) |
