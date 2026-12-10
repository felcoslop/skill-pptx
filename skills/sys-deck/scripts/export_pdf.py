#!/usr/bin/env python3
"""Exporta o deck HTML (dist/deck.html) para PDF 16:9 (1920×1080 px = 1440×810 pt) com
links clicáveis invisíveis, sem camadas de sombra (bug de cinza no iPhone) e opcionalmente comprimido.

Uso:
  python export_pdf.py dist/deck.html --out dist/deck.pdf [--links links.json] [--shots dist/png] [--compress]

Requisitos:  pip install playwright pypdf pikepdf pillow   &&   playwright install chromium
  (ou use o Chrome instalado: export CHROME_PATH=/caminho/do/chrome)

links.json:
{
  "urls":  {"site": "https://exemplo.com.br/", "ig": "https://instagram.com/x/", "tel": "tel:+5500000000000"},
  "rules": [
    {"slide": "capa", "selector": ".lk-tel",  "url": "tel"},
    {"slide": "*",    "selector": ".footer-txt", "url": "site"},
    {"slide": "contato", "selector": ".ct", "nth": 0, "url": "https://wa.me/..."}
  ]
}
  slide = id do <section>, ou "*" para todos. nth (opcional) = qual elemento do seletor (0 = primeiro).
  url = chave de "urls" ou uma URL literal (https:, tel:, mailto:).
"""
import argparse, json, os, re, sys, io
from pathlib import Path

PAD = 6          # px de folga em volta da área clicável
SCALE = 0.75     # px -> pt
PAGE_W_PX, PAGE_H_PX = 1920, 1080

def lint(html):
    """Avisa sobre CSS que vira camada de transparência (SMask) e aparece como bloco cinza no iPhone."""
    bad = []
    for pat, why in [(r"box-shadow\s*:\s*(?!none)", "box-shadow"), (r"text-shadow\s*:\s*(?!none)", "text-shadow"),
                     (r"backdrop-filter", "backdrop-filter"), (r"filter\s*:\s*[^;]*blur", "filter: blur"),
                     (r"mix-blend-mode", "mix-blend-mode")]:
        if re.search(pat, html): bad.append(why)
    if bad:
        print("AVISO iOS: o CSS usa " + ", ".join(bad) + ". No PDF isso vira camada de transparência e o "
              "iPhone/Safari mostra blocos cinza. Remova (use bordas e gradientes opacos).", file=sys.stderr)

def collect(page, rules):
    js = """
    (rules) => {
      const out = [];
      const secs = [...document.querySelectorAll('body > section')];
      secs.forEach((s, i) => {
        const sb = s.getBoundingClientRect();
        for (const r of rules) {
          if (r.slide !== '*' && r.slide !== s.id) continue;
          const els = [...s.querySelectorAll(r.selector)];
          const list = (r.nth === undefined || r.nth === null) ? els : [els[r.nth]];
          for (const el of list) {
            if (!el) continue;
            const b = el.getBoundingClientRect();
            if (!b.width || !b.height) continue;
            out.push({page: i, id: s.id, url: r.url, x: b.left - sb.left, y: b.top - sb.top, w: b.width, h: b.height});
          }
        }
      });
      return out;
    }"""
    return page.evaluate(js, rules)

def attach_links(pdf_in, pdf_out, boxes, urls):
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import ArrayObject, DictionaryObject, FloatObject, NameObject, NumberObject, TextStringObject
    import pikepdf
    r = PdfReader(pdf_in); w = PdfWriter(); w.append(r)
    n = 0
    for b in boxes:
        url = urls.get(b["url"], b["url"])
        x0 = max(0, b["x"] - PAD) * SCALE; x1 = min(PAGE_W_PX, b["x"] + b["w"] + PAD) * SCALE
        y_top = max(0, b["y"] - PAD); y_bot = min(PAGE_H_PX, b["y"] + b["h"] + PAD)
        y0 = (PAGE_H_PX - y_bot) * SCALE; y1 = (PAGE_H_PX - y_top) * SCALE
        ann = DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"), NameObject("/Subtype"): NameObject("/Link"),
            NameObject("/Rect"): ArrayObject([FloatObject(x0), FloatObject(y0), FloatObject(x1), FloatObject(y1)]),
            NameObject("/Border"): ArrayObject([NumberObject(0), NumberObject(0), NumberObject(0)]),
            NameObject("/F"): NumberObject(4),
            NameObject("/A"): DictionaryObject({NameObject("/S"): NameObject("/URI"), NameObject("/URI"): TextStringObject(url)}),
        })
        w.add_annotation(page_number=b["page"], annotation=ann); n += 1
    tmp = str(pdf_out) + ".tmp.pdf"
    with open(tmp, "wb") as f: w.write(f)
    with pikepdf.open(tmp) as p:      # regrava com xref limpo (evita aviso "Object count exceeds trailer size")
        p.save(pdf_out, object_stream_mode=pikepdf.ObjectStreamMode.generate, compress_streams=True)
    os.remove(tmp)
    return n

