#!/usr/bin/env python3
"""Gera gráficos em SVG (inline) a partir de um JSON, usando só as cores do tema (classes .ch-* de base.css).

Uso nos slides:   <div class="chart-card">{{chart:vendas}}</div>    (lê <deck>/charts/vendas.json)
Uso solto:        python make_chart.py charts/vendas.json > vendas.svg
Exemplo de spec:  python make_chart.py --example bar

Tipos: bar (colunas), hbar (barras horizontais), line (linhas), donut (rosca).
Campos comuns:
  type, labels, series:[{"name","values"}], width, height, on ("light"|"dark"), unit/prefix/suffix, decimals, compact,
  highlight (índice da coluna/barra/ponto a destacar em --accent), value_labels (true), legend (auto), axis (false)
Específicos:
  bar:   stacked (true/false)                      line: fill (área sob a linha), zero (false = eixo não parte do zero)
  hbar:  sort (true = decrescente)                  donut: center {"value","label"}, show ("percent"|"value")
Limites de legibilidade (erro se passar): bar ≤ 8 categorias, hbar ≤ 10, line ≤ 12 pontos, donut ≤ 6 fatias, ≤ 3 séries.
Todo texto do gráfico tem 24 px ou mais (regra do sistema).
"""
import json, math, sys
from xml.sax.saxutils import escape

CHAR = 13.6      # largura média de um caractere a 24px (estimativa para conferir encaixe)

# ---------- formatação pt-BR ----------
def fmt(v, spec):
    pre, suf = spec.get("prefix", ""), spec.get("suffix")
    if suf is None:                      # "unit" é atalho de suffix: "%" cola no número, o resto ganha espaço
        u = spec.get("unit", "")
        suf = u if (not u or u.startswith("%")) else " " + u
    word = ""
    if spec.get("compact"):
        for lim, w in ((1e9, " bi"), (1e6, " mi"), (1e3, " mil")):
            if abs(v) >= lim: v, word = v / lim, w; break
    d = spec.get("decimals")
    if d is None: d = 0 if abs(v - round(v)) < 1e-9 else (1 if abs(v) >= 10 else 2)
    s = f"{v:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    return f"{pre}{s}{word}{suf}"

def nice_max(v):
    if v <= 0: return 1
    p = 10 ** math.floor(math.log10(v)); f = v / p
    for m in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        if f <= m + 1e-9: return m * p
    return 10 * p

def nice_step(span, maxint=5):
    """Menor passo 'redondo' (1, 2, 2,5, 5 × 10^k) que cobre o intervalo com no máximo `maxint` divisões."""
    for p in range(-3, 13):
        for m in (1, 2, 2.5, 5):
            s = m * 10 ** p
            if math.ceil(span / s - 1e-9) <= maxint: return s
    return span

def esc(s): return escape(str(s))

# ---------- validação ----------
def check(spec):
    t = spec.get("type")
    if t not in ("bar", "hbar", "line", "donut"): sys.exit(f"gráfico: type deve ser bar, hbar, line ou donut (veio {t!r})")
    labels, series = spec.get("labels"), spec.get("series")
    if not labels or not series: sys.exit("gráfico: 'labels' e 'series' são obrigatórios")
    lim = {"bar": 8, "hbar": 10, "line": 12, "donut": 6}[t]
    if len(labels) > lim: sys.exit(f"gráfico {t}: {len(labels)} itens; máximo {lim}. Agrupe em 'Outros' ou troque o tipo (muitos itens: hbar).")
    if len(series) > 3 and t != "donut": sys.exit("gráfico: no máximo 3 séries (mais que isso vira ruído).")
    if t == "donut" and len(series) != 1: sys.exit("gráfico donut: use exatamente 1 série.")
    for s in series:
        if len(s["values"]) != len(labels): sys.exit(f"gráfico: série {s.get('name')!r} tem {len(s['values'])} valores e há {len(labels)} labels")
        if any(v is None or v < 0 for v in s["values"]): sys.exit("gráfico: valores devem ser números ≥ 0")

def cls_s(i, dark): return f"ch-s{i}"

def legend(series, x, y, dark):
    out, cx = [], x
    for i, s in enumerate(series):
        out.append(f'<rect class="ch-s{i}" x="{cx}" y="{y - 14}" width="28" height="12" rx="6"/>')
        out.append(f'<text class="ch-cat" x="{cx + 40}" y="{y}">{esc(s["name"])}</text>')
        cx += 40 + int(len(s["name"]) * CHAR) + 48
    return "".join(out)

