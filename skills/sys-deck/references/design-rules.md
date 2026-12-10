# Regras de design (tudo explícito, sem depender de bom gosto)

Leia este arquivo inteiro antes de escrever qualquer slide. Cada regra tem um número ou um teste. Se uma decisão
não está aqui, escolha a opção mais simples e confira com `python scripts/lint_deck.py <deck>`.

## 0. Como decidir quando você tem dúvida

1. Menos elementos. Se o slide tem 7 coisas, corte para 4. Se ainda tem muito, divida em dois slides.
2. Repita o padrão. Use o mesmo template e as mesmas classes para conteúdo do mesmo tipo.
3. Use o template do catálogo (`references/catalog.md`) em vez de inventar layout.
4. Se o lint reclamou, corrija o que ele disse. Não discuta com o lint.

## 1. Os 8 princípios, com números

### 1. Hierarquia visual: o olho precisa saber por onde começar
- Cada slide tem exatamente 3 níveis: **eyebrow** (categoria) → **título** (a mensagem) → **apoio** (prova ou detalhe).
- O título é o maior texto do slide (exceto número de destaque). Quem lê só os títulos de todos os slides entende a história.
- No máximo **3 tamanhos de fonte por slide**. Ênfase por peso (`<b>`) ou cor, nunca por um tamanho novo.
- Um único elemento de destaque por slide (um número gigante, um card escuro, a barra em `--accent`).
- Erro comum: tudo em negrito, ou 5 tamanhos diferentes. Correção: tire o negrito de tudo e destaque uma coisa só.

### 2. Espaçamento sistemático: tudo em múltiplos de 8
- Valores permitidos: **8, 12, 16, 24, 32, 40, 48, 64, 128** px. Nenhum outro (nada de 10, 15, 20, 35).
- Margem do slide: **128** (rodapé: 160 embaixo). Entre eyebrow e título: 12. Entre título e texto: 16–24.
- Entre cards: **24**. Entre blocos de conteúdo: **40**. Entre colunas: **64**. Padding interno de card: **40** (48 em card grande).
- Dentro de um bloco o espaço é menor do que entre blocos (princípio 6). Nunca o contrário.
- Erro comum: gaps diferentes entre cards irmãos. Correção: use as classes do sistema, que já trazem o gap.

### 3. Espaço em branco: respiro não é vazio a preencher
- Preencha cerca de **70%** da área útil. Não estique texto para tapar espaço.
- Sobrou muito espaço? Use o modificador `.fill` (cards ocupam a altura) ou aumente o tamanho dentro da escala. Não invente conteúdo.
- Faltou espaço? **Divida o slide.** Nunca reduza a fonte abaixo de 24px.
- Área útil: 1664 × 824 px (sem rodapé) ou 1664 × 792 px (com rodapé, classe `pad-foot`).

### 4. Contraste e legibilidade
- Texto normal: contraste **≥ 4,5:1**. Texto de 44px ou mais: ≥ 3:1. O lint mede isso.
- **Fonte mínima: 24px**, em qualquer lugar (inclusive legenda de gráfico e rodapé). Não existe "letra miúda".
- Cor do texto por superfície (use sempre estes tokens):

| Fundo | Título | Texto | Legenda | Rótulo/eyebrow |
|---|---|---|---|---|
| `--bg`, `--surface` (claro) | `--brand` | `--body` | `--muted` | `--secondary` |
| `--brand` (escuro) | `--on-brand` | `--on-brand-2` | `--on-brand-3` | `--accent` |
| `--accent` (botão, faixa) | `--on-accent` | `--on-accent` | `--on-accent-2` | `--on-accent-2` |

- **Nunca** `--accent` como cor de texto sobre fundo claro (amarelo no branco não tem contraste). Sobre escuro, pode.
- Texto sobre foto: sempre com scrim em degradê (`.obra-scrim`, `.scrim-cover`), nunca direto na foto.
- Slide escuro (`bg-navy`): título, lead, body e rodapé já trocam de cor sozinhos. Não force cor em `style`.

### 5. Consistência: o mesmo tipo de coisa sempre com a mesma cara
- Mesmo tipo de conteúdo = mesmo template, mesmas classes, mesma posição (título no topo, rodapé fixo em `top:984`).
- Um ícone representa um conceito em todo o deck (ex.: `clock` sempre é prazo).
- Todas as fotos de um grupo têm a mesma proporção (16:9). Todos os chips de logo têm o mesmo tamanho.
- Capa e fecho usam o mesmo fundo/estilo visual (mesma família de imagem).

