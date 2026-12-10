# Checklist de qualidade (antes de entregar)

**Conteúdo**
- [ ] Nenhum `[placeholder]`, "Lorem", "TODO" ou dado inventado (`grep -R "\[" slides/ | grep -v "{{"`).
- [ ] Números conferem com a fonte (kWp, módulos, cidades…); nomes e acentos corretos.
- [ ] Depoimentos são falas reais, com quem fala identificado.

**Automático (rode primeiro)**
- [ ] `python scripts/lint_deck.py <deck>` com **0 erros**; na entrega, `--final` com 0 erros.

**Design**
- [ ] Um título por slide, eyebrow acima; nada abaixo de 24px; só tamanhos 96/64/40/28/24.
- [ ] Margens 128; nada passa de y=920 além da linha do rodapé; nada cortado nas bordas.
- [ ] Fotos todas na mesma proporção por grupo; logos em chips de mesmo tamanho; contraste logo×chip ok.
- [ ] Sem sombra/blur/backdrop-filter (`export_pdf.py` avisa); nenhum `#hex` fora de logos de clientes.
- [ ] `check_contrast.py` passa para o tema.
- [ ] Olhei **cada** slide renderizado (PNG), inclusive quebras de linha em títulos longos.
- [ ] Todo card, serviço, número e passo tem ícone (`find_icon.py`); nenhum emoji.
- [ ] Gráficos vêm de `charts/*.json` com dado real e fonte; um gráfico por slide; título do slide é a conclusão.
- [ ] Nenhuma imagem baixada da internet, nenhum logo inventado, nenhum `placeholder-*` na versão final.
- [ ] Todo slide de conteúdo tem rodapé com número; capa, divisória e fecho não.

**Saída**
- [ ] PDF com a mesma contagem de páginas dos slides; links clicáveis conferidos (`verify_pdf.py`).
- [ ] Tamanho do PDF razoável (≤ 6–8 MB para enviar por WhatsApp/e-mail; senão `--compress`).
- [ ] Abri o PDF no celular (iPhone/Android): sem blocos cinza, links funcionam.
- [ ] PPTX com a mesma contagem de slides e links (`verify_pptx.py`); abri no PowerPoint/Keynote/Google Slides e os links funcionam.
- [ ] Tamanho do PPTX razoável (≤ 25 MB; senão `--compress`). O texto do `.pptx` não é editável: ajustes são feitos no HTML.
