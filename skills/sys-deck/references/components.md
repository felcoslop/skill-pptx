# Componentes (classes de `assets/base.css`)

> Componentes do portfólio. Os componentes genéricos (gráficos, KPIs, comparação, tabela, planos...) e a tabela "tipo de conteúdo → template" estão em `catalog.md`.

Copie a marcação de `assets/example-deck/slides/*.html`. Convenções: `.anim` + `style="--i:N"` dá a entrada escalonada;
`.grow` empurra o que vem depois para o fim da coluna; marcadores `lk-*` não têm estilo (servem de alvo para links no PDF).

## Cabeçalho de slide
```html
<div class="head anim" style="--i:0"><p class="eyebrow">NOSSO TRABALHO</p><h2 class="title">Projetos realizados</h2></div>
```
Fundos: `bg-light` (`--bg`), `bg-white` (`--surface`), `bg-navy` (`--brand`, texto claro). `pad-foot` quando há rodapé.

## Texto
`.lead` (28) · `.body` (24) · `.case-meta`/`.tile-meta` (24, `--muted`) · `<b>` para ênfase por peso.

## Card de estatística (fundo escuro)
```html
<div class="stat"><div class="stat-ico">{{icon:bolt}}</div>
  <div class="stat-body"><p class="stat-num">6 MWp</p><p class="stat-cap">de potência instalada</p></div></div>
```
Grade `.stats` 2×2. Número 64/700 em `--accent`.

## Selo / destaque em faixa
`.selo` (fundo `--accent`, ícone em caixa `--brand`, texto `--on-accent`).

## Linha de serviço
`.svc` = `.ico-box` (72, `--brand`) + `.svc-txt` (`h3.svc-t` 28/600 + `p.body`). Variante `.ico-box-alt` (fundo `--accent`).

## Card de foto com logo (projeto)
```html
<div class="obra"><img class="obra-img" src="img/x.jpg" alt="…"><div class="obra-scrim"></div>
  <div class="logo-chip" style="background:#FFF"><img class="chip-logo" src="logo/x.png" alt="Logo X"></div>
  <div class="obra-info"><p class="obra-tipo">COMERCIAL</p><p class="obra-nome">Nome</p><p class="obra-meta">Cidade · 17,8 kWp</p></div></div>
```
**Chip de logo**: o fundo do chip (`style="background:…"`) deve **contrastar com a logo** (logo clara → chip escuro da marca da logo;
logo escura → chip branco). Sem logo → monograma: `<div class="logo-chip chip-mono"><p class="mono-txt">M</p></div>`
(`chip-mono-light` = fundo claro, letra `--brand`). Tamanhos: `logo-chip-lg`, `logo-chip-sm`. (Cor de logo de cliente é a única exceção ao "sem hex".)

## Case em linha com indicadores
`.case-row` = `.case-photo` + `.case-body` (`.case-id` + `.kpis.kpis-sm` com 3 `.kpi`: `.kpi-num` + `.kpi-cap`). Sem `-sm`, número 64 e borda superior.

## Case destaque + prévia de vídeo (vertical)
`.abc-card` (logo `.abc-logo`, `.abc-id` com `.abc-l` rótulo / `.abc-v` valor, `.abc-econ` com `.econ-num` 96 + `.econ-cap`, `.kpis`)
ao lado de `.reel` (446×792): imagem, `.reel-scrim`, `.reel-tag`, `.reel-play`, `.reel-info` (título + `.reel-qr-row`).

## Grade de empresas
`.emp-grid` > `.tile` (`.tile-photo` 398×224 com `.tile-img` + chip, `.tile-txt` com `.tile-name` + `.tile-meta`).

## Etapas
`.steps` > `.step` (`.step-top`: `.step-num` círculo 72 em `--accent` + `.step-line`; depois `h3.step-t` e `p.body`). O último passo sem `.step-line`.

## Painel de chamada (CTA) + pílula de contato
```html
<div class="panel cta"><div class="cta-txt"><p class="eyebrow eyebrow-y">O PRIMEIRO PASSO</p><p class="cta-title">Agende…</p></div>
 <div class="cta-pill"><div class="cta-ico">{{icon:phone:32}}</div><div class="cta-pt"><p class="cta-l">WHATSAPP</p><p class="cta-num">31 99667-3690</p></div></div></div>
```
Número do telefone em **um bloco só**, 40/700, `tabular-nums`, `white-space:nowrap`; rótulo em caixa-alta acima (24/600/+3px).
Nunca estilize link com sublinhado/borda — o clique vem do PDF (`scripts/export_pdf.py`).

## Citações / depoimentos
`.dep-card` = `.dep-photo` (320 de largura, `cover`) + `.dep-body` (`.dep-quote` 28 itálico, `.dep-author` com `.dep-name` + `.dep-meta`,
`.dep-qr-row` com QR 88 + legenda). Use só falas reais, no máximo duas frases; identifique quem fala.

## Equipe / foto cheia
`bg-navy team` + `.bleed` + `.scrim-team` + `.team-txt` (`.team-title`, `.team-lead`) + `.roles > .role` (pílulas com borda `--accent` 70%).

## Contato (fecho)
`.close-col` (marca, `.close-msg` com `.close-title` 64 e `.close-sub` em `--accent`, `.contacts` grade 2 colunas de `.ct`:
`.ct-ico` 56 + `.ct-t` com `.ct-l` rótulo e `.ct-v` valor; `.ct-wide` ocupa 2 colunas) + `.qr-card` (QR 336 + legenda).

## Marca em texto
`.wordmark` (+`.wordmark-lg`, `.wordmark-on-brand`) enquanto não houver logo; troque por `<img>` com a logo real (clara em fundo escuro, escura em fundo claro).
