# skill-pptx

Skill única (`sys-deck`) para gerar apresentações 16:9 com padrão visual fixo e exportar para PDF e PPTX.

Une três partes que antes eram skills separadas:

| Parte | O que faz |
|---|---|
| Design system dos slides | Estrutura, hierarquia, cards, ícones e grade de 8px fixos. Só as cores mudam, por arquivo de tema |
| Exportação para PDF e PPTX | Os dois em 16:9, com links clicáveis, sem blocos cinza no iPhone, comprimidos e verificados |
| Direção estética | Critério para escolher paleta, fonte e tom quando a marca não define o visual |

**Saída:** `dist/deck.html`, `dist/<slug>.pdf` e `dist/<slug>.pptx`. No `.pptx` cada slide é uma imagem em tela cheia com links clicáveis e o texto nas notas; o texto não é editável (para editar, altere o HTML e reexporte).

## O que a skill impõe

- Canvas 1920×1080, margens de 128px, escala tipográfica fechada (96 / 64 / 40 / 28 / 24 px).
- Cor só por variável de tema. O contraste do tema é validado por script (`check_contrast.py`).
- Sem sombra, blur ou `backdrop-filter`, porque no PDF o iPhone os renderiza como blocos cinza.
- Uma ideia por slide, e nunca inventar cor de marca, número ou cliente.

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

### Dependências do export de PDF (uma vez)

```bash
pip install -r skills/sys-deck/requirements.txt
playwright install chromium
```

`qpdf` é opcional e só serve para a checagem final do PDF.

## Primeiro uso

Cole no Claude Code:

> Use a skill sys-deck. Leia as cores e a fonte do nosso repositório de UI (rode `scan_repo_tokens.py` em `<pasta-da-lib-de-ui>`),
> crie `assets/themes/theme-<marca>.css`, valide o contraste e monte o deck em `<caminho>`. Depois exporte PDF e PPTX (`build_deck.py --export`) e verifique os dois.

O fluxo completo, as regras e a tabela de problemas do export estão em [`skills/sys-deck/SKILL.md`](skills/sys-deck/SKILL.md).

## Estrutura

```
.claude-plugin/        plugin.json e marketplace.json
skills/sys-deck/
  SKILL.md             fluxo, regras e exportação de PDF e PPTX
  assets/              base.css, ícones, temas, deck de exemplo (dados fictícios)
  references/          princípios, tokens, componentes, layouts, checklist, direção estética, links e iOS
  scripts/             build_deck, check_contrast, scan_repo_tokens, export_pdf (PDF + PPTX), verify_pdf, verify_pptx, make_qr
  requirements.txt
LICENSE                MIT
licenses/              licença de terceiros
```

## Licença

MIT (ver `LICENSE`). O arquivo `aesthetic-direction.md` mantém a licença original (Apache 2.0), citada abaixo.

## Créditos

`skills/sys-deck/references/aesthetic-direction.md` vem da skill `frontend-design` da Anthropic, sob Apache 2.0
(texto da licença em `licenses/frontend-design-APACHE-2.0.txt`).
