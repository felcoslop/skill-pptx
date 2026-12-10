# Tokens (slots do tema)

`assets/base.css` só usa estas variáveis. Um tema = os valores dos slots em `:root` (`themes/theme-*.css`).

| Slot | Papel | Regra de derivação (se a marca não definir) |
|---|---|---|
| `--font` | família tipográfica | a da marca/UI; carregar em `deck.json > fonts` |
| `--brand` | superfície escura principal **e** cor de texto forte | cor primária mais escura da marca |
| `--brand-raised` | caixa de ícone/elevação sobre `--brand` | `--brand` ~7% mais claro |
| `--brand-line` | divisor sobre `--brand` | `--brand` ~14% mais claro |
| `--brand-rgb` | `--brand` em "R, G, B" | necessário p/ scrims `rgba(var(--brand-rgb), .9)` |
| `--accent` / `--accent-rgb` | destaque: números, ícones, botão, barra, passos | cor de ação/CTA da marca |
| `--secondary` | eyebrow e rótulos sobre claro | azul/primária viva da marca com ≥ 4.5:1 sobre `--bg` |
| `--bg` | fundo de slide claro | branco da marca ligeiramente tingido |
| `--surface` | cards e chips | mais claro/limpo que `--bg` |
| `--tint` | placeholders | `--bg` 3–4% mais escuro |
| `--line`, `--line-2`, `--line-strong` | bordas/divisores sobre claro (fraca → forte) | `--bg` 8% / 14% / 40% mais escuro |
| `--body` | parágrafos | tom do `--brand` com ≥ 7:1 sobre `--bg` |
| `--muted` | legendas | tom intermediário com ≥ 4.5:1 sobre `--bg` e `--surface` |
| `--on-brand` … `--on-brand-4` | texto sobre `--brand` (mais forte → mais fraco) | brancos tingidos; o mais fraco ainda ≥ 4.5:1 |
| `--on-accent`, `--on-accent-2` | texto sobre `--accent` | normalmente `--brand` e um tom mais claro dele |

Pares validados por `scripts/check_contrast.py`.

## Medidas fixas

- Canvas 1920×1080; padding 128 (`pad-foot`: 128/128/160); rodapé em `top:984`, altura 32.
- Espaçamento: 8·16·24·32·40·48·64·128. Raios: 10/12/16 (chips, ícones), 20/24 (cards), 32 (reel), 60 (pílula).
- Caixa de ícone 72×72 raio 16 (ícone 40, traço 1.8). Ícone de contato: caixa 56, ícone 28. Botão: ícone 80 (ícone 32).
- Chips de logo: 132×64 (padrão), 168×80 (`logo-chip-lg`), 112×56 (`logo-chip-sm`); logo dentro com 6px de folga.
- Fotos 16:9: card de obra 569×320; case 538×303; tile 398×224; capa/final/equipe sangrando 1920×1080 com `.bleed`.
  Vertical (reel): 446×792 (9:16).
- Scrim sobre foto: `linear-gradient(180deg, rgba(var(--brand-rgb),0) 0%, rgba(var(--brand-rgb),.62) 42%, rgba(var(--brand-rgb),.95) 100%)`.
- Movimento: `.anim` (entrada "rise": 24px + fade, 500ms, escalonada `--i` × 60ms). Desligado no PDF.

## Ícones

Traço único (`currentColor`), grade 24, `stroke-width` 1.8, pontas/juntas redondas. A cor vem do contêiner
(`.stat-ico`, `.ico-box`, `.ct-ico`… usam `--accent`; `.ico-box-alt` usa `--brand`). Disponíveis: `assets/icons.json`.
