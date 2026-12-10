---
name: outlier-post-finder
description: Use quando quiser achar posts do Instagram que performaram muito acima da média da própria conta ou de um concorrente. Calcula a linha de base por conta, marca os destaques por curtidas/comentários e por Views (na própria conta via insights; em terceiros, pela grade de Reels no navegador) e extrai ganchos e padrões. Só Instagram, pela conta conectada.
version: 2.0.0-muse
author: Muse
license: MIT
---

# Buscador de Posts em Destaque (Instagram)

**Status: PARCIAL — viável por completo para a PRÓPRIA conta, parcial
para terceiros.** Testado em 2026-12-09 (@evolving.ai, 4,9M seguidores,
e @lucasmonteiro_ia): as linhas de `posts` trazem curtidas e comentários
apenas, nunca Views, salvamentos ou compartilhamentos. Views só existem
nos insights da própria conta. Nenhuma rota de CLI entrega Views de
terceiros: `individual-post-insights` em mídia de terceiro devolve
`media_not_found`; `yt-dlp --dump-json` devolve `view_count: null`
(likes/comentários batem com o conector); a leitura de texto da página
do Reel mostra só likes/comentários. **Views de terceiros existem na
grade de Reels no navegador** — ver o passo 3B, confirmado em
2026-12-09: os 10 primeiros Reels de @evolving.ai exibiam Views
(342 mil a 1,9 mi), com ícone de olho, sem login.

> **Conta:** use sempre a conta de Instagram conectada de quem está
> usando. Primeiro passo: `/opt/hatch/bin/instagram-cli accounts` e
> usar o `user_fbid` retornado como `--account-id <user_own_fbid>`.

## Quando usar

- achar posts, Reels ou carrosséis que se destacaram de um criador
- analisar por que o conteúdo de uma conta está funcionando
- montar um arquivo de referências a partir de posts de alto desempenho
- comparar a performance dos posts recentes de uma conta

## Fluxo

### 1. Resolver a conta e buscar os posts

```sh
/opt/hatch/bin/instagram-cli accounts
/opt/hatch/bin/instagram-cli posts --account-id <user_own_fbid> --username <username> --limit 50
```

- No mínimo 20 posts quando houver; com menos de 10, a confiança é
  baixa — diga isso.
- No máximo 50 posts por autor por chamada; no máximo 10 autores por
  chamada. Pagine com `--after <next_cursor>` quando precisar de uma
  janela maior, sem reutilizar cursor.
- `posts` pode devolver mais que o `--limit` pedido (teste em
  2026-12-09: `--limit 50` devolveu 101 posts de @evolving.ai, com
  `has_next_page=true`). Confira o campo `count` da resposta e use-o
  como tamanho real da amostra.
- Com vários `--username` numa só chamada, a resposta pode incluir
  posts de autores não pedidos. **Filtre as linhas por `username`
  antes de calcular qualquer mediana.**
- Algumas linhas vêm sem o campo `likes` (like count oculto no post).
  Trate `likes` ausente como dado faltante, não como zero — ou exclua
  a linha da base.
- Filtre por período/tipo quando o pedido pedir:

```sh
/opt/hatch/bin/instagram-cli posts --account-id <user_own_fbid> --username <username> --since 2026-01-01 --until 2026-02-01 --post-types POST,REEL --limit 50
```

### 2. Modo PRÓPRIA conta — com Views

```sh
/opt/hatch/bin/instagram-cli insights-media-list --account-id <user_own_fbid> --time-range last_30_days --content-type reels
/opt/hatch/bin/instagram-cli analytics-account-insights --account-id <user_own_fbid> --time-range last-28d --include-top-content
/opt/hatch/bin/instagram-cli individual-post-insights --account-id <user_own_fbid> --post <media_id>
```

Use o nome de exibição da métrica devolvido por
`analytics-metric-metadata` e nunca atribua o total da conta a um
post individual.

### 3. Modo OUTRA conta — só curtidas e comentários

```sh
/opt/hatch/bin/instagram-cli analytics-top-post --account-id <user_own_fbid> --username <username> --days 30 --include-text
/opt/hatch/bin/instagram-cli analytics-metric-cards --account-id <user_own_fbid> --username <username> --days 28
```

Aqui a métrica principal é curtidas (+ comentários como apoio).
`analytics-top-post` devolve o post mais curtido da janela — confira
a data devolvida, pois ele pode ser de fora da janela pedida.

### 3B. Modo OUTRA conta — Views pela grade de Reels no navegador

