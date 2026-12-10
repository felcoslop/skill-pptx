# Os 8 princípios de UX/UI aplicados aos slides

> Versão resumida. A versão completa, com números e testes, está em `design-rules.md` (leia aquela primeiro).

Cada princípio vira regra concreta no sistema. Se uma decisão de layout não se apoia em pelo menos um deles, refaça.

1. **Hierarquia visual** — três níveis por slide e só: eyebrow (24px/600/caixa-alta/letter-spacing 3px, cor `--secondary`
   ou `--accent`) → título (64px/700) → apoio (28px lead / 24px body). Números de impacto 64–96px em `--accent` (sobre escuro) ou `--brand` (sobre claro).
2. **Espaçamento sistemático** — grade de 8px; margem 128; gaps: 8 (rótulo↔valor), 16 (título↔texto), 24 (entre cards), 40 (entre blocos), 64 (entre colunas).
3. **Espaço em branco** — preencher ~70% da coluna. O que sobra é respiro, não vazio a preencher. Slide cheio = dividir em dois.
4. **Contraste e legibilidade** — 4.5:1 mínimo; `scripts/check_contrast.py` valida o tema. Texto sobre foto só com scrim.
5. **Consistência** — slides do mesmo tipo usam a mesma marcação; elementos repetidos ficam no mesmo lugar (título no topo, rodapé fixo, chip no canto sup. esq. do card).
6. **Proximidade e agrupamento (Gestalt)** — ícone+título+texto formam um bloco (gap 24); blocos distintos têm ≥ 40 de distância. Card = caixa com fundo próprio e raio.
7. **Alinhamento** — tudo alinhado à grade de colunas (esq. = margem 128). Títulos nunca centralizados com corpo à esquerda.
8. **Foco / carga cognitiva** — uma ideia por slide, 3–4 itens por grupo (estatísticas 4, passos 5, serviços 8 no máx.), cor de destaque usada com parcimônia (uma por área).

## Hierarquia por peso (tipografia)

| Papel | Tamanho | Peso | Extra |
|---|---|---|---|
| Título de capa | 96 | 700 | letter-spacing -2px, line-height 1.05 |
| Título de slide | 64 | 700 | -1px, 1.1 |
| Número de KPI / estatística | 64 (40 em linha) | 700 | tabular-nums |
| Nome de card / subtítulo | 28 | 600–700 | 1.2 |
| Lead | 28 | 400 | 1.5, `--body` |
| Corpo / legenda | 24 | 400 | 1.4–1.5, `--body` ou `--muted` |
| Eyebrow / rótulo | 24 | 600 | caixa-alta, +2–3px |

Fonte: uma só família (a da marca), pesos 400/500/600/700 (+ itálico 400 para citações).
