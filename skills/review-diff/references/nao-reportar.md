# O que não reportar

Aplicado pelo verificador, nunca pela lente: a lente propõe o candidato e o
verificador o `refuta` citando na `evidência` o `arquivo:linha` que o enquadra
num item abaixo. Sem essa linha, o item não vale. As regras do repositório
podem acrescentar itens; nunca removem.

| Não é achado | A linha que precisa ser citada |
|---|---|
| O que o linter ou o type-checker do repositório já pega | A configuração que liga a regra (`ruff`, `eslint`, `mypy`, `tsc`…) e o ponto da CI ou do hook que a roda |
| Regra silenciada no código com justificativa | O `noqa`, `eslint-disable`, `type: ignore` ou `# nosec` com o motivo ao lado. Silenciamento sem motivo continua achado |
| Decisão intencional documentada | O ADR, o `AGENTS.md`, a spec, o card ou o comentário no código que diz que é assim e por quê |
