# Bug dos blocos cinza no iPhone (e como evitar)

**Sintoma:** no iPhone (Arquivos, Mensagens, Safari), atrás de alguns cards, chips de logo ou prévia de vídeo aparece um retângulo
cinza "quebrado". No desktop está tudo bem.

**Causa:** `box-shadow` e `text-shadow` com desfoque são gravados pelo Chromium no PDF como imagem com máscara de transparência
(`/SMask`). O renderizador do iOS desenha essa máscara como bloco cinza. O mesmo vale para `backdrop-filter`, `filter: blur()` e
`mix-blend-mode`.

**Regra:** nenhum desses no CSS do deck. Profundidade com: fundo de card diferente do fundo do slide, borda de 2px (`--line`),
gradientes opacos (scrim) sobre fotos, e contraste. O `export_pdf.py` imprime um AVISO se encontrar essas propriedades.

**Como diagnosticar um PDF pronto:** conte as imagens com máscara por página:

```python
import pikepdf
for i, pg in enumerate(pikepdf.open("deck.pdf").pages, 1):
    xo = pg.get("/Resources", {}).get("/XObject", {})
    print(i, sum(1 for o in xo.values() if o.get("/Subtype") == "/Image" and "/SMask" in o))
```
Páginas com muitas máscaras e **sem** logo PNG transparente são suspeitas. Rasterize com `pdftoppm -r 60` e compare com o PNG do navegador.
Logos PNG com transparência real também geram SMask — isso é normal; o problema são sombras.

**Compressão:** `--compress` não toca em imagens com SMask (preserva a transparência das logos).
