#!/usr/bin/env python3
"""Confere contraste (WCAG) dos pares texto/fundo de um tema.
Uso: python check_contrast.py themes/theme-x.css
Sai com código 1 se algum par obrigatório falhar."""
import re, sys
from pathlib import Path

def parse(path):
    t = Path(path).read_text(encoding="utf-8")
    return {k: v.upper() for k, v in re.findall(r"--([a-z0-9-]+):\s*(#[0-9a-fA-F]{6})", t)}

def lum(h):
    r, g, b = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

# (texto, fundo, mínimo, descrição)
PAIRS = [
 ("brand", "bg", 4.5, "título/texto forte sobre fundo claro"),
 ("brand", "surface", 4.5, "texto forte em card"),
 ("body", "bg", 4.5, "parágrafo sobre fundo claro"),
 ("body", "surface", 4.5, "parágrafo em card"),
 ("muted", "bg", 4.5, "legenda sobre fundo claro"),
 ("muted", "surface", 4.5, "legenda em card"),
 ("secondary", "bg", 4.5, "eyebrow sobre fundo claro"),
 ("on-brand", "brand", 4.5, "texto principal sobre escuro"),
 ("on-brand-2", "brand", 4.5, "texto secundário sobre escuro"),
 ("on-brand-3", "brand", 4.5, "legenda sobre escuro"),
 ("on-brand-4", "brand", 4.5, "rótulo fraco sobre escuro"),
 ("accent", "brand", 3.0, "número/ícone destaque sobre escuro (texto grande ≥ 44px: 3:1)"),
 ("on-accent", "accent", 4.5, "texto sobre botão/faixa de destaque"),
 ("on-accent-2", "accent", 4.5, "rótulo sobre botão de destaque"),
 ("accent", "brand-raised", 3.0, "ícone destaque na caixa de ícone"),
]

def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    c = parse(sys.argv[1]); bad = 0
    for fg, bg, need, why in PAIRS:
        if fg not in c or bg not in c:
            print(f"?  {fg} / {bg}: token ausente"); bad += 1; continue
        r = ratio(c[fg], c[bg]); ok = r >= need
        bad += (not ok)
        print(f"{'OK ' if ok else 'FALHA'} {r:5.2f}:1 (mín {need})  --{fg} em --{bg}  — {why}")
    print("\nTudo certo." if not bad else f"\n{bad} par(es) com problema: ajuste os tokens (escureça/clareie) e rode de novo.")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