def svg_open(spec, W, H, desc):
    dark = " chart-dark" if spec.get("on") == "dark" else ""
    return (f'<svg class="chart{dark}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="{esc(desc)}"><title>{esc(desc)}</title>')

def describe(spec):
    s0 = spec["series"][0]
    pairs = "; ".join(f'{l}: {fmt(v, spec)}' for l, v in zip(spec["labels"], s0["values"]))
    return f'Gráfico {spec["type"]}' + (f' de {s0["name"]}' if s0.get("name") else "") + f' ({pairs})'

# ---------- bar ----------
def bar(spec):
    W, H = spec.get("width", 1000), spec.get("height", 480)
    labels, series, stacked = spec["labels"], spec["series"], spec.get("stacked", False)
    n, S = len(labels), len(series)
    top, bot = (96 if S > 1 else 56), 56
    ph = H - top - bot; base = top + ph
    totals = [sum(s["values"][i] for s in series) for i in range(n)] if stacked else None
    vmax = nice_max(max(totals) if stacked else max(max(s["values"]) for s in series))
    gw = W / n; groups = 1 if stacked else S
    bw = min(120, gw * 0.62 / groups); gap = 8
    o = [svg_open(spec, W, H, describe(spec))]
    for k in (1, 2, 3):
        y = base - ph * k / 4
        o.append(f'<line class="ch-grid" x1="0" x2="{W}" y1="{y:.1f}" y2="{y:.1f}"/>')
    o.append(f'<line class="ch-base" x1="0" x2="{W}" y1="{base}" y2="{base}"/>')
    for i in range(n):
        cx = gw * i + gw / 2
        if stacked:
            acc = 0
            for j, s in enumerate(series):
                v = s["values"][i]; h = ph * v / vmax; y = base - ph * (acc + v) / vmax; acc += v
                o.append(f'<rect class="ch-s{j}" x="{cx - bw / 2:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{h:.1f}"/>')
                if v and h >= 40 and spec.get("value_labels", True):
                    o.append(f'<text class="ch-in{min(j, 1)}" text-anchor="middle" x="{cx:.1f}" y="{y + h / 2 + 8:.1f}">{esc(fmt(v, spec))}</text>')
            o.append(f'<text class="ch-val" text-anchor="middle" x="{cx:.1f}" y="{base - ph * totals[i] / vmax - 14:.1f}">{esc(fmt(totals[i], spec))}</text>')
        else:
            x0 = cx - (bw * S + gap * (S - 1)) / 2
            for j, s in enumerate(series):
                v = s["values"][i]; h = ph * v / vmax; x = x0 + j * (bw + gap); y = base - h
                c = "ch-hi" if (spec.get("highlight") == i and S == 1) else f"ch-s{j}"
                o.append(f'<rect class="{c}" x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="6"/>')
                if spec.get("value_labels", True):
                    if len(fmt(v, spec)) * CHAR > bw + gap * 2 + 40 and S > 1:
                        sys.stderr.write(f"AVISO gráfico: rótulo '{fmt(v, spec)}' não cabe sobre a barra; use compact:true, hbar ou menos séries.\n")
                    o.append(f'<text class="ch-val" text-anchor="middle" x="{x + bw / 2:.1f}" y="{y - 14:.1f}">{esc(fmt(v, spec))}</text>')
        if len(labels[i]) * CHAR > gw - 8:
            sys.stderr.write(f"AVISO gráfico: rótulo '{labels[i]}' pode não caber (largura {gw:.0f}px); encurte ou use hbar.\n")
        o.append(f'<text class="ch-cat" text-anchor="middle" x="{cx:.1f}" y="{base + 40}">{esc(labels[i])}</text>')
    if S > 1: o.append(legend(series, 0, 32, False))
    o.append("</svg>"); return "".join(o)

