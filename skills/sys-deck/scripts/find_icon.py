#!/usr/bin/env python3
"""Acha o ícone certo para um conceito (busca por palavra-chave em português ou inglês).

Uso:
  python find_icon.py prazo entrega            # sugere ícones para "prazo entrega"
  python find_icon.py --list                   # lista todos os nomes
  python find_icon.py --sheet icons.png        # gera uma folha de contato (PNG) com todos os ícones e nomes
  python find_icon.py crescimento --deck <pasta-do-deck>   # inclui também <deck>/icons.json

Use o nome encontrado nos slides assim:  {{icon:trend-up}}  ou  {{icon:trend-up:40}}
Não achou? Veja references/icons.md ("Criar um ícone novo").
"""
import argparse, json, sys, unicodedata
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FALLBACK = ["check-circle", "target", "sparkles", "layers", "star"]

def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()

def load(deck):
    icons = json.loads((ASSETS / "icons.json").read_text(encoding="utf-8"))
    kw = json.loads((ASSETS / "icon-keywords.json").read_text(encoding="utf-8"))
    if deck:
        extra = Path(deck) / "icons.json"
        if extra.is_file():
            more = json.loads(extra.read_text(encoding="utf-8")); icons.update(more)
            for k in more: kw.setdefault(k, [k])
    return icons, kw

def search(words, icons, kw):
    words = [norm(w) for w in words if w.strip()]
    ranked = []
    for name in icons:
        keys = [norm(k) for k in kw.get(name, [])] + [name]
        score = 0
        for w in words:
            if w in keys: score += 3
            elif any(k.startswith(w) or w.startswith(k) for k in keys if len(k) >= 4 and len(w) >= 4): score += 2
            elif any(w in k for k in keys if len(w) >= 4): score += 1
        if score: ranked.append((score, name))
    ranked.sort(key=lambda x: (-x[0], x[1]))
    return ranked

def sheet(icons, out):
    from playwright.sync_api import sync_playwright
    cells = "".join(
        f'<div class="c"><svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#012667" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round">{m}</svg><span>{n}</span></div>' for n, m in icons.items())
    html = ("<html><body style='margin:0;padding:24px;font-family:Arial;background:#fff'>"
            "<style>.g{display:grid;grid-template-columns:repeat(10,1fr);gap:18px}.c{display:flex;flex-direction:column;align-items:center;gap:6px}"
            "span{font-size:12px;color:#333}</style><div class='g'>" + cells + "</div></body></html>")
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1500, "height": 400}); pg.set_content(html)
        pg.screenshot(path=out, full_page=True); b.close()
    print(f"ok: {out} ({len(icons)} ícones)")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("words", nargs="*"); ap.add_argument("--list", action="store_true")
    ap.add_argument("--sheet"); ap.add_argument("--deck"); ap.add_argument("--top", type=int, default=6)
    a = ap.parse_args()
    icons, kw = load(a.deck)
    if a.sheet: return sheet(icons, a.sheet)
    if a.list or not a.words:
        print(", ".join(sorted(icons))); return
    ranked = search(a.words, icons, kw)[: a.top]
    if not ranked:
        print(f"nenhum ícone para: {' '.join(a.words)}")
        print("tente um sinônimo ou o conceito mais amplo (ex.: 'prazo' -> 'tempo'). Genéricos seguros: " + ", ".join(FALLBACK))
        print("ou crie um novo: references/icons.md"); sys.exit(1)
    for score, name in ranked:
        print(f"{name:18} {{{{icon:{name}}}}}   ({' '.join(kw.get(name, [])[:6])})")

if __name__ == "__main__":
    main()
