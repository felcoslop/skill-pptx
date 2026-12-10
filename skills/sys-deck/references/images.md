# Imagens, logos e QR code

## Árvore de decisão (siga na ordem)

1. **A pessoa forneceu foto/arquivo?** Use. Prepare (abaixo) e coloque em `<deck>/img/`.
2. **Não há foto, mas o slot é decorativo** (capa, fecho, divisória, imagem ao lado de texto)? **Gere uma ilustração** com `make_image.py`. Fica no tema, sem direitos autorais.
3. **O slot exige foto real** (obra, fachada, produto, pessoa, case)? Gere um **placeholder provisório**, avise a pessoa exatamente quais fotos faltam
   e **não entregue a versão final** (o lint `--final` reprova `placeholder-*`).
4. **Nunca**: baixar imagem da internet, usar link externo de imagem, gerar foto "realista" falsa de pessoa/obra/cliente, inventar logo.

## Gerar imagens (comando único)

```bash
python scripts/make_image.py --kit <pasta-do-deck>        # cria 6 imagens em <deck>/img/: bg-capa, bg-final, bg-secao, media-1..3
```
Imagens avulsas:
```bash
python scripts/make_image.py --style rings --deck <deck> --out <deck>/img/bg-capa.svg            # 1920x1080, escuro
python scripts/make_image.py --style skyline --deck <deck> --out <deck>/img/media-2.svg --w 800 --h 792
python scripts/make_image.py --style diagonal --light --deck <deck> --out <deck>/img/media-3.svg --w 800 --h 792
python scripts/make_image.py --style placeholder --label "Fachada da obra" --deck <deck> --out <deck>/img/placeholder-fachada.svg --w 569 --h 320
```
Estilos: `gradient` (suave) · `rings` (círculos concêntricos) · `grid` (malha técnica) · `waves` · `skyline` (barras) · `diagonal` · `dots`.
`--seed N` muda a variação; `--light` usa as cores claras do tema. As imagens usam só as cores do tema (trocou o tema, gere de novo).

Qual estilo para qual slot (padrão do kit):

| Slot | Arquivo | Estilo | Observação |
|---|---|---|---|
| Capa | `bg-capa.svg` | `rings` | texto à esquerda, elemento gráfico à direita |
| Fecho | `bg-final.svg` | `dots` | acentos só à direita, longe do texto |
| Divisória | `bg-secao.svg` | `grid` | acentos só à direita |
| Imagem ao lado de texto | `media-1..3.svg` | `gradient` / `skyline` / `diagonal` | 800×792, alterne entre slides |

Uso no slide (fundo cheio):
```html
<img class="bleed" src="img/bg-capa.svg" alt="">     <!-- alt vazio: imagem decorativa -->
```
Uso ao lado de texto: `<img class="media-img" src="img/media-1.svg" alt="Ilustração abstrata">`.

## Preparar foto real

- Proporção **16:9** (recorte antes); largura **1600px** para foto de card/capa (1920 se for fundo cheio); JPEG qualidade ~80%. Alvo ≤ 400 KB por foto.
- Nome sem acento nem espaço: `foto-obra-01.jpg`. Pasta `img/`. Sempre com `alt` descritivo ("Usina solar de 54 kWp no telhado do galpão").
- Em fundo cheio (capa/fecho), mantenha o assunto fora da área do texto (esquerda); o scrim escurece a foto para o texto ter contraste.
- Foto com pessoas: só com autorização de uso. Dado de cliente de outro projeto não entra aqui.
- Card de foto com texto por cima: use `.obra` (foto + `.obra-scrim` + `.obra-info`). Texto sem scrim sobre foto reprova no contraste.

## Logos

- Logo do cliente/empresa só se a pessoa forneceu o arquivo (preferir SVG ou PNG transparente). Fica em `<deck>/logo/`.
- Dentro de **chip** de tamanho fixo (`.logo-chip`, 132×64) com fundo que contraste com a logo: logo escura → chip claro; logo clara → chip escuro.
- Sem arquivo de logo: use **monograma** (`.chip-mono` com 1–2 letras) ou o nome em texto (`.logo-cell`). **Nunca desenhe ou "imite" uma logo.**
- Marca da própria empresa no rodapé: `<p class="wordmark">NOME</p>` até existir logo; depois troque por `<img class="footer-logo">`.

## QR code

```bash
python scripts/make_qr.py "https://wa.me/5531999999999?text=Ol%C3%A1" <deck>/img/qr-whatsapp.png
```
Confere se o QR é legível (decodifica de volta) antes de salvar. Use `.qr-card` (slide de contato) ou `.dep-qr`. Legenda explica para onde leva ("Fale no WhatsApp").

## Checklist de imagens

- [ ] Toda `<img>` tem `alt` (descritivo ou `""`) e o arquivo existe.
- [ ] Nenhum arquivo `placeholder-*` na versão final.
- [ ] Capa e fecho com o mesmo estilo visual. Imagens de slides vizinhos não se repetem.
- [ ] Texto sobre imagem tem scrim; o lint de contraste passou.
- [ ] Nenhuma imagem baixada da internet, nenhum logo inventado.
