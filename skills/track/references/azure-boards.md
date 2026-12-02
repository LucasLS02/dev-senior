# Azure Boards

Fonte: https://learn.microsoft.com/en-us/cli/azure/boards/work-item?view=azure-cli-latest.
`az boards work-item create`, `show`, `update` e `relation` existem na extensão
Azure DevOps. Busca completa por marcador, paginação, comentários e edição
delimitada foram verificados no projeto PropayDevOps/Connect em 2026-12-01 (tabela abaixo).
Em outro projeto, verifique de novo antes de publicar.

## Verificado em 2026-12-01 (PropayDevOps/Connect, `az` 2.94.0, extensão `azure-devops` 1.0.9; leitura, e escrita no item descartável 4363)

| Capacidade | Como | Resultado |
| --- | --- | --- |
| Busca por marcador | `az boards query --wiql "... [System.Description] CONTAINS '<marcador>'"` | Busca de **texto completo**, não substring: `eak-gla` não acha `break-glass`, e o hífen separa termos (`break` devolve os mesmos itens). Busque o marcador inteiro e confira a string exata no cliente. Resultado vazio sai como saída vazia, não `[]`. |
| Comentários | `az devops invoke --area wit --resource comments --route-parameters project=<p> workItemId=<id> --api-version 7.1-preview --query-parameters '$top=<n>' continuationToken=<t>` | Lê e pagina. `--api-version` com `.N` (ex.: `7.1-preview.4`) quebra o `az`. O texto vem em `html`. |
| Comentar | `az boards work-item update --id <id> --discussion "<texto>"` | Verificado com escrita (item 4363, 2026-12-01): o texto volta igual na leitura de comentários. |
| Edição delimitada | `System.Description` é HTML (`multilineFieldsFormat` = `html`); `az boards work-item update --description` troca o campo inteiro, então o trecho é emendado no cliente sobre o `GET` | Verificado com escrita (item 4363, 2026-12-01). O sanitizador **apaga comentário HTML**: `<!-- fluxo:inicio … -->` some. Delimitador em texto visível sobrevive: `<p>[fluxo:inicio <marcador>]</p>` … `<p>[fluxo:fim <marcador>]</p>`. O sanitizador também normaliza espaço (acrescenta um espaço antes de `</p>` e `</li>`): calcule o hash só sobre o texto relido, nunca sobre o enviado. |
| Busca depois de escrever | a mesma WIQL `CONTAINS` | O índice de texto completo atrasa: logo após a escrita a busca volta vazia, e minutos depois acha o item. Busca vazia logo após criar não prova ausência. A busca também acha item `Removed`; filtre por `[System.State] <> 'Removed'` quando for o caso. |
| Saída `tsv` | `-o tsv` | Escapa HTML (`&lt;p&gt;`); leia descrição com `-o json`. |
| Campos de tempo (Task, processo Agile) | `az boards work-item update --id <id> --fields "Microsoft.VSTS.Scheduling.OriginalEstimate=<h>" "Microsoft.VSTS.Scheduling.RemainingWork=<h>" "Microsoft.VSTS.Scheduling.CompletedWork=<h>" "Microsoft.VSTS.Scheduling.StartDate=<AAAA-MM-DD>T12:00:00-03:00" "Microsoft.VSTS.Scheduling.FinishDate=<AAAA-MM-DD>T12:00:00-03:00" "Microsoft.VSTS.Common.Activity=<valor>"` | Verificado com escrita (item 4363, 2026-12-01). Horas voltam como número. Data sem hora vira meia-noite UTC e aparece como o dia anterior no Brasil: grave ao meio-dia local. `Activity` aceita `Deployment`, `Design`, `Development`, `Documentation`, `Requirements`, `Testing`. A User Story tem `StartDate` e `FinishDate`, mas não tem estimativa em horas nem `TargetDate`. |
| Tag do fluxo | `--fields "System.Tags=<tags atuais>; fluxo-estimado"` | Verificado com escrita (item 4363, 2026-12-01). O campo troca a lista inteira: releia e reenvie as tags atuais (ex.: `Blocked`). A busca por tag é exata, ao contrário da descrição. |
| Histórico da classe | `az boards query --wiql "SELECT [System.Id],[System.Title],[Microsoft.VSTS.Scheduling.OriginalEstimate],[Microsoft.VSTS.Scheduling.CompletedWork] FROM WorkItems WHERE [System.TeamProject]='<projeto>' AND [System.WorkItemType]='Task' AND [System.State]='Closed' AND [System.Tags] CONTAINS 'fluxo-estimado' AND [Microsoft.VSTS.Common.Activity]='<valor>' AND [Microsoft.VSTS.Scheduling.OriginalEstimate] > 0 AND [Microsoft.VSTS.Scheduling.CompletedWork] > 0" -o json` | Lido em 2026-12-01: sem itens ainda. Não use `[System.Description] CONTAINS 'fluxo'`: é texto completo e acha a palavra comum (achou o item 1724, de fora do fluxo). Filtre o prefixo do título no cliente. |
| Sprint atual | `az boards iteration team list --team <time> --timeframe current -o json` | `attributes.finishDate` dá o `sprint_end`. |
