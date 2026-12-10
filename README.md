# skill-pptx

Skill única (`sys-deck`) para gerar apresentações 16:9 com padrão visual fixo e exportar para **PDF e PPTX**.

Foi escrita para funcionar com **qualquer modelo**, não só com os mais fortes: o que um modelo experiente faz por intuição
(escolher ícone, montar gráfico, criar imagem, aplicar espaçamento, medir contraste) está **escrito em regras com números**,
**gerado por scripts** ou **conferido por um lint** que diz exatamente o que corrigir.

| Parte | O que entrega |
|---|---|
| Regras de design | 8 princípios com números, escala tipográfica fechada, grade de 8px, tabela de contraste, limites de densidade (`design-rules.md`) |
| 19 templates de slide | capa, agenda, divisória, frase, KPIs, cartões, 4 tipos de gráfico, comparação, tabela, linha do tempo, imagem+texto, equipe, planos, clientes, etapas, contato |
| Ícones | 115 ícones com busca em português (`find_icon.py`) e receita para criar novos |
| Gráficos | colunas, barras, linhas e rosca a partir de um JSON, com as cores do tema e números em pt-BR (`make_chart.py`) |
| Imagens | fundos e ilustrações geradas no tema, placeholders marcados como provisórios (`make_image.py`) |
| Lint | confere fonte ≥ 24px, margens, overflow, contraste, #hex, sombra, imagem, densidade, texto de exemplo (`lint_deck.py`) |
| Exportação | PDF e PPTX 16:9 com links clicáveis, sem blocos cinza no iPhone, comprimidos e verificados |
| Direção estética | critério para escolher paleta, fonte e tom quando a marca não define o visual |

**Saída:** `dist/deck.html`, `dist/<slug>.pdf` e `dist/<slug>.pptx`. No `.pptx` cada slide é uma imagem em tela cheia com links clicáveis
e o texto nas notas; o texto não é editável (para editar, altere o HTML e reexporte).

## Instalação

**Opção A: plugin do Claude Code (recomendada)**

Dentro do Claude Code, adicione o marketplace:

```
/plugin marketplace add felcoslop/skill-pptx
```

Depois instale o plugin:

```
/plugin install skill-pptx@skill-pptx
```

**Opção B: copiar a skill para o projeto**

```bash
git clone https://github.com/felcoslop/skill-pptx.git
mkdir -p .claude/skills && cp -r skill-pptx/skills/sys-deck .claude/skills/
```

Para valer em todos os projetos, use `~/.claude/skills` no lugar de `.claude/skills`.

**Opção C: GitHub Copilot e outros agentes**

Copie a pasta `skills/sys-deck` para dentro do projeto (por exemplo `.github/skills/sys-deck`; o VS Code também lê `.claude/skills`, confirme na documentação
da sua versão). Se o agente não carregar a skill sozinho, **cole este prompt de ativação**:

> Leia por inteiro `skills/sys-deck/SKILL.md`, `references/workflow.md` e `references/design-rules.md` (pasta da skill) antes de qualquer ação.
> Siga o fluxo do `workflow.md` sem pular passos: briefing, roteiro em `outline.md`, tema, deck a partir de `assets/catalog-deck`, slides com ícones
> (`find_icon.py`), gráficos por JSON (`make_chart.py`) e imagens geradas (`make_image.py`). Rode `lint_deck.py` até zerar os erros e só então exporte PDF e PPTX.
> Não invente números, clientes ou cores de marca. O que faltar, devolva como pergunta.

### Dependências do export (uma vez)

```bash
pip install -r skills/sys-deck/requirements.txt
playwright install chromium
```

`qpdf` é opcional e só serve para a checagem final do PDF.

## Primeiro uso

Cole no agente:

> Use a skill sys-deck. Crie uma apresentação de `<tema>` para `<público>` em `<pasta>`. Cores e fonte: `<manual de marca / repositório de UI>`.
> Dados que tenho: `<lista, com a fonte de cada número>`. Exporte PDF e PPTX no final.

O fluxo completo, as regras e a tabela de erros do lint estão em [`skills/sys-deck/SKILL.md`](skills/sys-deck/SKILL.md).

## Teste rápido (sem marca nenhuma)

```bash
cd skills/sys-deck
python scripts/build_deck.py assets/catalog-deck --export     # 19 slides de exemplo (dados fictícios) em PDF + PPTX
python scripts/lint_deck.py assets/catalog-deck               # deve terminar sem erros
```

## Estrutura

```
.claude-plugin/        plugin.json e marketplace.json
skills/sys-deck/
  SKILL.md             fluxo, regras, ferramentas, tabela de erros do lint, exportação
  assets/              base.css, 115 ícones, temas, catalog-deck (19 templates), example-deck (portfólio)
  references/          workflow, design-rules, copywriting, catalog, icons, charts, images, checklist, ...
  scripts/             build_deck, lint_deck, find_icon, make_chart, make_image, check_contrast,
                       scan_repo_tokens, export_pdf (PDF + PPTX), verify_pdf, verify_pptx, make_qr
  requirements.txt
LICENSE                MIT
licenses/              licença de terceiros
```

## Licença

MIT (ver `LICENSE`). O arquivo `aesthetic-direction.md` mantém a licença original (Apache 2.0), citada abaixo.

## Créditos

`skills/sys-deck/references/aesthetic-direction.md` vem da skill `frontend-design` da Anthropic, sob Apache 2.0
(texto da licença em `licenses/frontend-design-APACHE-2.0.txt`).
