---
name: sys-deck
description: Gera apresentações, slides, decks, portfólios e propostas 16:9 (1920×1080) em HTML com design system próprio (hierarquia tipográfica, grade de 8px, cards, ícones de traço, números em destaque, fotos 16:9), cores 100% trocáveis por tema, e exporta PDF e PPTX com links clicáveis, sem blocos cinza no iPhone, comprimidos e verificados. Use quando pedirem para criar, adaptar, migrar ou exportar uma apresentação/pptx/deck/portfólio/proposta, aplicar as cores de uma marca ou de uma biblioteca de UI num deck, ou quando o PDF/PPTX de uma apresentação não baixa, fica pesado ou os links não funcionam no celular.
---

# sys-deck

Skill única de geração de apresentações da Systemica. Reúne três partes que antes eram separadas:

1. **Design system dos slides**: estrutura, hierarquia, pesos, ícones e cards fixos; só as cores mudam, via arquivo de tema.
2. **Exportação para PDF e PPTX**: links clicáveis invisíveis nos dois formatos, compatível com iPhone, comprimidos, com verificação.
3. **Direção estética**: critério para escolher paleta, fonte e tom quando a marca não define o visual.

Saída: `dist/deck.html` (navegável), `dist/<slug>.pdf` (16:9, links clicáveis) e `dist/<slug>.pptx` (16:9, um slide por imagem em tela cheia, links clicáveis e o texto de cada slide nas notas). **No `.pptx` o texto não é editável**: para editar, mude o HTML e reexporte.
Caminhos abaixo são relativos à pasta desta skill.

## Fluxo

1. **Descobrir a marca/tema.** Há repositório de UI ou design system do projeto? Siga `references/adapt-to-ui-repo.md`
   (rode `python scripts/scan_repo_tokens.py <repo>` para listar as cores). Não há? Peça as cores à pessoa.
   **Nunca invente cores de uma marca.** Se faltar algum slot, derive só os neutros pela tabela de `references/tokens.md`.
   Sem marca nem repositório e sem cores informadas: use `references/aesthetic-direction.md` para propor uma direção
   (paleta de 4–6 hex, fontes, layout) e **confirme com a pessoa** antes de construir.
2. **Criar o tema:** `cp assets/themes/theme-template.css assets/themes/theme-<marca>.css`, preencher todos os slots e rodar
   `python scripts/check_contrast.py assets/themes/theme-<marca>.css`. Tudo precisa passar; ajuste o token que falhar.
3. **Criar o deck:** copie `assets/example-deck/` para a pasta do projeto (ex.: `docs/deck/`), apague `dist/`, aponte
   `"theme"` e `"fonts"` no `deck.json` e troque o conteúdo. Cada slide é um arquivo `slides/<id>.html` com UM `<section id="<id>">`.
4. **Escrever os slides** só com as classes do sistema (`references/components.md`) e os layouts de `references/layouts.md`.
   Ícones: `{{icon:nome}}` (lista em `assets/icons.json`; pode acrescentar em `<deck>/icons.json`). Número do slide: `{{n}}`.
   Se o repositório já tem biblioteca de ícones (Lucide etc.), use a dele: o traço aqui é compatível (grade 24, 1.8px, pontas redondas).
5. **Montar e olhar:** `python scripts/build_deck.py <pasta-do-deck>` gera `dist/deck.html`. Gere as imagens
   (`export_pdf.py --shots`) e **olhe cada slide** contra `references/checklist.md` antes de entregar.
6. **Exportar PDF e PPTX** (abaixo) e **verificar** os dois.

## Regras que não se negociam

- Canvas fixo **1920×1080**; margens **128px** (rodapé: slide com classe `pad-foot` = `128 128 160`; linha do rodapé em `top:984`).
- Escala tipográfica fechada: **96 / 64 / 40 / 28 / 24 px**. Nada abaixo de 24px. Ênfase por peso ou cor, nunca por novo tamanho.
- Espaçamento em múltiplos de 8 (8·16·24·32·40·48·64·128). Raios: 10–16 (chips/ícones), 20–24 (cards), 32 (vertical/reel).
- **Cor só por variável** (`var(--brand)` etc.). Nenhum `#hex` em slide ou CSS novo.
- **Sem `box-shadow`, `text-shadow`, `backdrop-filter`, `filter: blur`.** No PDF viram camadas de transparência que o iPhone
  mostra como blocos cinza. Profundidade = contraste de superfície + bordas + gradientes opacos (scrims).
- **Uma ideia por slide.** Lista vira cards/ícones/números. Título curto, eyebrow em caixa-alta acima.
- Texto ≥ 4.5:1 de contraste (3:1 só a partir de 44px). Texto sobre foto sempre com scrim em degradê (`--brand-rgb`).
- Fotos sempre `object-fit: cover` num contêiner de proporção fixa (16:9). Logo de cliente dentro de **chip** de tamanho fixo
  com fundo que contraste com a logo; quem não tem logo usa **monograma** (`chip-mono`).
- Dado que falta fica como `[placeholder]` visível durante a produção; **o PDF/PPTX final não pode sair com placeholder** (cheque com `grep -R "\[" slides`).
- Nunca inventar número, cliente, depoimento ou resultado. Dado ausente vira pergunta, não texto preenchido.

## Exportar PDF e PPTX

Uma única execução do `export_pdf.py` gera os dois formatos a partir de `dist/deck.html`.

**PDF:** Chromium headless imprime cada `<section>` como uma página 1440×810 pt (16:9) →
anota áreas clicáveis (`/Link` + `/URI`, sem borda, 6px de folga) → regrava com `pikepdf` (xref limpo) → comprime imagens → verifica.

