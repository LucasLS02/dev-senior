# Comentário e postagem

## Formato do comentário

Cada comentário tem exatamente estas três partes, nesta ordem, com o rótulo
antes do Problema:

```markdown
[médio] **Problema:** <o que está errado, em uma frase direta>

**Evidência:** <o trecho, a linha, o chamador ou a saída que prova o problema, com `arquivo:linha`>

**Impacto:** <o que quebra, em qual cenário, para quem>
```

| Achado | Rótulo | Em inglês |
|---|---|---|
| `confirmado`, severidade `crítico` | `[crítico]` | `[critical]` |
| `confirmado`, severidade `alto` | `[alto]` | `[high]` |
| `confirmado`, severidade `médio` | `[médio]` | `[medium]` |
| `confirmado`, severidade `baixo` | `[baixo]` | `[low]` |
| `plausível` aprovado como pergunta | `[pergunta]` | `[question]` |

Na pergunta, o Problema é a pergunta direta, terminada em `?`, e o Impacto diz
o que quebra se a resposta for a ruim. Em inglês, os rótulos das partes são
`Problem`, `Evidence` e `Impact`.

O local já vem da âncora inline. O comentário termina no Impacto: a correção é
decisão do autor da PR, e o campo `correção` do `findings.md` nunca é postado.

## JSON do review

Um único review com `event=COMMENT`, montado num arquivo temporário fora do
repositório:

```json
{
  "commit_id": "<headRefOid>",
  "event": "COMMENT",
  "body": "<N pontos encontrados, comentados nas linhas>",
  "comments": [
    {"path": "src/x.py", "line": 42, "side": "RIGHT", "body": "<comentário>"},
    {"path": "src/y.py", "start_line": 10, "line": 14, "side": "RIGHT", "start_side": "RIGHT", "body": "<comentário>"}
  ]
}
```

```bash
gh api repos/{owner}/{repo}/pulls/<N>/reviews --input <arquivo.json>
```
