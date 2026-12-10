# Gráficos

Você **não desenha** gráfico. Escreve os dados num JSON e o build gera um SVG com as cores do tema, números em pt-BR e texto ≥ 24px.

## Como usar (3 passos)

1. Crie `<deck>/charts/<nome>.json` (exemplos abaixo; ou `python scripts/make_chart.py --example bar|hbar|line|donut`).
2. No slide, coloque `{{chart:<nome>}}` dentro de um `.chart-card` (template pronto em `catalog-deck/grafico-*`).
3. `python scripts/build_deck.py <deck>` e olhe o PNG. Erros de legibilidade aparecem como mensagem (ex.: "máximo 8 itens").

```html
<div class="chart-split anim" style="--i:1">
  <div class="chart-card"><p class="chart-title">Receita anual (R$ milhões)</p>{{chart:receita}}</div>
  <div class="insights"> ...3 blocos .insight com a conclusão... </div>
</div>
```

## Qual tipo escolher

| Pergunta que o gráfico responde | Tipo | Limite |
|---|---|---|
| Como mudou ao longo do tempo (poucos períodos)? | `bar` (colunas) | ≤ 8 categorias |
| Como mudou ao longo do tempo (muitos pontos/tendência)? | `line` | ≤ 12 pontos, ≤ 3 séries |
| Qual categoria é maior/menor? Ranking | `hbar` (barras horizontais) | ≤ 10 barras |
| Qual a participação de cada parte no total? | `donut` (rosca) | ≤ 6 fatias, 1 série |
| Preciso comparar 2–3 séries lado a lado | `bar` com 2–3 séries | ≤ 5 categorias |
| Mostrar composição acumulada | `bar` com `"stacked": true` | ≤ 3 séries |
| Só 1 ou 2 números | **não use gráfico**: use KPI (`numeros`) | — |

## Campos do JSON

Comuns: `type`, `labels` (lista de textos), `series` (lista de `{"name": "...", "values": [...]}`), `width`, `height`.
Formatação: `prefix` (`"R$ "`), `suffix` (`" mi"`, `"%"`), `unit` (atalho de sufixo), `decimals`, `compact` (`true` → 1,2 mi / 3,5 mil).
Visual: `highlight` (índice de uma coluna/barra/ponto para destacar em `--accent`; fica em 0, 1, 2...), `on` (`"dark"` para fundo `bg-navy`),
`value_labels` (`true`/`false`).

Específicos: `bar` → `stacked` · `hbar` → `sort` (padrão `true`, ordena do maior para o menor) · `line` → `fill`, `zero` (`false` = eixo não parte do zero) ·
`donut` → `center` (`{"value": "100%", "label": "da carteira"}`), `show` (`"percent"` padrão, ou `"value"`).

Valores precisam ser números ≥ 0. Todos os `values` têm o mesmo tamanho de `labels`.

## Exemplos

```json
{ "type": "bar", "labels": ["2022","2023","2024","2025"], "series": [{"name":"Receita","values":[12.4,18.9,25.3,31.8]}],
  "decimals": 1, "highlight": 3, "height": 440 }
```
```json
{ "type": "hbar", "labels": ["Indústria","Comércio","Serviços"], "series": [{"name":"Projetos","values":[42,31,15]}], "highlight": 0, "width": 960 }
```
```json
{ "type": "line", "labels": ["Jan","Fev","Mar","Abr"], "series": [{"name":"Leads","values":[120,150,148,190]}], "highlight": 3, "height": 440 }
```
```json
{ "type": "donut", "labels": ["Residencial","Comercial","Rural"], "series": [{"name":"Mix","values":[55,30,15]}],
  "center": {"value":"100%","label":"da carteira"}, "height": 440 }
```
Duas séries (colunas lado a lado): `"series": [{"name":"2024","values":[...]}, {"name":"2025","values":[...]}]` (aparece legenda automática).

## Tamanhos que cabem

- Em `.chart-card` com título: **height ≤ 440–480** e **width ≤ 1000** (ao lado de `.insights`) ou ≤ 1500 (card de largura total).
- Em fundo escuro (`bg-navy`): `"on": "dark"` e use `.chart-card.chart-card-dark`.
- O gráfico encolhe se o card for menor (`max-width: 100%`), mas o texto continua ≥ 24px só se o SVG não for reduzido: mantenha `width` ≤ largura útil do card.

## Regras de conteúdo

- **Dado real ou nada.** Não invente números para "ilustrar". Sem dado, deixe `[dado a confirmar]` e avise a pessoa.
- Título do slide = conclusão (afirmação). Título do gráfico = o que é medido + unidade. Fonte e período em 24px `--muted`.
- Destaque uma coisa (`highlight`). Uma mensagem por gráfico, um gráfico por slide.
- Valores muito diferentes (ex.: 3 e 3.000.000) não cabem juntos: use escala compacta (`compact`) ou separe em dois gráficos.
- Percentuais que devem somar 100%: confira antes de montar a rosca.

## Se algo sair errado

| Mensagem/sintoma | Correção |
|---|---|
| `gráfico bar: 11 itens; máximo 8` | agrupe em "Outros" ou use `hbar` |
| `AVISO rótulo ... não cabe` | `compact: true`, encurte o rótulo ou use `hbar` |
| gráfico cortado no card | reduza `height` (≤ 440) ou `width` |
| texto do gráfico pequeno no slide | o SVG foi reduzido: diminua `width` até caber sem encolher |
| sem destaque aparecendo | `highlight` é o índice (0 = primeiro); em várias séries não há destaque |
