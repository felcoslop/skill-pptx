#!/usr/bin/env python3
"""Exporta o deck HTML (dist/deck.html) para PDF 16:9 (1920×1080 px = 1440×810 pt) com
links clicáveis invisíveis, sem camadas de sombra (bug de cinza no iPhone) e opcionalmente comprimido.
Com --pptx gera também um .pptx 16:9 (slides como imagem em tela cheia + áreas clicáveis + texto do slide nas notas).

Uso:
  python export_pdf.py dist/deck.html --out dist/deck.pdf [--pptx dist/deck.pptx] [--links links.json] [--shots dist/png] [--compress]

Requisitos:  pip install playwright pypdf pikepdf pillow python-pptx   &&   playwright install chromium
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

def build_pptx(shots_dir, boxes, urls, texts, out, jpeg=False):
    """Um slide por imagem 1920×1080 em tela cheia; links viram retângulos transparentes clicáveis."""
    from pptx import Presentation
    from pptx.util import Emu
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.oxml.ns import qn
    from lxml import etree
    from PIL import Image
    EMU = 12192000 // PAGE_W_PX                     # 13,333 in de largura; 6350 EMU por px
    prs = Presentation(); prs.slide_width = Emu(PAGE_W_PX * EMU); prs.slide_height = Emu(PAGE_H_PX * EMU)
    blank = prs.slide_layouts[6]
    n = 0
    for i, text in enumerate(texts):
        png = os.path.join(shots_dir, f"slide-{i+1:02d}.png")
        img = png
        if jpeg:                                    # --compress: JPEG q85 deixa o arquivo bem menor
            img = png[:-4] + ".jpg"; Image.open(png).convert("RGB").save(img, "JPEG", quality=85, optimize=True)
        s = prs.slides.add_slide(blank)
        pic = s.shapes.add_picture(img, 0, 0, prs.slide_width, prs.slide_height)
        pic._element.nvPicPr.cNvPr.set("descr", text[:250])
        for b in [x for x in boxes if x["page"] == i]:
            x0 = max(0, b["x"] - PAD); y0 = max(0, b["y"] - PAD)
            x1 = min(PAGE_W_PX, b["x"] + b["w"] + PAD); y1 = min(PAGE_H_PX, b["y"] + b["h"] + PAD)
            r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(int(x0 * EMU)), Emu(int(y0 * EMU)),
                                   Emu(int((x1 - x0) * EMU)), Emu(int((y1 - y0) * EMU)))
            r.line.fill.background()
            r.fill.solid(); r.fill.fore_color.rgb = RGBColor(255, 255, 255)
            clr = r._element.spPr.find(qn("a:solidFill")).find(qn("a:srgbClr"))
            etree.SubElement(clr, qn("a:alpha")).set("val", "0")     # transparente, mas ainda clicável
            r.shadow.inherit = False
            r.click_action.hyperlink.address = urls.get(b["url"], b["url"]); n += 1
        s.notes_slide.notes_text_frame.text = text
    prs.save(out)
    return n

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html"); ap.add_argument("--out", required=True); ap.add_argument("--pptx")
    ap.add_argument("--links"); ap.add_argument("--shots"); ap.add_argument("--compress", action="store_true")
    a = ap.parse_args()
    import tempfile
    from playwright.sync_api import sync_playwright
    html_path = Path(a.html).resolve()
    lint(html_path.read_text(encoding="utf-8"))
    cfg = json.loads(Path(a.links).read_text(encoding="utf-8")) if a.links else {"urls": {}, "rules": []}
    raw = str(Path(a.out).with_suffix(".raw.pdf"))
    tmp_shots = tempfile.TemporaryDirectory() if (a.pptx and not a.shots) else None
    shots = a.shots or (tmp_shots.name if tmp_shots else None)
    texts = []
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
        if shots:
            os.makedirs(shots, exist_ok=True)
            texts = pg.evaluate(r"[...document.querySelectorAll('body > section')].map(s => s.innerText.replace(/\s*\n\s*/g, '\n').trim())")
            for i, s in enumerate(pg.query_selector_all("body > section")):
                s.screenshot(path=os.path.join(shots, f"slide-{i+1:02d}.png"), animations="disabled")
        pg.pdf(path=raw, width=f"{PAGE_W_PX}px", height=f"{PAGE_H_PX}px", print_background=True, prefer_css_page_size=True)
        b.close()
    n = attach_links(raw, a.out, boxes, cfg["urls"]); os.remove(raw)
    c = compress(a.out) if a.compress else 0
    size = os.path.getsize(a.out) / 1e6
    print(f"ok: {a.out}  {size:.1f} MB · {n} links" + (f" · {c} imagens recomprimidas" if a.compress else ""))
    if a.pptx:
        k = build_pptx(shots, boxes, cfg["urls"], texts, a.pptx, jpeg=a.compress)
        print(f"ok: {a.pptx}  {os.path.getsize(a.pptx) / 1e6:.1f} MB · {len(texts)} slides · {k} links")
    if tmp_shots: tmp_shots.cleanup()

if __name__ == "__main__":
    main()
