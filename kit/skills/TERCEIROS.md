# Skills de terceiros

Instale estas skills da fonte indicada. Leia o `SKILL.md` antes de instalar, pois ele contém instruções que o agente vai seguir. Use `~/.agents/skills/<nome>/` como pasta compartilhada quando a instalação da fonte permitir. As versões abaixo registram a conferência de 11/12/2026.

| Skill | Para que serve | Fonte e instalação | Versão conferida |
|---|---|---|---|
| distilly | Monta o perfil nas boas-vindas. | Clone `https://github.com/titanwings/distilly` em `~/.agents/skills/distilly`. Veja o [guia da fonte](https://github.com/titanwings/distilly/blob/dot-skill/INSTALL_EN.md). | 1.0.0 no cabeçalho da skill. |
| find-skills | Encontra outras skills. | `npx skills add vercel-labs/skills --skill find-skills`. [Fonte](https://github.com/vercel-labs/skills/tree/main/skills/find-skills) | Sem versão no cabeçalho. A fonte coincide com o registro de instalação. |
| security-audit | Ajuda em revisões de segurança. | `npx skills add cloudflare/security-audit-skill`. [Fonte](https://github.com/cloudflare/security-audit-skill) | Sem versão no cabeçalho. A fonte coincide com o registro de instalação. |
| last30days | Pesquisa publicações dos últimos 30 dias. | `npx skills add mvanhorn/last30days-skill`. [Fonte](https://github.com/mvanhorn/last30days-skill) | 4.5.0 no cabeçalho, revisão `5354e7791ed5d617330b79944cdfdf43a449245d` no registro de instalação. |
| search-first | Ajuda a pesquisar soluções antes de programar. | Copie a pasta [`skills/search-first`](https://github.com/affaan-m/ECC/tree/main/skills/search-first) do repositório ECC para `~/.agents/skills/search-first`. | Sem versão no cabeçalho. |
| playwright-cli | Navegador e testes. | Instale `@playwright/cli` pela [fonte](https://github.com/microsoft/playwright-cli#installing-skills) e use `playwright-cli install --skills=agents --global` para a skill. | 0.1.25 na CLI conferida. A skill não declara versão própria. |
| ai-memory-* | Memória de longo prazo por projeto. | O `ai-memory setup` da [distribuição oficial](https://github.com/akitaonrails/ai-memory#quick-start) integra as skills ao instalar a memória. | As skills acompanham a versão instalada do ai-memory. A versão local ficou sem confirmação. |
