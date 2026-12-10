# Ícones

A skill traz **115 ícones** de traço (grade 24, traço 1.8, pontas redondas) em `assets/icons.json`, com palavras-chave em português e inglês.
Você nunca precisa desenhar um ícone do zero na maioria dos casos. **Todo card, serviço, estatística, passo e contato leva um ícone.**

## Passo a passo para escolher

1. Pense no **conceito** do item (não na palavra literal): "prazo de entrega" → tempo; "economia" → redução de custo.
2. Busque: `python scripts/find_icon.py prazo entrega` (aceita várias palavras; mostra os melhores com o código pronto).
3. Escolha pelo significado, não pelo enfeite. Se dois servem, use o mais simples.
4. Escreva no slide: `{{icon:clock}}` (40px) ou `{{icon:clock:28}}` (tamanho em px). O build troca pelo SVG.
5. Não achou? Tente um sinônimo ou o conceito mais amplo. Ainda nada? Use um genérico seguro (`check-circle`, `target`, `layers`, `star`, `sparkles`)
   ou crie um novo (abaixo). `python scripts/find_icon.py --list` lista todos; `--sheet icones.png` gera a folha visual.

## Conceito → ícone (atalhos)

| Conceito | Ícone | Conceito | Ícone |
|---|---|---|---|
| prazo, tempo, duração | `clock` · `hourglass` · `calendar` | crescimento, aumento | `trend-up` · `arrow-up-right` · `rocket` |
| queda, redução, economia | `trend-down` · `arrow-down-right` | dinheiro, preço, receita | `dollar` · `wallet` · `credit-card` · `receipt` |
| meta, objetivo, foco | `target` · `flag` · `compass` | resultado, conquista | `trophy` · `award` · `star` |
| cliente, pessoa | `user` · `users` · `user-check` | equipe, time | `users` |
| empresa, indústria | `building` · `factory` · `briefcase` | loja, comércio, venda | `store` · `cart` · `tag` |
| processo, operação | `settings` · `layers` · `branch` · `refresh` | análise, diagnóstico | `search` · `chart-bar` · `chart-line` |
| dados, sistema, TI | `database` · `server` · `cloud` · `cpu` · `code` | IA, automação | `sparkles` · `bot` · `cpu` |
| segurança, garantia | `shield` · `shield-check` · `lock` | documento, contrato | `doc` · `pen` · `clipboard-check` |
| comunicação, contato | `message` · `phone` · `mail` · `megaphone` | local, região | `pin` · `map` · `globe` |
| ideia, inovação | `lightbulb` · `sparkles` | qualidade, certificação | `award` · `check-circle` · `shield-check` |
| energia, elétrica | `bolt` · `plug` · `battery` · `sun` | sustentabilidade, ESG | `leaf` · `droplet` · `wind` · `sun` |
| engenharia, obra | `ruler` · `hard-hat` · `wrench` · `factory` | treinamento, conhecimento | `graduation` · `book` |
| parceria, acordo | `handshake` · `link` | risco, atenção | `alert` · `info` |
| sim / não | `check` / `x` | dúvida, FAQ | `help` |
| logística, entrega | `truck` · `box` | desempenho, eficiência | `gauge` · `trend-up` |

## Regras de uso

- Um conceito = um ícone, em todo o deck. Se `clock` significa "prazo" no slide 3, não use `calendar` para prazo no slide 9.
- Mesmo grupo = mesmo tamanho. Cards: caixa `.ico-box` 72×72 com ícone 40 (padrão de `{{icon:nome}}`). Listas: `{{icon:check:28}}`.
- A cor vem do contêiner: `.ico-box` (fundo `--brand`, ícone `--accent`), `.ico-box-alt` (fundo `--accent`, ícone `--brand`).
  Em card escuro use `.ico-box-alt`; em card claro use `.ico-box`.
- Nunca emoji. Nunca imagem de ícone baixada da internet. Nunca ícone sem texto ao lado.

## Criar um ícone novo (só se a busca falhar)

Crie `<deck>/icons.json` com o mesmo formato (o build junta com os da skill). O valor é o **miolo do SVG**, em grade **24×24**,
usando só traço (sem `fill`), com estes elementos: `<path d="..."/>`, `<circle cx cy r/>`, `<rect x y width height rx/>`, `<line x1 y1 x2 y2/>`, `<polyline points/>`.

```json
{ "painel-solar": "<path d=\"M3 8h18l-2 9H5z\"/><path d=\"M12 8v9\"/><path d=\"M8 17v3M16 17v3\"/>" }
```

Receita para desenhar bem:
1. Pense em 1 forma simples e reconhecível (≤ 5 elementos). Detalhe demais some em 40px.
2. Mantenha 2px de folga nas bordas (use coordenadas entre 2 e 22).
3. Cantos com `rx` 1–2; sem preenchimento; sem texto.
4. Use `stroke-linecap/linejoin` redondos (o build já aplica). Linhas paralelas com no mínimo 3 de distância.
5. Gere a folha (`find_icon.py --sheet folha.png --deck <deck>`) e **olhe** o ícone novo ao lado dos existentes. Se estiver estranho, simplifique.
6. Registre palavras-chave só se for reutilizar em outros decks (adicione em `assets/icon-keywords.json` da skill).