**PPTX:** cada `<section>` vira uma captura 1920×1080 posta em tela cheia num slide 16:9; os mesmos links viram retângulos
transparentes clicáveis (hiperlink do PowerPoint/Keynote) e o texto do slide vai para as notas (busca e acessibilidade).
Com `--compress` as capturas viram JPEG q85 e o arquivo fica bem menor. O texto **não é editável** no `.pptx`.

```bash
pip install -r requirements.txt && playwright install chromium                  # uma vez
python scripts/build_deck.py <deck>                                             # gera dist/deck.html
python scripts/export_pdf.py <deck>/dist/deck.html --out <deck>/dist/NOME.pdf --pptx <deck>/dist/NOME.pptx \
       --links <deck>/links.json --shots <deck>/dist/png --compress
python scripts/verify_pdf.py <deck>/dist/NOME.pdf --pages N --links M --max-mb 6
python scripts/verify_pptx.py <deck>/dist/NOME.pptx --slides N --links M --max-mb 25
```

`build_deck.py <deck> --export` monta o HTML e gera PDF + PPTX de uma vez (`--pdf` é alias). Para usar o Chrome já instalado: `export CHROME_PATH=/caminho/do/chrome`.
QR code com conferência de leitura: `python scripts/make_qr.py "<url>" qr.png`.

### links.json

```json
{ "urls": {"site":"https://marca.com.br/","tel":"tel:+5531999999999","wa":"https://wa.me/5531999999999?text=Ol%C3%A1!",
           "mail":"mailto:contato@marca.com.br","maps":"https://www.google.com/maps/search/?api=1&query=Nome%20da%20Empresa%2C%20Endereco"},
  "rules": [ {"slide":"capa","selector":".lk-tel","url":"tel"},
             {"slide":"*","selector":".footer-txt","url":"site"},
             {"slide":"contato","selector":".ct","nth":4,"url":"maps"} ] }
```

`slide` = id do `<section>` ou `*`; `nth` = qual ocorrência do seletor (0 = primeira); `url` = chave de `urls` ou URL literal.
Receitas e comportamento no celular: `references/pdf-links.md`. O visual **não muda** (nada de sublinhado/borda no slide).

### Regras do PDF

1. Zero `box-shadow` / `text-shadow` / `backdrop-filter` / `filter: blur` (o export avisa se achar no HTML). Detalhes: `references/ios-pdf-gotchas.md`.
2. Animações (`.anim`) são desligadas na impressão pelo próprio `build_deck.py` (media print).
3. A fonte da marca precisa estar disponível ao imprimir (Google Fonts exige internet; ou `@font-face` com arquivo local). Confira no PNG.
4. Arquivo pesado não baixa nem anexa em alguns apps. Alvo ≤ 6 MB: `--compress` (JPEG q78, ≤ 1400px) e fotos de origem já em ~1600×900.
5. Sempre rode `verify_pdf.py` (páginas, links, 16:9, `qpdf --check`) e `verify_pptx.py` (slides, 16:9, links) e **abra os dois no celular/PowerPoint** antes de enviar.
6. Entregue os arquivos com nome sem caracteres especiais (`Portfolio-Marca-2026.pdf` e `.pptx`).
7. O `.pptx` pesa mais que o PDF (imagens por slide). Alvo ≤ 25 MB; use `--compress`.

### Se algo der errado

| Sintoma | Causa provável | Correção |
|---|---|---|
| Bloco cinza no iPhone atrás de card/logo | sombra/blur (SMask) | remover do CSS, reexportar |
| "Object count exceeds trailer size" ao anexar links | xref do pypdf | já tratado (regravação com pikepdf) |
| PDF/PPTX não baixa | tamanho grande ou app do usuário | `--compress`; alternativa: link do HTML publicado |
| Texto com fonte errada | fonte não carregou | `networkidle`/fonte local; ver PNG |
| Área clicável deslocada | seletor pegou elemento oculto/fora do slide | conferir `--shots` e o seletor; `nth` |
| Página extra em branco | `section` maior que 1080px | reduzir conteúdo; manter `overflow:hidden` |

## Adaptar um deck que já existe (migração)

Quando já existe um deck com cores fixas: (1) liste as cores usadas (`grep -ohE '#[0-9a-fA-F]{6}|rgba?\([^)]*\)'`),
(2) mapeie cada uma a um slot (texto forte → `--brand`, texto de apoio → `--body`/`--muted`, fundo claro → `--bg`, card → `--surface`…),
(3) substitua por `var(--slot)` por **propriedade** (a mesma cor pode ser fundo num lugar e texto em outro),
(4) renderize antes/depois e compare (deve ficar idêntico com o tema original). Foi assim que `assets/base.css` foi gerado.

## Arquivos

- `assets/base.css`: toda a estrutura (sem cores). `assets/themes/`: `theme-referencia.css` (original), `theme-template.css`, `theme-demo-grafite.css` (prova de troca).
- `assets/example-deck/`: deck de 7 slides pronto para copiar (capa, sobre+números, serviços, fotos, cases, etapas+CTA, contato), com dados fictícios.
- `references/`: `principles.md`, `tokens.md`, `components.md`, `layouts.md`, `adapt-to-ui-repo.md`, `checklist.md`, `aesthetic-direction.md`, `pdf-links.md`, `ios-pdf-gotchas.md`.
- `scripts/`: `build_deck.py`, `check_contrast.py`, `scan_repo_tokens.py`, `export_pdf.py` (PDF + PPTX), `verify_pdf.py`, `verify_pptx.py`, `make_qr.py`.
- `requirements.txt`: dependências Python do export.