def compress(pdf_path, max_w=1400, q=78):
    """Recomprime imagens opacas (sem SMask) em JPEG. Reduz bastante o tamanho de decks com fotos."""
    import pikepdf
    from pikepdf import PdfImage
    from PIL import Image
    changed = 0
    with pikepdf.open(pdf_path, allow_overwriting_input=True) as pdf:
        seen = set()
        for page in pdf.pages:
            xo = page.get("/Resources", {}).get("/XObject", {})
            for name, obj in list(xo.items()):
                if obj.get("/Subtype") != "/Image" or obj.objgen in seen: continue
                seen.add(obj.objgen)
                if "/SMask" in obj or "/Mask" in obj: continue
                try:
                    im = PdfImage(obj).as_pil_image().convert("RGB")
                    if im.width > max_w: im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
                    buf = io.BytesIO(); im.save(buf, "JPEG", quality=q, optimize=True)
                    new = buf.getvalue()
                    if len(new) >= len(obj.read_raw_bytes()): continue
                    obj.write(new, filter=pikepdf.Name.DCTDecode)
                    obj.Width, obj.Height = im.width, im.height
                    obj.ColorSpace = pikepdf.Name.DeviceRGB; obj.BitsPerComponent = 8
                    for k in ("/DecodeParms", "/Decode"):
                        if k in obj: del obj[k]
                    changed += 1
                except Exception as e:
                    print(f"  (imagem {name} ignorada: {e})", file=sys.stderr)
        pdf.save(pdf_path + ".c", object_stream_mode=pikepdf.ObjectStreamMode.generate, compress_streams=True)
    os.replace(pdf_path + ".c", pdf_path)
    return changed

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html"); ap.add_argument("--out", required=True)
    ap.add_argument("--links"); ap.add_argument("--shots"); ap.add_argument("--compress", action="store_true")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    html_path = Path(a.html).resolve()
    lint(html_path.read_text(encoding="utf-8"))
    cfg = json.loads(Path(a.links).read_text(encoding="utf-8")) if a.links else {"urls": {}, "rules": []}
    raw = str(Path(a.out).with_suffix(".raw.pdf"))
    with sync_playwright() as p:
        kw = {}
        if os.environ.get("CHROME_PATH"): kw["executable_path"] = os.environ["CHROME_PATH"]
        b = p.chromium.launch(**kw)
        ctx = b.new_context(viewport={"width": PAGE_W_PX, "height": PAGE_H_PX}, device_scale_factor=1)
        pg = ctx.new_page()
        pg.goto(html_path.as_uri(), wait_until="networkidle")
        pg.emulate_media(media="print")
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(400)
        boxes = collect(pg, cfg["rules"])
        if a.shots:
            os.makedirs(a.shots, exist_ok=True)
            for i, s in enumerate(pg.query_selector_all("body > section")):
                s.screenshot(path=os.path.join(a.shots, f"slide-{i+1:02d}.png"), animations="disabled")
        pg.pdf(path=raw, width=f"{PAGE_W_PX}px", height=f"{PAGE_H_PX}px", print_background=True, prefer_css_page_size=True)
        b.close()
    n = attach_links(raw, a.out, boxes, cfg["urls"]); os.remove(raw)
    c = compress(a.out) if a.compress else 0
    size = os.path.getsize(a.out) / 1e6
    print(f"ok: {a.out}  {size:.1f} MB · {n} links" + (f" · {c} imagens recomprimidas" if a.compress else ""))

if __name__ == "__main__":
    main()
