#!/usr/bin/env python3
"""Gera imagens SVG nas cores do tema: fundos de capa/fecho/divisória, ilustrações abstratas e placeholders de foto.
Use quando NÃO houver foto real. Nunca baixe imagem da internet nem invente logo de cliente.

Uso:
  python make_image.py --kit <pasta-do-deck>                      # gera o kit padrão em <deck>/img/ (recomendado)
  python make_image.py --style waves --deck <deck> --out <deck>/img/bg-capa.svg [--w 1920 --h 1080] [--light] [--seed 3]
  python make_image.py --style placeholder --label "Fachada da obra" --deck <deck> --out <deck>/img/placeholder-fachada.svg --w 800 --h 450

Estilos: gradient, rings, grid, waves, skyline, diagonal, dots  (decorativos, sem texto)
         placeholder  (caixa tracejada com rótulo; é provisória: o lint reprova 'placeholder-*' na versão final)
Só cores opacas (nada de transparência): no PDF, transparência vira bloco cinza no iPhone.
O tema vem de --deck (lê deck.json) ou de --theme caminho/theme-x.css.
"""
import argparse, json, math, random, re, sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
STYLES = ["gradient", "rings", "grid", "waves", "skyline", "diagonal", "dots"]

def read_theme(path):
    css = Path(path).read_text(encoding="utf-8")
    return {k: v.upper() for k, v in re.findall(r"--([a-z0-9-]+):\s*(#[0-9a-fA-F]{6})\b", css)}

def find_theme(deck, theme):
    if theme: return Path(theme)
    if deck:
        root = Path(deck); ref = json.loads((root / "deck.json").read_text(encoding="utf-8")).get("theme", "themes/theme-referencia.css")
        for c in (Path(ref), root / ref, ASSETS / ref):
            if c.is_file(): return c
    sys.exit("informe --deck <pasta> ou --theme <arquivo.css>")

def mix(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb))

def palette(t, light):
    if light:
        return dict(base=t["bg"], mid=t["tint"], soft=mix(t["bg"], t["tint"], .5), line=t["line"], hi=t["accent"], ink=t["brand"])
    return dict(base=t["brand"], mid=t["brand-raised"], soft=mix(t["brand"], t["brand-raised"], .5), line=t["brand-line"], hi=t["accent"], ink=t["on-brand"])

def wrap(W, H, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice">'
            f'{defs}{body}</svg>')

def s_gradient(W, H, c, rnd):
    d = f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["base"]}"/><stop offset="1" stop-color="{c["mid"]}"/></linearGradient></defs>'
    b = (f'<rect width="{W}" height="{H}" fill="url(#g)"/>'
         f'<circle cx="{W * .84}" cy="{H * .18}" r="{H * .62}" fill="{c["soft"]}"/><circle cx="{W * .84}" cy="{H * .18}" r="{H * .4}" fill="{c["mid"]}"/>'
         f'<circle cx="{W * .84}" cy="{H * .18}" r="{H * .05}" fill="{c["hi"]}"/>')
    return wrap(W, H, b, d)

def s_rings(W, H, c, rnd):
    cx, cy = W * .78, H * .38; b = [f'<rect width="{W}" height="{H}" fill="{c["base"]}"/>']
    for k in range(1, 9): b.append(f'<circle cx="{cx}" cy="{cy}" r="{k * H * .13:.0f}" fill="none" stroke="{c["line"]}" stroke-width="3"/>')
    for k in rnd.sample(range(1, 9), 3):
        a = rnd.uniform(0, 6.28); r = k * H * .13
        b.append(f'<circle cx="{cx + r * math.cos(a):.0f}" cy="{cy + r * math.sin(a):.0f}" r="14" fill="{c["hi"]}"/>')
    return wrap(W, H, "".join(b))

def s_grid(W, H, c, rnd):
    st = 96; b = [f'<rect width="{W}" height="{H}" fill="{c["base"]}"/>']
    cols, rows = W // st + 1, H // st + 1
    for _ in range(int(cols * rows * .08)):
        b.append(f'<rect x="{rnd.randrange(cols) * st}" y="{rnd.randrange(rows) * st}" width="{st}" height="{st}" fill="{c["mid"]}"/>')
    for x in range(0, W + 1, st): b.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="{c["line"]}" stroke-width="2"/>')
    for y in range(0, H + 1, st): b.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{c["line"]}" stroke-width="2"/>')
    for _ in range(3): b.append(f'<rect x="{rnd.randrange(int(cols * .6), cols) * st + 36}" y="{rnd.randrange(rows) * st + 36}" width="24" height="24" fill="{c["hi"]}"/>')
    return wrap(W, H, "".join(b))

def s_waves(W, H, c, rnd):
    b = [f'<rect width="{W}" height="{H}" fill="{c["base"]}"/>']
    for k in range(5):
        y0 = H * (.42 + k * .13); amp = H * (.05 + k * .008); ph = rnd.uniform(0, 6.28); fr = rnd.uniform(1.2, 2.2)
        pts = " L".join(f"{x},{y0 + amp * math.sin(ph + fr * 6.28 * x / W):.1f}" for x in range(0, W + 41, 40))
        b.append(f'<path d="M{pts} L{W},{H} L0,{H} Z" fill="{mix(c["base"], c["mid"], .25 + k * .17)}"/>')
        if k == 2: b.append(f'<path d="M{pts}" fill="none" stroke="{c["hi"]}" stroke-width="5" stroke-linecap="round"/>')
    return wrap(W, H, "".join(b))

