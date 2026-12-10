#!/usr/bin/env python3
"""Monta o deck: junta tema + base.css + slides/*.html em UM arquivo dist/deck.html.

Uso:
  python build_deck.py <pasta-do-deck> [--theme caminho/theme-x.css] [--export]

<pasta-do-deck> contém:
  deck.json          {"title","lang","theme","fonts","order":[ids...]}
  slides/<id>.html   um <section id="<id>" class="..."> por arquivo
  img/ logo/ ...     imagens usadas (caminhos relativos à pasta do deck)

Atalhos nos slides:
  {{icon:nome}}  ou  {{icon:nome:40}}   -> SVG de traço (assets/icons.json), cor = currentColor
  {{n}}                                  -> número do slide com 2 dígitos (rodapé)
  {{chart:nome}}                         -> gráfico SVG gerado de <deck>/charts/nome.json (ver make_chart.py)
Com --export (ou --pdf) chama export_pdf.py e gera PDF + PPTX em dist/.
"""
import json, re, sys, argparse, subprocess
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_chart

PAGE_CSS = """
* { margin: 0; }
html { background: #1b1b1f; }
body { font: 32px/1.2 sans-serif; }
section { position: relative; isolation: isolate; width: 1920px; height: 1080px; overflow: hidden; box-sizing: border-box; }
aside { display: none !important; }
h1 { font-size: 96px; font-weight: 700; } h2 { font-size: 64px; font-weight: 700; } h3 { font-size: 44px; font-weight: 600; }
.bleed, .scrim-cover, .scrim-close, .scrim-team { z-index: -1; }
.split, .grow { min-height: 0; }
@media screen {
  body { display: flex; flex-direction: column; align-items: center; gap: 24px; padding: 24px 0; }
  section { zoom: var(--z, 1); flex-shrink: 0; }
}
@media print {
  @page { size: 1920px 1080px; margin: 0; }
  html { background: none; } body { display: block; padding: 0; }
  section { zoom: 1; break-after: page; }
  .anim { animation: none !important; }
  * { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
}
"""
FIT_JS = """<script>
function fit(){document.documentElement.style.setProperty('--z',Math.min(1,innerWidth/1944))}
addEventListener('resize',fit);fit();
addEventListener('keydown',e=>{const s=[...document.querySelectorAll('section')];
const i=s.findIndex(x=>x.getBoundingClientRect().bottom>innerHeight*0.4);
if(['ArrowRight','ArrowDown','PageDown',' '].includes(e.key)){e.preventDefault();(s[i+1]||s[i]).scrollIntoView({behavior:'smooth',block:'center'})}
if(['ArrowLeft','ArrowUp','PageUp'].includes(e.key)){e.preventDefault();(s[i-1]||s[i]).scrollIntoView({behavior:'smooth',block:'center'})}});
</script>"""

def icon_svg(paths, name, size):
    s = size / 24
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}" aria-hidden="true">'
            f'<g transform="scale({s:.4f})" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round">{paths}</g></svg>')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck"); ap.add_argument("--theme"); ap.add_argument("--export", "--pdf", dest="export", action="store_true")
    a = ap.parse_args()
    root = Path(a.deck).resolve()
    cfg = json.loads((root / "deck.json").read_text(encoding="utf-8"))
    theme_ref = a.theme or cfg.get("theme", "themes/theme-referencia.css")
    cands = [Path(theme_ref), root / theme_ref, ASSETS / theme_ref]
    theme = next((c for c in cands if c.is_file()), None)
    if not theme: sys.exit(f"tema não encontrado: {theme_ref}")
    icons = {}
    extra = root / "icons.json"
    icons.update(json.loads((ASSETS / "icons.json").read_text(encoding="utf-8")))
    if extra.is_file(): icons.update(json.loads(extra.read_text(encoding="utf-8")))

    body = []
    for n, sid in enumerate(cfg["order"], 1):
        h = (root / "slides" / f"{sid}.html").read_text(encoding="utf-8")
        if f'id="{sid}"' not in h: sys.exit(f"slides/{sid}.html: o <section> precisa ter id=\"{sid}\"")
        h = h.replace("{{n}}", f"{n:02d}")
        def rep(m):
            name, size = m.group(1), int(m.group(2) or 40)
            if name not in icons: sys.exit(f"ícone desconhecido: {name} (veja assets/icons.json)")
            return icon_svg(icons[name], name, size)
        h = re.sub(r"\{\{icon:([a-z0-9-]+)(?::(\d+))?\}\}", rep, h)
        def chart(m):
            f = root / "charts" / f"{m.group(1)}.json"
            if not f.is_file(): sys.exit(f"slides/{sid}.html: gráfico '{m.group(1)}' não encontrado (crie {f.relative_to(root)})")
            return make_chart.render(json.loads(f.read_text(encoding="utf-8")))
        h = re.sub(r"\{\{chart:([a-z0-9_-]+)\}\}", chart, h)
        body.append(h)

    fonts = cfg.get("fonts", "")
    font_link = f'<link rel="stylesheet" href="{fonts}">' if fonts else ""
    css = theme.read_text(encoding="utf-8") + "\n" + (ASSETS / "base.css").read_text(encoding="utf-8")
    extra_css = root / "deck.css"
    if extra_css.is_file(): css += "\n" + extra_css.read_text(encoding="utf-8")
    html = (f'<!doctype html><html lang="{cfg.get("lang","pt-BR")}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{cfg.get("title","Deck")}</title>'
            f'<base href="../">{font_link}<style>{PAGE_CSS}\n{css}</style></head><body>\n'
            + "\n".join(body) + f"\n{FIT_JS}</body></html>")
    out = root / "dist"; out.mkdir(exist_ok=True)
    (out / "deck.html").write_text(html, encoding="utf-8")
    print(f"ok: {out/'deck.html'}  ({len(body)} slides, tema {theme.name})")
    if a.export:
        exp = SKILL / "scripts" / "export_pdf.py"
        links = root / "links.json"
        cmd = [sys.executable, str(exp), str(out / "deck.html"), "--out", str(out / f"{cfg.get('slug','deck')}.pdf"),
               "--pptx", str(out / f"{cfg.get('slug','deck')}.pptx")]
        if links.is_file(): cmd += ["--links", str(links)]
        subprocess.check_call(cmd)

if __name__ == "__main__":
    main()
