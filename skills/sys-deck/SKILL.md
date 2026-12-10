---
name: sys-deck
description: Gera apresentações, slides, decks, portfólios e propostas 16:9 (1920×1080) com design system completo (8 princípios de design com regras numéricas, ícones, gráficos, imagens geradas, 19 templates de slide, lint automático) e exporta PDF e PPTX com links clicáveis. Cores 100% trocáveis por tema. Use sempre que pedirem para criar, adaptar, migrar ou exportar uma apresentação, pptx, deck, portfólio ou proposta, aplicar as cores de uma marca ou de uma biblioteca de UI num deck, ou quando o PDF/PPTX de uma apresentação não baixa, fica pesado ou os links não funcionam no celular.
---

# sys-deck

Skill única de geração de apresentações da Systemica. Funciona com qualquer modelo porque **todo o conhecimento de design está escrito**
(regras com números, templates prontos, ferramentas que geram ícone/gráfico/imagem e um lint que aponta o que corrigir).
Você não precisa "ter bom gosto": siga os passos, use os templates e rode o lint.

Saída: `dist/deck.html`, `dist/<slug>.pdf` (16:9, links clicáveis) e `dist/<slug>.pptx` (16:9, um slide por imagem em tela cheia, links
clicáveis e o texto de cada slide nas notas; **o texto do `.pptx` não é editável**: edite o HTML e reexporte).
Caminhos abaixo são relativos à pasta desta skill; `<deck>` é a pasta do deck do projeto.

## Leia antes de começar (nesta ordem)

1. `references/workflow.md`: o passo a passo completo (briefing → roteiro → tema → slides → lint → exportação).
2. `references/design-rules.md`: os 8 princípios com números, escala tipográfica, espaçamento, cor, contraste. **Obrigatório.**
3. `references/copywriting.md`: o que escrever em cada campo do slide e como transformar conteúdo em slides.
4. `references/catalog.md`: tabela "tipo de conteúdo → template". **Não invente layout.**
5. Quando usar: `references/icons.md` (ícones), `references/charts.md` (gráficos), `references/images.md` (imagens, logos, QR).

## Fluxo resumido

1. **Briefing**: objetivo, público, conteúdo-fonte com fonte de cada número, marca/cores, saída (PDF/PPTX). Pergunte o que faltar.
2. **Roteiro** `<deck>/outline.md`: um slide por mensagem, título como afirmação, template do catálogo, dados e fonte.
3. **Tema**: cores da marca (`scripts/scan_repo_tokens.py`) → `<deck>/themes/theme-<marca>.css` → `scripts/check_contrast.py` tem que passar.
4. **Deck**: `cp -r assets/catalog-deck <deck>`, ajuste `deck.json`, apague templates não usados, `python scripts/make_image.py --kit <deck>`.
5. **Slides**: copie o template, troque o conteúdo. Ícone em todo card (`scripts/find_icon.py`). Gráfico por JSON (`{{chart:nome}}`).
6. **Lint**: `python scripts/lint_deck.py <deck>` até **0 erros**.
7. **Olhar**: PNGs com `export_pdf.py --shots` e `references/checklist.md`.
8. **Final**: `lint_deck.py --final`, `links.json`, exportar PDF + PPTX, verificar os dois.

## Regras que não se negociam

- Canvas **1920×1080**, margens **128px** (com rodapé: `pad-foot`, rodapé em `top:984`).
- Escala tipográfica fechada **96 / 64 / 40 / 28 / 24 px**. **Nada abaixo de 24px**, nem em gráfico ou rodapé. Sobrou texto? Divida o slide.
- Espaçamento só em múltiplos de 8 (8·12·16·24·32·40·48·64·128).
- **Cor só por variável** (`var(--brand)`...). Nenhum `#hex` em slide, `deck.css` ou gráfico (exceção: fundo de chip de logo de cliente).
- **Proibido** `box-shadow`, `text-shadow`, `backdrop-filter`, `filter: blur`: no PDF o iPhone mostra blocos cinza.
- **Uma ideia por slide**, ≤ 90 palavras, ≤ 4 itens por grupo, 1 gráfico por slide. Título = afirmação (≤ 90 caracteres).
- **Todo card/serviço/número/passo tem ícone.** Slide sem ícone, imagem ou gráfico está incompleto. Nunca emoji como ícone.
- Texto sobre foto só com scrim. Contraste ≥ 4,5:1 (3:1 se a fonte for ≥ 44px).
- Imagens: foto real fornecida > ilustração gerada (`make_image.py`) > placeholder provisório. **Nunca** baixar da internet nem inventar logo.
- **Nunca inventar** número, cliente, depoimento, preço ou cor de marca. Dado ausente = `[dado a confirmar]` + avisar + **não gerar versão final**.
- Dado de um cliente nunca aparece no deck de outro. Sem CPF, telefone pessoal ou dado bancário em slide.
- Não publique, não envie e-mail e não altere sistemas sem confirmação explícita da pessoa.

## Ferramentas (todas em `scripts/`)

