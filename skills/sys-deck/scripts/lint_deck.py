#!/usr/bin/env python3
"""Confere o deck contra as regras do sistema e diz exatamente o que corrigir. Rode ANTES de exportar.

Uso:
  python lint_deck.py <pasta-do-deck>            # monta o deck e confere (modo produção: placeholder = aviso)
  python lint_deck.py <pasta-do-deck> --final    # modo entrega: placeholder, "ACME", foto provisória = ERRO
  python lint_deck.py <pasta-do-deck> --no-build # usa o dist/deck.html que já existe

Verifica (cada item vira ERRO ou AVISO com o slide e o elemento):
  texto < 24px · texto fora das margens de 128px ou invadindo o rodapé · conteúdo que passa de 1080px · texto cortado
  contraste de texto (4,5:1; 3:1 acima de 44px) · tamanhos fora da escala 96/64/40/28/24 · #hex solto · sombra/blur
  imagem quebrada, sem alt ou provisória · {{...}} sem resolver · slide denso demais · título longo demais
Saída: lista por slide; código de saída 1 se houver ERRO (então corrija e rode de novo).
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

SCALE_OK = {24, 28, 32, 40, 48, 64, 96}      # 32 e 48 só existem nas marcas em texto (.wordmark)
FINAL_PATTERNS = [(r"\[[^\]\n]{1,40}\]", "texto entre colchetes (placeholder)"), (r"lorem", "Lorem ipsum"), (r"\bTODO\b", "TODO"),
                  (r"0{2} 0{5}-0{4}|00000-0000", "telefone de exemplo"), (r"\bACME\b|acme\.com", "marca de exemplo ACME"),
                  (r"Nome Sobrenome|Cliente [A-H]\b", "nome de exemplo"), (r"R\$ 00 mil", "valor de exemplo")]

JS = r"""
() => {
  const out = [], W = 1920, H = 1080, M = 128;
  const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
  const lum = c => 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  const parse = s => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return {r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1}; };
  const bgOf = el => { for (let e = el; e && e.nodeType === 1; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor); if (c && c.a >= 0.5) return c; } return null; };
  const name = el => el.tagName.toLowerCase() + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/)[0] : '');
  const short = t => { t = t.replace(/\s+/g, ' ').trim(); return t.length > 40 ? t.slice(0, 37) + '...' : t; };
  const seen = new Set();
  document.querySelectorAll('body > section').forEach(s => {
    const id = s.id, sb = s.getBoundingClientRect(), hasBleed = !!s.querySelector('.bleed');
    const limit = s.classList.contains('pad-foot') ? H - 160 : H - M;
    if (seen.has(id)) out.push({slide: id, level: 'ERRO', msg: 'id de slide repetido'}); seen.add(id);
    if (s.scrollHeight > s.clientHeight + 1) out.push({slide: id, level: 'ERRO', msg: `conteúdo passa de 1080px (${s.scrollHeight}px): divida o slide ou corte texto`});
    let words = 0;
    s.querySelectorAll('*').forEach(el => {
      if (['SCRIPT', 'STYLE', 'TITLE'].includes(el.tagName)) return;
      const own = [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim()).map(n => n.textContent).join(' ').trim();
      if (!own) return;
      const cs = getComputedStyle(el), r = el.getBoundingClientRect(), inSvg = !!el.closest('svg'), inFoot = !!el.closest('.footer');
      const x1 = r.right - sb.left, y1 = r.bottom - sb.top, fs = parseFloat(cs.fontSize);
      const tag = `${name(el)} "${short(own)}"`;
      if (!inFoot) words += own.split(/\s+/).length;
      if (fs < 24) out.push({slide: id, level: 'ERRO', msg: `${tag}: fonte ${fs}px (mínimo 24px)`});
      else if (!inSvg && !SCALE_OK_.has(Math.round(fs))) out.push({slide: id, level: 'AVISO', msg: `${tag}: fonte ${fs}px fora da escala 96/64/40/28/24`});
      if (r.width && !inFoot) {
        if (y1 > H + 1 || x1 > W + 1) out.push({slide: id, level: 'ERRO', msg: `${tag}: fora do slide (x=${Math.round(x1)}, y=${Math.round(y1)})`});
        else if (!inSvg && y1 > limit + 2 && !el.closest('.bleed')) out.push({slide: id, level: 'ERRO', msg: `${tag}: invade a margem/rodapé (termina em y=${Math.round(y1)}, limite ${limit})`});
        else if (!inSvg && x1 > W - M + 2) out.push({slide: id, level: 'ERRO', msg: `${tag}: passa da margem direita (x=${Math.round(x1)}, limite ${W - M})`});
        for (let a = el.parentElement; a && a !== s; a = a.parentElement) {
          const ov = getComputedStyle(a).overflow;
          if (ov === 'hidden' || ov === 'clip') { const ar = a.getBoundingClientRect();
            if (r.right > ar.right + 1 || r.bottom > ar.bottom + 1) { out.push({slide: id, level: 'ERRO', msg: `${tag}: texto cortado por ${name(a)}`}); break; } }
        }
      }
      const skipC = hasBleed || inSvg || el.closest('.obra, .reel, .tile-photo, .case-photo, .dep-photo');
      if (!skipC) {
        const fg = parse(cs.color), bg = bgOf(el);
        if (fg && bg) {
          const a = fg.a, c = {r: fg.r * a + bg.r * (1 - a), g: fg.g * a + bg.g * (1 - a), b: fg.b * a + bg.b * (1 - a)};
          const l1 = lum(c), l2 = lum(bg), ratio = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05), need = fs >= 44 ? 3 : 4.5;
          if (ratio < need - 0.01) out.push({slide: id, level: 'ERRO', msg: `${tag}: contraste ${ratio.toFixed(2)}:1 (mínimo ${need}:1)`});
        }
      }
    });
    s.querySelectorAll('img').forEach(im => {
      const src = im.getAttribute('src') || '';
      if (!im.complete || im.naturalWidth === 0) out.push({slide: id, level: 'ERRO', msg: `imagem não carregou: ${src}`});
      if (!im.hasAttribute('alt')) out.push({slide: id, level: 'AVISO', msg: `imagem sem atributo alt: ${src} (use alt="" se for decorativa)`});
      if (/placeholder-/.test(src)) out.push({slide: id, level: 'PROVISORIO', msg: `foto provisória: ${src}`});
    });
    const t = s.querySelector('h1, h2');
    if (t && t.innerText.length > 90) out.push({slide: id, level: 'AVISO', msg: `título com ${t.innerText.length} caracteres (máx. ~90, duas linhas): encurte`});
    if (!t && !s.classList.contains('closing') && !s.classList.contains('statement') && !s.classList.contains('divider') && !s.classList.contains('media-split'))
      if (!s.querySelector('.st-text, .media-txt, .close-title, .team-title, .cover-title')) out.push({slide: id, level: 'AVISO', msg: 'slide sem título (h1/h2)'});
    if (words > 90) out.push({slide: id, level: 'AVISO', msg: `${words} palavras: slide denso (alvo ≤ 90). Divida em dois slides ou transforme em cards/números`});
  });
  return out;
}
""".replace("SCALE_OK_", "new Set([24, 28, 32, 40, 48, 64, 96])")

def static_checks(root, cfg, final):
    res, resid = [], {}
    sdir = root / "slides"
    for sid in cfg["order"]:
        f = sdir / f"{sid}.html"
        if not f.is_file(): res.append((sid, "ERRO", f"slides/{sid}.html não existe")); continue
        h = f.read_text(encoding="utf-8")
        if len(re.findall(r"<section\b", h)) != 1: res.append((sid, "ERRO", "o arquivo deve ter exatamente UM <section>"))
        for ln in h.splitlines():
            if re.search(r"#[0-9a-fA-F]{3,8}\b", ln) and "logo-chip" not in ln:
                res.append((sid, "ERRO", f"#hex solto (use var(--token)): {ln.strip()[:70]}"))
            if re.search(r"box-shadow|text-shadow|backdrop-filter|filter\s*:", ln):
                res.append((sid, "ERRO", f"sombra/blur proibido (vira bloco cinza no iPhone): {ln.strip()[:70]}"))
            if re.search(r"font-size\s*:", ln): res.append((sid, "ERRO", "font-size inline: use as classes do sistema"))
        for pat, why in FINAL_PATTERNS:
            if re.search(pat, h, re.I):
                if final: res.append((sid, "ERRO", f"{why} (proibido na versão final)"))
                else: resid.setdefault(why, []).append(sid)
        for m in re.finditer(r'src="(?!https?:|data:)([^"]+)"', h):
            if not (root / m.group(1)).is_file(): res.append((sid, "ERRO", f"arquivo de imagem não existe: {m.group(1)}"))
    for why, slides in resid.items():              # modo produção: um aviso por tipo de resíduo, não um por slide
        res.append(("deck", "AVISO", f"{why} em {len(slides)} slide(s) ({', '.join(slides[:6])}{'...' if len(slides) > 6 else ''}): trocar antes de entregar (rode --final)"))
    css = root / "deck.css"
    if css.is_file():
        t = css.read_text(encoding="utf-8")
        if re.search(r"#[0-9a-fA-F]{3,8}\b", t): res.append(("deck.css", "ERRO", "#hex em deck.css: use var(--token) do tema"))
        if re.search(r"box-shadow|text-shadow|backdrop-filter|filter\s*:", t): res.append(("deck.css", "ERRO", "sombra/blur em deck.css"))
    return res

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deck"); ap.add_argument("--final", action="store_true"); ap.add_argument("--no-build", action="store_true")
    a = ap.parse_args()
    root = Path(a.deck).resolve(); cfg = json.loads((root / "deck.json").read_text(encoding="utf-8"))
    if not a.no_build:
        r = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "build_deck.py"), str(root)], capture_output=True, text=True)
        if r.returncode: sys.exit("o build falhou (corrija antes do lint):\n" + (r.stdout + r.stderr).strip())
    res = static_checks(root, cfg, a.final)
    html = root / "dist" / "deck.html"
    if not html.is_file(): sys.exit("dist/deck.html não existe: rode build_deck.py")
    if re.search(r"\{\{[a-z]+:?[^}]*\}\}", html.read_text(encoding="utf-8")): res.append(("deck", "ERRO", "sobrou {{...}} sem resolver no HTML"))
    from playwright.sync_api import sync_playwright
    import os
    with sync_playwright() as p:
        kw = {"executable_path": os.environ["CHROME_PATH"]} if os.environ.get("CHROME_PATH") else {}
        b = p.chromium.launch(**kw); pg = b.new_context(viewport={"width": 1920, "height": 1080}).new_page()
        pg.goto(html.as_uri(), wait_until="networkidle"); pg.emulate_media(media="print"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
        for i in pg.evaluate(JS): res.append((i["slide"], "ERRO" if (i["level"] == "PROVISORIO" and a.final) else ("AVISO" if i["level"] == "PROVISORIO" else i["level"]), i["msg"]))
        b.close()
    order = {s: n for n, s in enumerate(cfg["order"] + ["deck", "deck.css"])}
    res.sort(key=lambda x: (order.get(x[0], 99), x[1] != "ERRO"))
    erros = [r for r in res if r[1] == "ERRO"]; avisos = [r for r in res if r[1] != "ERRO"]
    for sid, lvl, msg in res: print(f"[{lvl}] {sid}: {msg}")
    print(f"\n{len(cfg['order'])} slides · {len(erros)} erro(s) · {len(avisos)} aviso(s)" + (" · modo FINAL" if a.final else ""))
    if erros: print("Corrija os ERROs e rode de novo. Avisos: corrija ou justifique."); sys.exit(1)
    print("OK: pode exportar." if not avisos else "OK com avisos: revise-os antes de exportar.")

if __name__ == "__main__":
    main()
