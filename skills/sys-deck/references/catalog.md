# Catálogo de slides (qual template usar)

**Não invente layout.** Escolha o tipo de conteúdo na tabela, copie o arquivo indicado para `<deck>/slides/`, renomeie (arquivo e `id` do
`<section>` iguais) e troque só o conteúdo. Todos os templates já passam no lint.

Dois decks de exemplo prontos para copiar e rodar (`python scripts/build_deck.py assets/<deck>` para ver):
- `assets/catalog-deck/`: 19 slides genéricos (agenda, números, gráficos, comparação, tabela, planos...). Os números são **fictícios**.
- `assets/example-deck/`: 7 slides de portfólio (quem somos, serviços, projetos com fotos, cases, etapas, contato).

Em `catalog-deck/` copie também `charts/*.json` (dados dos gráficos) e `img/` (ou gere com `make_image.py --kit`).

## Tabela de decisão

| O conteúdo é... | Template (arquivo em `slides/`) | Limites | Não use quando |
|---|---|---|---|
| Abertura do deck | `catalog-deck/capa` | título ≤ 2 linhas | — |
| Roteiro com 4 a 6 seções | `catalog-deck/agenda` | 4–6 itens | menos de 4 seções |
| Mudança de assunto (3+ seções) | `catalog-deck/divisoria` | título 1–2 linhas | deck curto |
| Uma tese, dado único ou citação | `catalog-deck/frase` | ≤ 25 palavras, destaque em `<b>` | mais de uma ideia |
| 3 ou 4 números-chave | `catalog-deck/numeros` | 3 cards (4 no máx.), cada um com ícone | números sem fonte |
| 3 pilares/serviços/benefícios | `catalog-deck/pilares` | 3 cards (4 no máx.) | itens que são sequência (use etapas) |
| 5 a 8 serviços/capacidades | `example-deck/servicos` | ≤ 8 itens, todos com ícone | só 3 itens (use pilares) |
| Evolução no tempo (colunas) | `catalog-deck/grafico-barras` | ≤ 8 categorias, 1 destaque | mais de 8 pontos (use linha) |
| Tendência (linha) | `catalog-deck/grafico-linha` | ≤ 12 pontos, ≤ 3 séries | poucos pontos (use colunas) |
| Parte de um todo | `catalog-deck/grafico-rosca` | ≤ 6 fatias, somam 100% | comparar valores próximos |
| Ranking / comparar categorias | `catalog-deck/grafico-ranking` | ≤ 10 barras, ordenado | série temporal |
| Antes × depois, nós × mercado, problema × solução | `catalog-deck/comparacao` | 2 colunas, 3–4 itens cada | mais de 2 lados |
| Vários indicadores com meta | `catalog-deck/tabela` | ≤ 6 linhas × 5 colunas | texto longo nas células |
| Cronograma com datas | `catalog-deck/linha-do-tempo` | 4–5 marcos | passos sem data (use etapas) |
| Processo em passos + chamada | `catalog-deck/etapas` | 5 passos + CTA | mais de 5 passos |
| Abordagem/descrição com imagem | `catalog-deck/imagem-texto` | 1 imagem, 1 lead, ≤ 4 tags | imagem sem relação |
| Time responsável | `catalog-deck/equipe` | 4 pessoas por slide | nomes não informados |
| Opções de proposta/preço | `catalog-deck/planos` | 3 planos, 1 recomendado | preço não informado |
| Clientes/parceiros | `catalog-deck/clientes` | 8 células, só autorizados | sem autorização |
| Quem somos (texto + 4 números) | `example-deck/sobre` | 4 números reais | números sem fonte |
| Fotos de projetos | `example-deck/projetos` | 4 fotos 16:9 | sem fotos reais |
| Casos com indicadores | `example-deck/case` | 2 casos por slide | caso sem autorização |
| Fecho/contato | `catalog-deck/contato` (ou `example-deck/contato`) | 4 contatos + endereço | — |

Ordem típica: capa → (agenda) → contexto (frase/comparação) → dados (números/gráficos) → proposta (pilares/etapas) → prova → plano
(linha do tempo) → investimento (planos/tabela) → fecho.

## Anatomia que todo slide de conteúdo segue

```html
<section id="ID" class="bg-light pad-foot">          <!-- bg-light | bg-white | bg-navy ; pad-foot quando há rodapé -->
  <div class="head anim" style="--i:0"><p class="eyebrow">CATEGORIA</p><h2 class="title">Título como afirmação</h2></div>
  ...conteúdo do template...
  <div class="footer"><p class="wordmark">MARCA</p><p class="footer-txt">site.com.br · {{n}}</p></div>
</section>
```
- Capa, divisória e fecho não têm rodapé nem `pad-foot`.
- Cada filho com `class="anim" style="--i:N"` entra em sequência (N = 0, 1, 2...).

## Componentes da biblioteca genérica (todas as classes só usam variáveis do tema)

| Bloco | Classes principais |
|---|---|
| Grade e cartão | `.cols .cols-2/-3/-4` · `.card` (`.card-b`, `.card-t`) · `.fill` (ocupa a altura) · `.tag` `.tags` · `.callout` |
| Gráfico | `.chart-card` (`.chart-title`) · `.chart-split` + `.insights` > `.insight` (`.insight-ico`, `.insight-num`, `.insight-cap`) · `.chart-card-dark` |
| KPIs | `.kpi-row` (`--cols:N`) > `.kpi-card` (`.ico-box`, `.kpi-big`, `.kpi-label`, `.kpi-note` ou `.kpi-delta`) · `.kpi-xl` |
| Agenda | `.agenda` > `.ag` (`.ag-n`, `.ag-t`) |
| Divisória | `.divider` (`.div-num`, `.div-title`, `.div-sub`) com `<img class="bleed">` |
| Frase | `.statement` (`.st-text` com `<b>`, `.st-by`) |
| Comparação | `.compare` > `.cmp` / `.cmp.cmp-hi` (`.cmp-head`, `.cmp-t`, `.cmp-list` > `.cmp-i` > `.cmp-ico`) |
| Tabela | `table.tbl` (`th`, `td`, `.num`, `tr.tbl-hi`) |
| Linha do tempo | `.timeline` > `.tl-item` (`.tl-when`, `.tl-track` > `.tl-dot` + `.tl-line`, `.tl-t`) |
| Imagem + texto | `.media-split` (`.media-split-r` inverte) > `.media-img` + `.media-txt` |
| Equipe | `.cols.cols-4.fill` > `.person` (`.person-av`, `.person-b` > `.person-name`, `.person-role`) |
| Planos | `.plans` > `.plan` / `.plan.plan-hi` (`.plan-top`, `.plan-name`, `.plan-flag`, `.plan-price`, `.plan-per`, `.plan-list` > `.plan-i`) |
| Logos | `.logos` > `.logo-cell` (texto ou `<img>`) |

Componentes do portfólio (`.stat`, `.svc`, `.obra`, `.case-row`, `.steps`, `.cta`, `.dep-card`, `.contacts`...): ver `components.md`.

## Se nenhum template serve

1. Combine blocos da tabela acima dentro de `<section>` com `.head` + componentes (`.cols`, `.card`, `.callout`...).
2. Só se for indispensável, crie `<deck>/deck.css` com regras que usem **apenas** `var(--...)`, tamanhos da escala e espaços múltiplos de 8.
3. Rode o lint. Se um novo bloco repete em 2+ slides, ele deveria virar template: avise a pessoa.