| Para quê | Comando |
|---|---|
| Montar o HTML | `python scripts/build_deck.py <deck>` (atalhos nos slides: `{{icon:nome}}`, `{{icon:nome:28}}`, `{{chart:nome}}`, `{{n}}`) |
| Achar ícone | `python scripts/find_icon.py prazo entrega` · `--list` · `--sheet folha.png` |
| Gráfico | JSON em `<deck>/charts/nome.json` + `{{chart:nome}}` · `python scripts/make_chart.py --example bar` |
| Imagens | `python scripts/make_image.py --kit <deck>` · estilos avulsos e placeholder: `references/images.md` |
| Contraste do tema | `python scripts/check_contrast.py <tema.css>` |
| Cores de um repositório de UI | `python scripts/scan_repo_tokens.py <repo>` |
| **Lint do deck** | `python scripts/lint_deck.py <deck>` · `--final` na entrega |
| Exportar | `python scripts/export_pdf.py <deck>/dist/deck.html --out <deck>/dist/NOME.pdf --pptx <deck>/dist/NOME.pptx --links <deck>/links.json --shots <deck>/dist/png --compress` |
| Verificar | `python scripts/verify_pdf.py <pdf> --pages N --links M --max-mb 6` · `python scripts/verify_pptx.py <pptx> --slides N --links M --max-mb 25` |
| QR code | `python scripts/make_qr.py "<url>" qr.png` |

`build_deck.py <deck> --export` monta e exporta PDF + PPTX de uma vez. Chrome já instalado: `export CHROME_PATH=/caminho/do/chrome`.
Dependências (uma vez): `pip install -r requirements.txt && playwright install chromium`.

## Se o lint reclamar

| Mensagem do lint | Correção |
|---|---|
| `fonte Npx (mínimo 24px)` / `fora da escala` | remova `font-size` inline e use a classe da escala (`.body` 24, `.lead` 28...) |
| `invade a margem/rodapé` · `conteúdo passa de 1080px` · `fora do slide` | divida o slide, corte texto ou reduza itens. **Nunca** reduza a fonte |
| `passa da margem direita` | use as colunas do sistema (`.cols`, `.compare`...), encurte o texto |
| `texto cortado por X` | menos texto no card ou card maior |
| `contraste N:1` | use o token certo para a superfície (tabela em `design-rules.md` §1.4); em slide escuro use `bg-navy` |
| `#hex solto` · `sombra/blur proibido` | troque por `var(--token)` · remova a propriedade |
| `imagem não carregou` · `arquivo de imagem não existe` | confira o caminho em `img/` |
| `imagem sem atributo alt` | `alt="descrição"` ou `alt=""` se decorativa |
| `N palavras: slide denso` · `título com N caracteres` | divida o slide · encurte o título |
| `marca/telefone/nome de exemplo` · `foto provisória` | troque pelo dado real (ou peça à pessoa) |

## links.json (PDF e PPTX clicáveis)

```json
{ "urls": {"site":"https://marca.com.br/","tel":"tel:+5531999999999","wa":"https://wa.me/5531999999999?text=Ol%C3%A1!",
           "mail":"mailto:contato@marca.com.br","maps":"https://www.google.com/maps/search/?api=1&query=Nome%20da%20Empresa%2C%20Endereco"},
  "rules": [ {"slide":"capa","selector":".lk-tel","url":"tel"},
             {"slide":"*","selector":".footer-txt","url":"site"},
             {"slide":"contato","selector":".ct","nth":4,"url":"maps"} ] }
```
`slide` = id do `<section>` ou `*`; `nth` = qual ocorrência do seletor (0 = primeira); `url` = chave de `urls` ou URL literal. Receitas: `references/pdf-links.md`.

## Exportação: como funciona e problemas comuns

**PDF:** Chromium imprime cada `<section>` como página 1440×810 pt, anota links invisíveis, regrava com `pikepdf`, comprime e verifica.
**PPTX:** cada `<section>` vira uma captura 1920×1080 em tela cheia; links viram retângulos transparentes clicáveis; o texto vai para as notas.
Regras: fonte da marca disponível ao imprimir (Google Fonts exige internet) · alvo PDF ≤ 6 MB e PPTX ≤ 25 MB (`--compress`) · abra os dois no celular/PowerPoint antes de enviar ·
nomes de arquivo sem caracteres especiais.

| Sintoma | Causa provável | Correção |
|---|---|---|
| Bloco cinza no iPhone | sombra/blur | remover do CSS (o lint pega) e reexportar |
| PDF/PPTX não baixa | tamanho | `--compress`; fotos ≤ 1600px |
| Fonte errada | fonte não carregou | conferir internet/`@font-face` local; ver PNG |
| Área clicável deslocada | seletor errado | conferir `--shots` e o `nth` |
| Página extra em branco | `section` > 1080px | o lint acusa: dividir o slide |

## Adaptar um deck que já existe (migração)

(1) Liste as cores usadas (`grep -ohE '#[0-9a-fA-F]{6}|rgba?\([^)]*\)'`). (2) Mapeie cada uma a um slot do tema (texto forte → `--brand`, apoio →
`--body`/`--muted`, fundo claro → `--bg`, card → `--surface`). (3) Troque por `var(--slot)` por **propriedade** (a mesma cor pode ser fundo num lugar e texto em outro).
(4) Renderize antes/depois e compare. Mais em `references/adapt-to-ui-repo.md`.

## Arquivos

- `assets/`: `base.css` (toda a estrutura, sem cor), `icons.json` + `icon-keywords.json` (115 ícones), `themes/`, `catalog-deck/` (19 templates), `example-deck/` (portfólio).
- `references/`: `workflow`, `design-rules`, `copywriting`, `catalog`, `icons`, `charts`, `images`, `checklist`, `principles`, `tokens`, `components`, `layouts`,
  `adapt-to-ui-repo`, `aesthetic-direction`, `pdf-links`, `ios-pdf-gotchas`.
- `scripts/`: `build_deck`, `lint_deck`, `find_icon`, `make_chart`, `make_image`, `check_contrast`, `scan_repo_tokens`, `export_pdf`, `verify_pdf`, `verify_pptx`, `make_qr`.
