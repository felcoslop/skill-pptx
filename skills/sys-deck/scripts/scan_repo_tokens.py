#!/usr/bin/env python3
"""Lista as variáveis de cor encontradas num repositório de UI, convertendo para hex.
Uso: python scan_repo_tokens.py <pasta-do-repo> [--max 400]
Procura em *.css *.scss *.ts *.tsx *.js *.json (ignora node_modules, dist, .next, .git).
Entende:  --x: #112233 | --x: rgb(1 2 3) | --x: hsl(210 40% 98%) | --x: 210 40% 98% (shadcn) | 'cor': '#112233'
oklch()/color-mix()/var() aparecem como 'bruto' — resolva à mão."""
import re, sys, colorsys, argparse
from pathlib import Path

SKIP = {"node_modules", "dist", ".next", ".git", "build", "coverage", ".turbo", ".cache"}
EXT = {".css", ".scss", ".ts", ".tsx", ".js", ".mjs", ".json"}

def hsl_to_hex(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, l / 100, s / 100)
    return "#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))

def to_hex(v):
    v = v.strip().strip(";,").strip("'\"")
    m = re.fullmatch(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?", v)
    if m: return "#" + m.group(1).upper()
    m = re.fullmatch(r"#([0-9a-fA-F])([0-9a-fA-F])([0-9a-fA-F])", v)
    if m: return "#" + "".join(c * 2 for c in m.groups()).upper()
    m = re.fullmatch(r"rgba?\(\s*(\d+)[ ,]+(\d+)[ ,]+(\d+).*\)", v)
    if m: return "#%02X%02X%02X" % tuple(int(x) for x in m.groups())
    m = re.fullmatch(r"hsla?\(\s*([\d.]+)(?:deg)?[ ,]+([\d.]+)%[ ,]+([\d.]+)%.*\)", v)
    if m: return hsl_to_hex(*[float(x) for x in m.groups()])
    m = re.fullmatch(r"([\d.]+)\s+([\d.]+)%\s+([\d.]+)%", v)      # trio HSL (shadcn)
    if m: return hsl_to_hex(*[float(x) for x in m.groups()])
    return None

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("repo"); ap.add_argument("--max", type=int, default=400)
    a = ap.parse_args(); found = []
    for p in Path(a.repo).rglob("*"):
        if p.suffix not in EXT or any(s in p.parts for s in SKIP) or not p.is_file(): continue
        try: t = p.read_text(encoding="utf-8", errors="ignore")
        except Exception: continue
        ctx = ""
        for line in t.splitlines():
            m = re.search(r"(\.dark|\[data-theme[^\]]*\]|:root)\s*\{", line)
            if m: ctx = m.group(1)
            ms = list(re.finditer(r"(--[\w-]+)\s*:\s*([^;}]+)", line))
            if ms:
                for m in ms:
                    raw = m.group(2).strip(); found.append((str(p.relative_to(a.repo)), ctx or "-", m.group(1), to_hex(raw), raw))
                continue
            m = re.match(r"""\s*['"]?([\w.-]+)['"]?\s*:\s*['"](#[0-9a-fA-F]{3,8})['"]""", line)
            if m: found.append((str(p.relative_to(a.repo)), "obj", m.group(1), to_hex(m.group(2)), m.group(2)))
    if not found: sys.exit("nenhuma variável de cor encontrada")
    print(f"{'hex':8} {'token':28} {'contexto':10} arquivo")
    for f, ctx, name, hx, raw in found[:a.max]:
        print(f"{hx or 'bruto':8} {name:28} {ctx:10} {f}" + ("" if hx else f"   ({raw[:40]})"))
    if len(found) > a.max: print(f"… +{len(found)-a.max} (use --max)")

if __name__ == "__main__":
    main()
