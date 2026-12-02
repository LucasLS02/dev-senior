# Estimativa de tempo

Só se aplica quando a seção de acompanhamento tem a linha `Estimativa`, com as
horas por dia. Os campos de cada ferramenta ficam na referência dela. O agente
propõe e o humano decide: o valor gravado é sempre o aceito.

## Classe da tarefa

Classe = `Activity` + prefixo do título (`[Backend]`, `[QA]`, …). Todo item
estimado pelo fluxo recebe a tag `fluxo-estimado`, somada às tags que já tem. O
histórico da classe é formado só pelos itens fechados com essa tag, a mesma
`Activity`, estimativa e realizado maiores que zero; no cliente, mantenha o mesmo
prefixo e exclua o próprio item. Dados anteriores ao fluxo não entram.

## Propor (na criação)

Rode uma estimativa por item que recebe horas. Quando a spec vira story com
tasks por onda ou bloco, cada task é estimada só com as tarefas da spec que ela
cobre; a story não recebe horas. Um item do fluxo já existente sem estimativa
recebe a proposta na próxima sincronização.

1. Para cada tarefa da spec, estime em horas de pessoa (incluindo o tempo com o
   agente) o otimista `o`, o mais provável `m` e o pessimista `p`. Justifique com
   os sinais da spec: ACs cobertos, arquivos, interfaces, dependência externa e
   reuso decidido.
2. Monte o JSON `tasks` (id, o, m, p), `hours_per_day`, `start`, `sprint_end`
   (fim da sprint atual) e `history` (`original` e `completed` de cada item da
   classe) e rode `check_track.py estimate <json>`. `start` é o próximo dia útil
   ou o informado; para um item que depende de outro, é o
   dia útil seguinte ao fim dele, para as barras do Gantt não se sobreporem.
3. Mostre no plano: tabela por tarefa, esperado ± desvio, `basis`, faixa
   `class_completed` quando houver, `original_estimate`, datas e o aviso quando
   `exceeds_sprint`. Nesse caso, proponha dividir a tarefa ou mudar de sprint.
4. Na criação confirmada, grave a estimativa original, o restante igual a ela,
   as datas de início e fim, a `Activity` e a tag. Uma story criada pelo fluxo recebe o
   menor início e o maior fim das suas tasks.
5. O comentário de início traz `Estimativa: proposta <X> h · aceita <Y> h`.

## Acompanhar

- Em impedimento ou decisão, pergunte se o restante e a data de fim mudaram.
- Item ativo com data de fim no passado entra no plano como alerta de atraso.

## Entregar

Pergunte ao humano as horas realizadas; nunca copie nem infira a estimativa.
Sem resposta, não grave o esforço e deixe pendente no log. Grave o realizado,
zere o restante e inclua `Esforço: estimado <X> h · realizado <Y> h` no
comentário de entrega.
