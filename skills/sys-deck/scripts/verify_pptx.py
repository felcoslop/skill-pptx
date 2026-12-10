#!/usr/bin/env python3
"""Confere um .pptx exportado: nº de slides, proporção 16:9, imagem de fundo por slide e links clicáveis.

Uso:  python verify_pptx.py dist/deck.pptx [--slides N] [--links M] [--max-mb 25]
"""
import argparse, os, sys
from pptx import Presentation

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx"); ap.add_argument("--slides", type=int); ap.add_argument("--links", type=int)
    ap.add_argument("--max-mb", type=float, default=25)
    a = ap.parse_args()
    prs = Presentation(a.pptx)
    mb = os.path.getsize(a.pptx) / 1e6
    ok = True
    print(f"{a.pptx}: {len(prs.slides)} slides · {mb:.1f} MB")
    if abs(prs.slide_width / prs.slide_height - 16 / 9) > 0.01:
        print("ERRO: proporção não é 16:9"); ok = False
    total = 0
    for i, s in enumerate(prs.slides, 1):
        pics = [x for x in s.shapes if x.shape_type == 13]
        links = [x.click_action.hyperlink.address for x in s.shapes if x.click_action.hyperlink.address]
        if len(pics) != 1:
            print(f"ERRO: slide {i} tem {len(pics)} imagens (esperado 1)"); ok = False
        for u in links: print(f"  s{i:02d}  {u}")
        total += len(links)
    print(f"total de links: {total}")
    if a.slides is not None and a.slides != len(prs.slides): print(f"ERRO: esperava {a.slides} slides"); ok = False
    if a.links is not None and a.links != total: print(f"ERRO: esperava {a.links} links"); ok = False
    if mb > a.max_mb: print(f"ERRO: {mb:.1f} MB acima de {a.max_mb} MB (use --compress)"); ok = False
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
