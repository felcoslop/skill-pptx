# Aplicar o design system / biblioteca de UI de uma empresa

Objetivo: o deck sai com as cores (e fonte) **do repositório de UI**, mantendo a estrutura deste sistema.

## Passo a passo

1. **Achar os tokens no repositório** (procure nesta ordem):
   `tailwind.config.*` (`theme.extend.colors`) · `globals.css` / `*.css` com `:root { --... }` · `tokens.json` / `design-tokens` /
   `theme.ts` / `colors.ts` · Storybook (`.storybook/preview`) · pacote `ui`/`design-system` em monorepo.
   Atalho: `python scripts/scan_repo_tokens.py <caminho-do-repo>` lista variáveis de cor (hex, `hsl(...)`, trio HSL do shadcn).
   Valores `oklch()` ou nomes do Tailwind (ex.: `slate-900`): converta pela paleta do próprio repositório; se não der, peça o hex.
2. **Mapear para os slots** (tabela abaixo) e preencher `themes/theme-<empresa>.css` a partir do `theme-template.css`.
   Escolha: `--brand` = cor mais escura de marca (ou o *foreground* escuro); `--accent` = cor de ação/CTA; `--secondary` = primária viva.
3. **Fonte:** use a família do repositório (`--font`) e registre o link/arquivo em `deck.json > fonts` (Google Fonts) ou `@font-face` em `<deck>/deck.css`.
4. **Validar:** `python scripts/check_contrast.py themes/theme-<empresa>.css` — corrija o token que falhar (escureça `--muted`, clareie `--on-brand-4`…).
5. **Ícones e logo:** reutilize a biblioteca de ícones e os arquivos de logo do repositório (SVG). Logo clara p/ fundo escuro e escura p/ fundo claro.
6. **Montar, olhar, exportar** (SKILL.md, passos 5–6).

## Mapa: tokens comuns de UI → slots

| Slot do deck | shadcn/ui | Material / genérico | Tailwind (exemplos) |
|---|---|---|---|
| `--brand` | `--primary` (se escuro) ou `--foreground` | `primary` / `onSurface` | `slate-900`, `brand-900` |
| `--accent` | `--accent` ou cor de ação do botão | `secondary` / `tertiary` | `brand-500`, `amber-400` |
| `--secondary` | `--primary` (se vivo) | `primary` | `blue-700` |
| `--bg` | `--background` | `surface` | `slate-50` |
| `--surface` | `--card` | `surfaceContainerLow` | `white` |
| `--tint` | `--muted` | `surfaceVariant` | `slate-100` |
| `--line` | `--border` | `outlineVariant` | `slate-200` |
| `--body` | `--foreground` (mais suave) | `onSurface` | `slate-700` |
| `--muted` | `--muted-foreground` | `onSurfaceVariant` | `slate-600` |
| `--on-brand` | `--primary-foreground` | `onPrimary` | `white` |
| `--on-accent` | `--accent-foreground` | `onSecondary` | `slate-900` |

Se a UI tem modo escuro (`.dark { … }`), os valores do modo escuro são ótima fonte para `--brand`/`--on-brand-*`.

## Se o deck for dentro do app (React/Next/Vite) usando os componentes do repositório

- Mantenha o **canvas fixo 1920×1080** e escale com `transform: scale()` (nada de breakpoints responsivos).
- Importe `base.css` + o tema como CSS global do deck; ou reimplemente com utilitários, usando esta tabela (1 unidade Tailwind = 4px):
  `p-32`=128 · `gap-16`=64 · `gap-10`=40 · `gap-6`=24 · `p-12`=48 · `p-10`=40 · `rounded-3xl`=24 · `rounded-2xl`=16 · `rounded-xl`=12 ·
  tamanhos de texto via valores arbitrários: `text-[96px]` `text-[64px]` `text-[40px]` `text-[28px]` `text-[24px]`.
- Componentes como `Card`, `Badge`, `Button` podem ser usados desde que respeitem: raios 20–24, **sem sombra**, tipografia da escala, e contraste do checklist.
- A exportação para PDF continua pelo `scripts/export_pdf.py` (abre a rota do deck no navegador headless e imprime).

## Armadilhas

- Cor de marca clara demais para `--brand` (texto forte sobre fundo claro falha o contraste) → use a variante 700/800 da mesma família.
- `--accent` claro (amarelo/limão): texto sobre ele precisa de `--on-accent` escuro; sobre `--brand` escuro o accent passa fácil.
- `--accent` escuro: use `--on-accent` claro e confira o par `accent` × `brand` (o script avisa).
- Não use gradientes de marca como fundo de texto longo; gradientes só como scrim sobre foto.
