# Fluxo de trabalho (passo a passo, sem pular etapas)

Faça nesta ordem. Cada passo tem uma **saída** que você deve produzir e um **teste** para saber que terminou.
Caminhos são relativos à pasta da skill; `<deck>` é a pasta do deck do projeto (ex.: `docs/deck/`).

## Passo 0. Ambiente (uma vez)

```bash
pip install -r requirements.txt && playwright install chromium
python scripts/find_icon.py --list        # teste: deve listar os ícones
```
Sem permissão para instalar o Playwright? Avise a pessoa: sem ele não há lint nem PDF/PPTX. Entregue só o `dist/deck.html` e diga isso claramente.

## Passo 1. Entender o pedido (antes de qualquer arquivo)

Descubra e anote (pergunte o que faltar, não invente):
- **Objetivo**: para quem é, o que a pessoa deve decidir/entender ao final.
- **Conteúdo-fonte**: texto, números, fotos, logos, cases (e de onde vêm). Cite a fonte de cada número.
- **Marca**: cores e fonte (repositório de UI? manual de marca?). Sem marca definida, proponha direção em `references/aesthetic-direction.md` e **confirme**.
- **Formato de saída**: PDF, PPTX ou ambos (padrão: ambos). Número de slides esperado.
- **Contatos para o fecho** e **links** (site, WhatsApp, e-mail) se for PDF clicável.

Saída: 5–10 linhas de briefing. Teste: dá para dizer em uma frase "o deck é para X, para decidir Y".

## Passo 2. Roteiro (outline) antes de desenhar

Escreva `<deck>/outline.md` com uma linha por slide neste formato:

```
01 | capa            | catalog-deck/capa           | Título: ...            | sem dado
02 | frase           | catalog-deck/frase          | Título: ...            | sem dado
03 | numeros         | catalog-deck/numeros        | Título: ...            | dados: A, B, C (fonte: ...)
```
Regras: um slide por mensagem · título = afirmação · template vem de `references/catalog.md` · liste os dados exatos e a fonte ·
marque `FALTA:` quando o dado não foi fornecido. Máx. 14 slides de conteúdo.
Teste: nenhuma linha sem título e sem template; todos os `FALTA:` serão devolvidos à pessoa.

## Passo 3. Tema

1. Cores: `python scripts/scan_repo_tokens.py <repo-de-ui>` (se houver repositório). Crie `<deck>/themes/` e copie `assets/themes/theme-template.css`
   para `<deck>/themes/theme-<marca>.css` (o tema fica **no deck**, não dentro da skill). Preencha **todos** os slots com `#RRGGBB`.
2. `python scripts/check_contrast.py <deck>/themes/theme-<marca>.css` → **tudo precisa passar**. Ajuste o token que falhar.
3. Aponte `"theme": "themes/theme-<marca>.css"` no `deck.json` (o build procura primeiro dentro do deck).
4. Sem marca e sem repositório: **pergunte as cores**. Se a pessoa autorizar, use `theme-referencia.css` (azul-marinho + amarelo) e diga isso.
Saída: arquivo de tema válido. Teste: `Tudo certo.` no `check_contrast`.

## Passo 4. Montar a pasta do deck

```bash
cp -r assets/catalog-deck <deck>            # ou assets/example-deck, conforme o roteiro
rm -rf <deck>/dist                          # PowerShell: Remove-Item -Recurse <deck>\dist
```
Edite `<deck>/deck.json`: `title`, `slug` (sem acento/espaço), `theme` (caminho do tema), `fonts` (link do Google Fonts da fonte da marca), `order` (ids dos slides na ordem do roteiro).
Apague de `<deck>/slides/` os templates que não vai usar. Gere imagens: `python scripts/make_image.py --kit <deck>`.
Teste: `python scripts/build_deck.py <deck>` roda sem erro.

## Passo 5. Escrever os slides

Para cada linha do roteiro:
1. Copie o template (`slides/<id>.html`), renomeie arquivo e `id` do `<section>` (iguais).
2. Troque o conteúdo seguindo `references/copywriting.md` (eyebrow, título-afirmação, limites de palavras).
3. Ícones: `python scripts/find_icon.py <conceito>` para **cada** card/item. Gráficos: `<deck>/charts/<nome>.json` + `{{chart:nome}}`.
4. Rodapé em todo slide de conteúdo; `{{n}}` para o número.
5. Nada de `#hex`, `font-size`, sombra ou estilo inline de cor. Se precisar de algo novo, `references/catalog.md` → "Se nenhum template serve".
Teste por slide: cabe na tela, tem título, ícone/imagem/gráfico, ≤ 90 palavras.

## Passo 6. Lint (obrigatório, repita até zerar os ERROs)

```bash
python scripts/lint_deck.py <deck>
```
Leia cada linha: ela diz slide, elemento e o que está errado. Corrija e rode de novo. Só avance com **0 erros**.
Avisos: corrija ou justifique em uma frase para a pessoa. Tipos de erro e correção: tabela em `SKILL.md` ("Se o lint reclamar").

## Passo 7. Olhar de verdade

```bash
python scripts/export_pdf.py <deck>/dist/deck.html --out <deck>/dist/tmp.pdf --shots <deck>/dist/png
```
Abra os PNGs (`dist/png/slide-01.png`...) e confira com `references/checklist.md`. Se você não consegue ver imagens, confie no lint e diga isso.
Procure: texto cortado, quebra de linha feia no título (palavra sozinha na última linha), card desalinhado, imagem esticada, muito espaço vazio.

## Passo 8. Versão final e exportação

1. Todos os `FALTA:` resolvidos? Se não, **pare** e devolva a lista à pessoa. Não gere a versão final com placeholder.
2. `python scripts/lint_deck.py <deck> --final` → 0 erros (reprova ACME, "Cliente A", telefone de exemplo, foto provisória, [colchetes]).
3. Links: crie `<deck>/links.json` (modelo em `SKILL.md`) com os links reais.
4. Exporte PDF e PPTX:
```bash
python scripts/export_pdf.py <deck>/dist/deck.html --out <deck>/dist/NOME.pdf --pptx <deck>/dist/NOME.pptx --links <deck>/links.json --shots <deck>/dist/png --compress
python scripts/verify_pdf.py  <deck>/dist/NOME.pdf  --pages N --links M --max-mb 6
python scripts/verify_pptx.py <deck>/dist/NOME.pptx --slides N --links M --max-mb 25
```
5. Entregue: caminho dos dois arquivos, nº de slides, o que foi assumido, **o que falta confirmar** e as fontes dos números.

## Quando algo falha

| Problema | O que fazer |
|---|---|
| `ícone desconhecido: x` | `find_icon.py` com outra palavra, ou crie em `<deck>/icons.json` |
| `gráfico ... não encontrado` | criar `<deck>/charts/<nome>.json` |
| Lint diz "invade a margem/rodapé" | divida o slide ou corte texto (nunca reduza a fonte) |
| Lint diz "contraste" | trocar a classe de cor por uma do sistema (tabela de contraste em `design-rules.md` §1.4) |
| Playwright/Chromium não instala | usar `CHROME_PATH=/caminho/do/chrome`; se não der, entregar só o HTML e avisar |
| PDF pesado | `--compress` e fotos ≤ 1600px |
| Não sabe qual layout usar | tabela de decisão em `references/catalog.md` |
