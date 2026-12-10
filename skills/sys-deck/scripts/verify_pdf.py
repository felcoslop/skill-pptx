#!/usr/bin/env python3
"""Confere o PDF final: páginas, tamanho, links (URI + página) e integridade.
Uso: python verify_pdf.py arquivo.pdf [--pages 11] [--links 29] [--max-mb 8]"""
import argparse, os, shutil, subprocess, sys
from pypdf import PdfReader

ap = argparse.ArgumentParser(); ap.add_argument("pdf")
ap.add_argument("--pages", type=int); ap.add_argument("--links", type=int); ap.add_argument("--max-mb", type=float, default=8.0)
a = ap.parse_args()
r = PdfReader(a.pdf); ok = True
mb = os.path.getsize(a.pdf) / 1e6
tot = 0
print(f"{a.pdf}: {len(r.pages)} páginas · {mb:.1f} MB")
for i, p in enumerate(r.pages, 1):
    ls = [x.get_object() for x in p.get("/Annots", []) if x.get_object().get("/Subtype") == "/Link"]
    tot += len(ls)
    for l in ls: print(f"  p{i:02d}  {l['/A']['/URI']}")
    w, h = float(p.mediabox.width), float(p.mediabox.height)
    if abs(w / h - 16 / 9) > 0.01: print(f"  AVISO p{i}: proporção {w:.0f}×{h:.0f} não é 16:9"); ok = False
print(f"total de links: {tot}")
if a.pages and len(r.pages) != a.pages: print(f"ERRO: esperava {a.pages} páginas"); ok = False
if a.links is not None and tot != a.links: print(f"ERRO: esperava {a.links} links"); ok = False
if mb > a.max_mb: print(f"AVISO: {mb:.1f} MB > {a.max_mb} MB — rode com --compress (apps de mensagem/e-mail podem falhar com arquivos grandes)"); ok = False
if shutil.which("qpdf"):
    res = subprocess.run(["qpdf", "--check", a.pdf], capture_output=True, text=True)
    print("qpdf:", "OK" if res.returncode == 0 else "PROBLEMAS\n" + res.stdout[-400:])
    ok &= res.returncode == 0
sys.exit(0 if ok else 1)