Nenhuma rota de CLI devolve Views de terceiros, mas a grade de Reels
do perfil no navegador mostra Views em cada miniatura (ícone de olho
+ número). Confirmado em 2026-12-09, sem login, em
`instagram.com/evolving.ai/reels/`: os 10 primeiros Reels exibiam
511 mil, 1,7 mi, 1,5 mi, 1,4 mi, 714 mil, 342 mil, 1,9 mi, 505 mil,
778 mil e 771 mil Views.

- Abra a aba de Reels do perfil no navegador
  (`instagram.com/<username>/reels/`) e anote as Views dos primeiros
  Reels da grade, na ordem em que aparecem. Use esses números como a
  base de Views de terceiros — calcule a mediana da grade e o lift de
  cada Reel contra ela, como no passo 4.
- Não abra o Reel individual para pegar Views: a página individual
  mostra só curtidas e comentários (ex.: o Reel da NVIDIA DGX Station
  mostrou 203,3 mil curtidas e 1,8 mil comentários, sem Views).
- A grade de Posts (fotos/carrosséis) não mostra número nenhum por
  padrão — só o ícone de carrossel. Views pela grade valem só para
  Reels.
- Os números da grade são arredondados (mil/mi) — trate-os como
  aproximados e nunca misture essa base com os insights exatos da
  conta própria. Se a grade não carregar ou não mostrar os números,
  volte para curtidas + comentários e diga que as Views não puderam
  ser lidas desta vez.

### 4. Calcular a linha de base (por conta, nunca misturada)

- Use a **mediana**, não a média — um viral não pode distorcer a base.
- Calcule a base separada por conta e, quando der, por formato
  (Reel x carrossel x post único).
- `lift = métrica do post / mediana da conta`
  - **Destaque enorme:** 5x ou mais
  - **Destaque forte:** 2x a 5x
  - **Destaque leve:** 1,5x a 2x
- Nunca compare Views brutas de uma conta enorme com uma pequena
  sem o contexto da base de cada uma.

### 5. Enriquecer os vencedores

```sh
/opt/hatch/bin/instagram-cli post --account-id <user_own_fbid> --id <media_id>
/opt/hatch/bin/instagram-cli fetch-post-comments --account-id <user_own_fbid> --post-ids <media_id> --limit 50
/opt/hatch/bin/instagram-cli media-understanding --account-id <user_own_fbid> --media-ids <media_id>
```

Explique o que parece ter funcionado: gancho, tema, formato,
gatilho emocional, novidade, prova/autoridade, debate nos comentários.
Cite só a legenda/descrição devolvida — nunca invente fala de vídeo.

- `media-understanding` funciona em mídia de terceiros e é o melhor
  enriquecimento disponível para concorrentes: devolve resumo semântico
  (contexto social/cultural, humor) e narrativa por slide, mas nenhuma
  métrica. Use-o para explicar *por que* o post funcionou, nunca para
  medir quanto.
- `fetch-post-comments` e `fetch-post-likers` também funcionam em posts
  de terceiros e servem para a análise de comentários dos destaques.

## Formato de saída

```markdown
# Posts em Destaque: @{username}

## Resumo
- Amostra: {n} posts
- Janela: {janela}
- Métrica principal: {curtidas | Views (conta própria via insights; terceiros via grade de Reels no navegador)}
- Linha de base: mediana = {valor}
- Confiança: Alta/Média/Baixa

## Maiores destaques
| Posição | Post | Data | Métrica | Lift | Por que provavelmente funcionou |
|---:|---|---|---:|---:|---|

## Padrões que se repetem
1. **Nome do padrão** — evidência e exemplos.

## Ganchos para adaptar
- "Gancho exato da legenda"

## Ideias de conteúdo a partir dos destaques
1. ...

## Notas e ressalvas
- Fonte: Instagram conectado; para terceiros, Views só pela grade de Reels no navegador (aproximadas) — nunca pelo conector.
- Amostra pequena é direcional, não definitiva.
```

## O que NÃO prometer

- Não prometa Views de terceiros por nenhuma rota de CLI: nem `posts`,
  nem `post --id`, nem `individual-post-insights`, nem `yt-dlp`
  (`view_count: null`), nem leitura de texto da página do Reel.
  A única rota para Views de terceiros é a grade de Reels no navegador.
- Não confie no `--limit` de `posts` como tamanho da amostra nem
  presuma que uma chamada multi-autor só traz os autores pedidos:
  confira `count` e filtre por `username`.
- Não use a página individual do Reel para pegar Views de terceiros:
  ela mostra só curtidas e comentários.

- Não chame o post de maior número bruto de "melhor destaque" sem
  comparar com a base da própria conta.
- Não misture métricas de plataformas diferentes numa só base — aqui
  só existe Instagram.
- Não invente citações de transcrição. Cite só legenda/texto visível.
- Não prometa TikTok, YouTube Shorts ou X — fora do escopo.