### 6. Proximidade (Gestalt): o que é parte do mesmo grupo fica junto
- Ícone + título + texto = um bloco (gap 16–24). Blocos diferentes ficam ≥ 40px um do outro.
- Um card é uma caixa com fundo próprio e raio 20–24. Não ponha borda E fundo E sombra: o sistema usa fundo + borda de 2px.
- Rótulo fica colado ao valor (gap 8), não no meio do caminho entre dois valores.

### 7. Alinhamento: tudo preso a uma grade
- Borda esquerda comum em **x = 128**. Títulos e corpo alinhados à esquerda juntos. Nunca título centralizado com corpo à esquerda.
- Colunas iguais usam `flex: 1` ou grid `1fr`. Larguras só em px quando o sistema já define (ex.: `.insights` 520, `.media-img` 800).
- Números em colunas: alinhados à direita e com `font-variant-numeric: tabular-nums` (a classe `.num` e as de KPI já fazem).
- Texto centralizado só em rótulos de gráfico e botões. Capa, divisória e fecho também alinham à esquerda.

### 8. Foco e carga cognitiva: uma ideia por slide
- **Um slide = uma mensagem** que cabe numa frase (o título).
- Limites duros: **≤ 90 palavras** por slide · **≤ 4 itens** por grupo (3 é o ideal) · **≤ 6 linhas × 5 colunas** em tabela ·
  **1 gráfico** por slide · **≤ 8 categorias** num gráfico de colunas.
- Lista de bullets vira cards com ícone, números grandes, linha do tempo ou comparação. Bullet simples só em último caso, com ≤ 4 itens.
- Cor de destaque (`--accent`) com parcimônia: um ponto de destaque por área do slide.

## 2. Escala tipográfica (fechada)

| Tamanho | Uso | Classes |
|---|---|---|
| **96** | título de capa e de divisória; número gigante | `.cover-title` `.div-title` `.div-num` `.kpi-xl` `.econ-num` |
| **64** | título de slide; número de KPI; frase de impacto; preço | `.title` `.kpi-big` `.stat-num` `.st-text` `.plan-price` |
| **40** | subtítulo grande; número secundário; item de agenda | `.cover-tag` `.cmp-t` `.ag-t` `.insight-num` `.tl-when` `.cta-num` |
| **28** | lead; nome de card; item de lista; valor de contato | `.lead` `.card-t` `.svc-t` `.kpi-label` `.tl-t` `.cmp-i` |
| **24** | corpo; legenda; eyebrow; rodapé; rótulo de gráfico | `.body` `.eyebrow` `.kpi-note` `.footer-txt` `.ch-cat` |

- Peso: 400 corpo · 500 destaque leve · 600 rótulo/nome · 700 título e número. Itálico 400 só em citação.
- Entrelinha: título 1,05–1,15 · corpo 1,4–1,5. Letter-spacing: eyebrow +3px, título −1px, capa −2px.
- Linha de texto: **máx. ~60 caracteres** por linha em texto corrido (por isso `.lead` e `.body` ficam em colunas, não na largura toda).
- Título: **≤ 2 linhas** (~90 caracteres). É uma afirmação, não um rótulo (veja `references/copywriting.md`).

## 3. Cor
- Só variáveis do tema: `var(--brand)`, `var(--accent)`... **Nenhum `#hex`** em slide, em `deck.css` ou em gráfico (única exceção: fundo de chip de logo de cliente).
- Papel de cada cor: `--brand` = superfície escura + texto forte · `--accent` = destaque (número em fundo escuro, botão, barra destacada) ·
  `--secondary` = eyebrow e rótulo em fundo claro · `--bg`/`--surface`/`--tint` = fundos claros · `--line*` = bordas.
- Fundos de slide: alterne `bg-light` / `bg-white` / `bg-navy` para dar ritmo. Regra: **capa, divisórias e fecho em `bg-navy`**; conteúdo em claro;
  no máximo 1 slide escuro de conteúdo a cada 4.
- Nunca invente a cor de uma marca. Vem do repositório de UI ou da pessoa (`references/adapt-to-ui-repo.md`).

## 4. Profundidade sem sombra
- **Proibido:** `box-shadow`, `text-shadow`, `backdrop-filter`, `filter: blur`, `opacity` em cartões, `mix-blend-mode`.
  No PDF viram camadas de transparência e o iPhone mostra blocos cinza.