# ---------- hbar ----------
def hbar(spec):
    labels, vals = spec["labels"], list(spec["series"][0]["values"])
    order = list(range(len(labels)))
    if spec.get("sort", True): order.sort(key=lambda i: -vals[i])
    hl = spec.get("highlight")
    W = spec.get("width", 1000); row = 72; H = spec.get("height", len(labels) * row + 8)
    LW = min(440, int(max(len(l) for l in labels) * CHAR) + 24)
    vmax = max(vals) or 1
    right = int(max(len(fmt(v, spec)) for v in vals) * CHAR) + 24
    bwmax = W - LW - right
    o = [svg_open(spec, W, H, describe(spec))]
    for r, i in enumerate(order):
        cy = r * row + row / 2 + 4; th = min(40, row * 0.6); w = max(4, bwmax * vals[i] / vmax)
        c = "ch-hi" if hl == i else "ch-s0"
        o.append(f'<text class="ch-cat" text-anchor="end" x="{LW - 16}" y="{cy + 8:.1f}">{esc(labels[i])}</text>')
        o.append(f'<rect class="ch-track" x="{LW}" y="{cy - th / 2:.1f}" width="{bwmax}" height="{th:.1f}" rx="{th / 2:.1f}"/>')
        o.append(f'<rect class="{c}" x="{LW}" y="{cy - th / 2:.1f}" width="{w:.1f}" height="{th:.1f}" rx="{th / 2:.1f}"/>')
        o.append(f'<text class="ch-val" x="{LW + w + 16:.1f}" y="{cy + 8:.1f}">{esc(fmt(vals[i], spec))}</text>')
    o.append("</svg>"); return "".join(o)

# ---------- line ----------
def line(spec):
    W, H = spec.get("width", 1000), spec.get("height", 480)
    labels, series = spec["labels"], spec["series"]
    n, S = len(labels), len(series)
    allv = [v for s in series for v in s["values"]]
    if spec.get("zero", True):
        step = nice_step(max(allv)); lo = 0; vmax = math.ceil(max(allv) / step - 1e-9) * step
    else:
        step = nice_step(max(allv) - min(allv) or 1); lo = math.floor(min(allv) / step) * step; vmax = math.ceil(max(allv) / step - 1e-9) * step
    K = max(1, round((vmax - lo) / step))
    axis_lbls = [fmt(lo + step * k, spec) for k in range(K + 1)]
    left = int(max(len(a) for a in axis_lbls) * CHAR) + 24
    top = 88 if S > 1 else 56; bot = 56; right = 40; inset = 40   # inset: afasta o 1º/último ponto das bordas (rótulo não bate no eixo)
    pw, ph = W - left - right, H - top - bot; base = top + ph
    X = lambda i: left + inset + ((pw - 2 * inset) * i / (n - 1) if n > 1 else (pw - 2 * inset) / 2)
    Y = lambda v: base - ph * (v - lo) / ((vmax - lo) or 1)
    o = [svg_open(spec, W, H, describe(spec))]
    for k in range(K + 1):
        y = base - ph * k / K
        o.append(f'<line class="{"ch-base" if k == 0 else "ch-grid"}" x1="{left}" x2="{W - right}" y1="{y:.1f}" y2="{y:.1f}"/>')
        o.append(f'<text class="ch-axis" text-anchor="end" x="{left - 16}" y="{y + 8:.1f}">{esc(axis_lbls[k])}</text>')
    for j, s in enumerate(series):
        pts = [(X(i), Y(v)) for i, v in enumerate(s["values"])]
        if spec.get("fill") and S == 1:
            area = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f" L{pts[-1][0]:.1f},{base} L{pts[0][0]:.1f},{base} Z"
            o.append(f'<path class="ch-area" d="{area}"/>')
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        o.append(f'<path class="ch-ls{j}" d="{d}" fill="none"/>')
        for i, (x, y) in enumerate(pts):
            hi = spec.get("highlight") == i and S == 1
            o.append(f'<circle class="ch-dot ch-ds{"h" if hi else j}" cx="{x:.1f}" cy="{y:.1f}" r="{10 if hi else 8}"/>')
        show_all = S == 1 and n <= 8 and spec.get("value_labels", True)
        for i, (x, y) in enumerate(pts):
            if show_all or (i == n - 1 and spec.get("value_labels", True) and S > 1):
                anchor = "end" if i == n - 1 else "middle"
                o.append(f'<text class="ch-val" text-anchor="{anchor}" x="{x + (0 if anchor == "middle" else 8):.1f}" y="{y - 20:.1f}">{esc(fmt(s["values"][i], spec))}</text>')
    for i in range(n):
        o.append(f'<text class="ch-cat" text-anchor="middle" x="{X(i):.1f}" y="{base + 40}">{esc(labels[i])}</text>')
    if S > 1: o.append(legend(series, left, 32, False))
    o.append("</svg>"); return "".join(o)