def s_skyline(W, H, c, rnd):
    b = [f'<rect width="{W}" height="{H}" fill="{c["base"]}"/>']; n = 22; bw = W / n
    hs = [rnd.uniform(.18, .62) for _ in range(n)]; top = sorted(range(n), key=lambda i: -hs[i])[:3]
    for i, h in enumerate(hs):
        b.append(f'<rect x="{i * bw + 4:.0f}" y="{H * (1 - h):.0f}" width="{bw - 8:.0f}" height="{H * h:.0f}" fill="{mix(c["base"], c["mid"], .35 + .5 * h)}"/>')
        b.append(f'<rect x="{i * bw + 4:.0f}" y="{H * (1 - h):.0f}" width="{bw - 8:.0f}" height="8" fill="{c["hi"] if i in top else c["line"]}"/>')
    return wrap(W, H, "".join(b))

def s_diagonal(W, H, c, rnd):
    b = [f'<rect width="{W}" height="{H}" fill="{c["base"]}"/>']; st = 140
    for k in range(-H // st, W // st + 3):
        x = k * st
        b.append(f'<polygon points="{x},0 {x + 70},0 {x + 70 - H * .6:.0f},{H} {x - H * .6:.0f},{H}" fill="{c["mid"] if k % 2 else c["soft"]}"/>')
    k = rnd.randrange(3, W // st)
    b.append(f'<polygon points="{k * st},0 {k * st + 14},0 {k * st + 14 - H * .6:.0f},{H} {k * st - H * .6:.0f},{H}" fill="{c["hi"]}"/>')
    return wrap(W, H, "".join(b))

def s_dots(W, H, c, rnd):
    st = 48; b = [f'<rect width="{W}" height="{H}" fill="{c["base"]}"/>']
    for x in range(st // 2, W, st):
        for y in range(st // 2, H, st):
            r = 3 + 7 * max(0, (x / W) - .35) * (1 - abs(y / H - .45))
            b.append(f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{c["line"] if r < 7 else c["soft"]}"/>')
    for _ in range(4): b.append(f'<circle cx="{rnd.randrange(int(W // st * .65), W // st) * st + st // 2}" cy="{rnd.randrange(2, H // st) * st + st // 2}" r="12" fill="{c["hi"]}"/>')
    return wrap(W, H, "".join(b))

def s_placeholder(W, H, t, label):
    icons = json.loads((ASSETS / "icons.json").read_text(encoding="utf-8"))
    ic = (f'<g transform="translate({W / 2 - 48},{H / 2 - 96}) scale(4)" fill="none" stroke="{t["muted"]}" stroke-width="1.8" '
          f'stroke-linecap="round" stroke-linejoin="round">{icons["image"]}</g>')
    f = "font-family=\"Arial, sans-serif\" text-anchor=\"middle\""
    b = (f'<rect width="{W}" height="{H}" fill="{t["tint"]}"/>'
         f'<rect x="6" y="6" width="{W - 12}" height="{H - 12}" rx="24" fill="none" stroke="{t["line-strong"]}" stroke-width="4" stroke-dasharray="20 14"/>{ic}'
         f'<text x="{W / 2}" y="{H / 2 + 60}" {f} font-size="32" font-weight="700" fill="{t["brand"]}">{label}</text>'
         f'<text x="{W / 2}" y="{H / 2 + 104}" {f} font-size="26" fill="{t["muted"]}">foto provisória: substituir antes de enviar</text>')
    return wrap(W, H, b)

DISPATCH = {"gradient": s_gradient, "rings": s_rings, "grid": s_grid, "waves": s_waves, "skyline": s_skyline, "diagonal": s_diagonal, "dots": s_dots}

def make(style, theme, W, H, light=False, seed=1, label=""):
    t = read_theme(theme)
    need = ["brand", "brand-raised", "brand-line", "accent", "on-brand", "bg", "tint", "line", "line-strong", "muted"]
    miss = [k for k in need if k not in t]
    if miss: sys.exit(f"tema sem as cores: {', '.join(miss)} (use #RRGGBB em todos os slots)")
    if style == "placeholder": return s_placeholder(W, H, t, label or "Foto")
    return DISPATCH[style](W, H, palette(t, light), random.Random(seed))

KIT = [  # nome, estilo, largura, altura, claro, seed
    ("bg-capa.svg", "rings", 1920, 1080, False, 2),
    ("bg-final.svg", "dots", 1920, 1080, False, 4),
    ("bg-secao.svg", "grid", 1920, 1080, False, 5),
    ("media-1.svg", "gradient", 800, 792, False, 1),
    ("media-2.svg", "skyline", 800, 792, False, 7),
    ("media-3.svg", "diagonal", 800, 792, True, 3),
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", choices=STYLES + ["placeholder"]); ap.add_argument("--deck"); ap.add_argument("--theme")
    ap.add_argument("--out"); ap.add_argument("--w", type=int, default=1920); ap.add_argument("--h", type=int, default=1080)
    ap.add_argument("--light", action="store_true"); ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--label", default=""); ap.add_argument("--kit")
    a = ap.parse_args()
    if a.kit:
        theme = find_theme(a.kit, a.theme); out = Path(a.kit) / "img"; out.mkdir(exist_ok=True)
        for name, st, w, h, light, seed in KIT:
            (out / name).write_text(make(st, theme, w, h, light, seed), encoding="utf-8"); print("ok:", out / name)
        return
    if not a.style or not a.out: sys.exit(__doc__)
    theme = find_theme(a.deck, a.theme)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(make(a.style, theme, a.w, a.h, a.light, a.seed, a.label), encoding="utf-8"); print("ok:", a.out)

if __name__ == "__main__":
    main()