- Profundidade = contraste de superfície (card claro sobre fundo mais escuro) + borda de 2px (`--line`) + scrim em degradê sobre foto.
- Imagens geradas (`make_image.py`) já usam só cores opacas.

## 5. Ícones (regras)
- Todo card, item de serviço, estatística, passo e contato **tem ícone**. Slide sem nenhum ícone nem imagem nem gráfico está incompleto.
- Escolha com `python scripts/find_icon.py <palavra>` (115 ícones). Detalhes em `references/icons.md`.
- Tamanhos: caixa de ícone 72×72 com ícone 40 (cards) · 56 com ícone 28 (contato) · inline 28–32 (listas). Todos do mesmo grupo no mesmo tamanho.
- Ícone herda a cor do contêiner. Não pinte ícone com cor própria. **Nunca use emoji como ícone.**
- Um ícone nunca carrega sozinho o significado: sempre há texto ao lado.

## 6. Imagens (regras)
- Hierarquia: **foto real fornecida** > **ilustração gerada** (`make_image.py`) > **placeholder provisório** (nunca vai na versão final).
- Proporções fixas: capa/fecho/divisória 1920×1080 (`.bleed`) · imagem ao lado de texto 800×(altura útil) · card de foto 16:9.
- Toda foto com `object-fit: cover` (as classes já fazem) e `alt` descritivo; imagem decorativa com `alt=""`.
- Preparação de foto real: recorte 16:9, largura ≤ 1600px, JPEG ~80%. Nada de foto de 8 MB.
- Nunca baixar imagem da internet (direitos autorais, link quebra). Nunca inventar logo de cliente: sem logo, use monograma (`chip-mono`) ou o nome em texto.
- Detalhes: `references/images.md`.

## 7. Gráficos (regras)
- Gere com `{{chart:nome}}` + JSON (`references/charts.md`). Não desenhe SVG à mão.
- O título do slide é a conclusão ("A receita quase triplicou"), o título do gráfico descreve o que está medido ("Receita anual, R$ milhões").
- Escolha: comparar categorias → colunas ou barras horizontais · evolução no tempo → linha · parte de um todo → rosca (≤ 6 fatias) · ranking → barras horizontais.
- Destaque **uma** barra/ponto com `highlight`. As outras ficam na cor neutra do sistema.
- Rótulo de valor em cada barra; sem eixo Y com 10 números. Máx. 3 séries.
- Todo número de gráfico vem de dado real informado. **Nunca invente dado para "ilustrar".** Sem dado, use `[dado a confirmar]` e avise a pessoa.
- Gráfico sempre com conclusão ao lado (`.insights`) ou no título. Gráfico sem conclusão é decoração.

## 8. Movimento
- Só a entrada suave `.anim` (+ `style="--i:N"` para escalonar). Nada de outra animação. No PDF/PPTX a animação é desligada.

## 9. Formatação pt-BR
- Milhar com ponto, decimal com vírgula: `1.250`, `12,5`, `R$ 1,2 mi`, `32%` (sem espaço antes do %).
- Moeda: `R$ 25,3 mi` ou `R$ 25.300`. Datas: `03/11/2026` ou `nov/2026`. Unidade com espaço: `54,9 kWp`, `18 dias`.
- Número sem fonte não vai para o slide. Escreva a fonte e o período (`Fonte: CRM interno, jan–jun/2026`) em 24px, cor `--muted`.
- Acentos e cedilha corretos. Não use "…" nem travessão "—" para enfeitar frase.

## 10. Erros típicos de decks gerados por IA (evite)
1. Slide de "agenda" e "obrigado" genéricos sem conteúdo: só use agenda se houver ≥ 4 seções.
2. Parede de bullets com 6–8 linhas. → cards, números ou divida.
3. Fonte pequena para "caber". → divida o slide.
4. Gradiente colorido decorativo, sombras suaves, emojis. → não existem neste sistema.
5. Tudo centralizado. → alinhe à esquerda na grade.
6. Cards idênticos para tudo. → varie o template conforme o conteúdo (catálogo).
7. Números redondos inventados ("+500 clientes"). → só dado fornecido, com fonte.
8. Todos os slides com a mesma estrutura título + 3 bullets. → alterne tipos: número, gráfico, comparação, imagem+texto.
9. Gráfico sem título descritivo, sem unidade ou com 12 categorias.
10. Esquecer o rodapé com número de slide. → `<div class="footer">` em todo slide de conteúdo.