# ---------- donut ----------
def arc(cx, cy, r0, r1, a0, a1):
    def p(r, a): return cx + r * math.cos(a), cy + r * math.sin(a)
    large = 1 if a1 - a0 > math.pi else 0
    x0, y0 = p(r1, a0); x1, y1 = p(r1, a1); x2, y2 = p(r0, a1); x3, y3 = p(r0, a0)
    return (f"M{x0:.1f},{y0:.1f} A{r1},{r1} 0 {large} 1 {x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f} "
            f"A{r0},{r0} 0 {large} 0 {x3:.1f},{y3:.1f} Z")

def donut(spec):
    W, H = spec.get("width", 1000), spec.get("height", 480)
    labels, vals = spec["labels"], spec["series"][0]["values"]
    tot = sum(vals) or 1
    R = H / 2 - 8; r0 = R - 88; cx, cy = R + 8, H / 2
    o = [svg_open(spec, W, H, describe(spec))]
    a = -math.pi / 2; gap = 0.03 if len(vals) > 1 else 0
    for i, v in enumerate(vals):
        da = 2 * math.pi * v / tot
        if len(vals) == 1:
            o.append(f'<circle class="ch-ring" cx="{cx}" cy="{cy}" r="{(R + r0) / 2}" fill="none" style="stroke-width:{R - r0}"/>')
        elif da > gap * 2:
            o.append(f'<path class="ch-s{i}" d="{arc(cx, cy, r0, R, a + gap / 2, a + da - gap / 2)}"/>')
        a += da
    c = spec.get("center")
    if c is None: c = {"value": fmt(tot, spec), "label": "total"}
    vs = 64 if len(str(c["value"])) * 0.62 * 64 <= (r0 * 2 - 40) else 40
    o.append(f'<text class="ch-center-v" text-anchor="middle" x="{cx}" y="{cy + (12 if vs == 40 else 8)}" style="font-size:{vs}px">{esc(c["value"])}</text>')
    if c.get("label"): o.append(f'<text class="ch-cat" text-anchor="middle" x="{cx}" y="{cy + 48}">{esc(c["label"])}</text>')
    lx = 2 * R + 72; rowh = 64; y0 = cy - rowh * len(vals) / 2 + rowh / 2
    for i, v in enumerate(vals):
        y = y0 + i * rowh
        share = f"{round(100 * v / tot)}%" if spec.get("show", "percent") == "percent" else fmt(v, spec)
        o.append(f'<rect class="ch-s{i}" x="{lx}" y="{y - 12:.1f}" width="24" height="24" rx="6"/>')
        o.append(f'<text class="ch-leg" x="{lx + 40}" y="{y + 9:.1f}">{esc(labels[i])}</text>')
        o.append(f'<text class="ch-val" text-anchor="end" x="{W}" y="{y + 9:.1f}">{esc(share)}</text>')
    o.append("</svg>"); return "".join(o)

def render(spec):
    check(spec)
    return {"bar": bar, "hbar": hbar, "line": line, "donut": donut}[spec["type"]](spec)

EXAMPLES = {
 "bar": {"type": "bar", "labels": ["2022", "2023", "2024", "2025"], "series": [{"name": "Receita", "values": [12.4, 18.9, 25.3, 31.8]}],
         "prefix": "R$ ", "suffix": " mi", "highlight": 3},
 "hbar": {"type": "hbar", "labels": ["Indústria", "Comércio", "Serviços", "Agro"], "series": [{"name": "Projetos", "values": [42, 31, 18, 9]}], "highlight": 0},
 "line": {"type": "line", "labels": ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun"], "series": [{"name": "Leads", "values": [120, 150, 148, 190, 230, 260]}]},
 "donut": {"type": "donut", "labels": ["Residencial", "Comercial", "Rural"], "series": [{"name": "Mix", "values": [55, 30, 15]}], "center": {"value": "100%", "label": "da carteira"}},
}

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--example"]:
        print(json.dumps(EXAMPLES.get(a[1] if len(a) > 1 else "bar"), ensure_ascii=False, indent=1)); sys.exit()
    if not a: sys.exit(__doc__)
    print(render(json.load(open(a[0], encoding="utf-8"))))
