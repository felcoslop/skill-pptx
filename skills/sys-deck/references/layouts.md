# Receitas de layout (1920×1080)

> Receitas do portfólio. Para os demais tipos de slide, use `catalog.md`.

Área útil: 1664×824 (padding 128). Com rodapé: 1664×792 (`pad-foot`). Todos os slides de conteúdo começam por `.head` (eyebrow + título) no topo.

| Receita | Marcação-chave | Medidas |
|---|---|---|
| **Capa** `bg-navy cover` | `.bleed` (foto) → `.scrim-cover` → wordmark/logo → `.grow` → `.cover-main` (`.bar-y`, eyebrow, `h1.cover-title`, `.cover-tag`) → `.cover-foot` | título 96; bloco de texto largura 1040 |
| **Quem somos** (texto + 4 números) `.split` | `.col-text` (740) + `.stats` (grade 2×2, gap 24) ; selo/garantia em `.selo` no fim da coluna | colunas 740 + 64 + 860 |
| **Serviços** (grade de ícones) | `.svc-grid` 2 colunas (gap 64 / 36) com `.svc` = `.ico-box` + `.svc-txt` | 8 itens no máx. |
| **Projetos com fotos** | `.obras-split` = `.obras-intro` (438) + `.obras-grid` 2×2 de `.obra` (569×320, gap 24) | foto + `.obra-scrim` + `.logo-chip` + `.obra-info` |
| **Cases em linha** | `.cases-col` > `.case-row` (foto 538×303 + `.case-body` com `.case-id` e `.kpis kpis-sm`) | 2 linhas por slide |
| **Case destaque + vídeo** | `.abc-split`: cartão de dados (`.abc-card`: logo, id, número grande `.econ-num`, `.kpis`) + `.reel` 446×792 com botão play e QR | número 96 |
| **Grade de empresas** | `.emp-grid` 4 colunas de `.tile` (398×224) com nome + cidade/kWp | 8 tiles |
| **Etapas + CTA** | `.steps` (5 × `.step` com `.step-num` 72 e `.step-line`) → `.grow` → `.panel.cta` (texto + `.cta-pill`) | pílula de contato com número 40/700 |
| **Equipe (foto cheia)** `team` | `.bleed` + `.scrim-team` + `.team-txt` embaixo + `.roles` (pílulas) | scrim 0→.97 de cima p/ baixo |
| **Depoimentos** | `.dep-row` de 2 `.dep-card` (foto 320 + `.dep-body`: aspas/citação em itálico, autor, QR/link) | citação 28 itálico |
| **Contato (fecho)** `bg-navy closing` | `.bleed` + `.scrim-close` + `.close-col` (logo, `.close-msg`, `.contacts` grade 2 col) + `.qr-card` à direita | QR 336×336 |

## Orçamento vertical (evita estouro)

- Título 64px × 1,1 ≈ 70px por linha; eyebrow ≈ 29px + gap 12.
- Linha de tabela/lista ≈ 2,1 × fonte; card = linhas × fonte × line-height + padding (não fixe altura menor).
- Texto só quebra em espaços: caixa ≥ 0,6 × fonte × nº de caracteres da maior palavra.
- Sobrou conteúdo? **Divida o slide** (nada encolhe, nada passa de y=920 além do rodapé).
- Rodapé: UMA linha de 24px (logo/marca à esquerda, `site · nº` à direita) em `top:984`.
