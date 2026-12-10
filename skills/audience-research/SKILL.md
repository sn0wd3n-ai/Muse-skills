---
name: audience-research
description: Use quando quiser avaliar se a audiência de um criador ou marca no Instagram combina com um mercado-alvo, usando sinais públicos de perfil, dados de audiência da própria conta e comentários. Sem demografia de terceiros. Só Instagram, pela conta conectada.
version: 2.1.0-muse
author: Muse
license: MIT
---

# Pesquisa de Audiência (Instagram)

**Status: PARCIAL (testado 2026-12-09).** A demografia da PRÓPRIA
conta funciona de verdade: idade, gênero, país, cidade, idioma e
horários ativos vêm em `analytics-account-insights` (last-28d) e em
`insights-account` (last_30_days). A demografia de TERCEIROS
continua impossível — não existe endpoint. Para terceiros, o que
funciona é: perfil + posts + `analytics-metric-cards` +
`analytics-follower-count-delta` (série diária) +
`fetch-post-comments` (idioma e tipo de quem engaja).

> **Conta:** use sempre a conta de Instagram conectada de quem está
> usando. Primeiro passo: `/opt/hatch/bin/instagram-cli accounts` e
> usar o `user_fbid` retornado como `--account-id <user_own_fbid>`.

## Quando usar

- verificar se a audiência de um criador combina com um mercado
- comparar o encaixe de audiência entre criadores
- avaliar oportunidade de patrocínio/parceria
- entender quem parece engajar com uma conta

## Fluxo

### 1. Própria conta — audiência real (insights)

```sh
/opt/hatch/bin/instagram-cli analytics-account-insights --account-id <user_own_fbid> --time-range last-28d
/opt/hatch/bin/instagram-cli insights-account --account-id <user_own_fbid> --time-range last_30_days
```

Esses comandos incluem demografia da audiência e horários ativos.
O que vem de fato: `follower_demographics` com idade, gênero, país,
cidade e idioma; `follower_active_times` por dia/hora (fuso
America/Sao_Paulo em `insights-account`); `views_by_content_type` e
`views_by_follow_type`. O que NÃO vem: `top_content_by_views` veio
`null` em last-28d e last-7d (2026-12-09) — não prometa top-conteúdo;
use o breakdown por tipo de conteúdo de `insights-account` e `posts`
da própria conta. `engagement_rate` e `popular_topics_with_followers`
também vieram vazios/indisponíveis. `analytics-metric-metadata`
exige `--metric-name` (ex.: `--metric-name
instagram_organic_media_content_views_count`).
Use o nome de exibição das métricas devolvido por
`analytics-metric-metadata`. Não descreva contagens de eventos como
pessoas, nem métricas de contas como pessoas.

### 2. Outra conta — só sinais públicos

```sh
/opt/hatch/bin/instagram-cli profile --account-id <user_own_fbid> --username <username>
/opt/hatch/bin/instagram-cli posts --account-id <user_own_fbid> --username <username> --limit 50
/opt/hatch/bin/instagram-cli analytics-metric-cards --account-id <user_own_fbid> --username <username> --days 28
/opt/hatch/bin/instagram-cli analytics-follower-count-delta --account-id <user_own_fbid> --username <username> --days 28
```

Extraia: país/idioma da bio, nicho, idioma dos posts, links na bio.
Não existe endpoint de demografia de terceiros — não invente idade,
gênero, cidade ou país da audiência de outra pessoa.

- `analytics-follower-count-delta --days 28` devolve a série DIÁRIA
  de seguidores (ex.: @evolving.ai +64.584, +1,3% em 28d) — use como
  sinal de tração. `analytics-metric-cards` devolve `avg_comments`,
  `posts_per_week` e `posts_at`; `avg_likes` é pouco confiável
  (muitos zeros/nulos por likes ocultos) — prefira comentários.
  `posts_per_week` é inflado quando `posts_in_covered_days` bate o
  teto de 100. O perfil pode vir com `country: null` e
  `current_city: null` mesmo em contas grandes — não assuma
  localização do criador.

### 3. Quem engaja (comentários dos posts recentes)

```sh
/opt/hatch/bin/instagram-cli fetch-post-comments --account-id <user_own_fbid> --post-ids <media_id> --limit 50
```

Idioma, perguntas e qualidade dos comentários são sinais de encaixe.
Siga `comment-mining` para classificar.

Com amostra de 50 comentários do post de maior engajamento dá para
classificar o idioma predominante de quem engaja (ex.: @evolving.ai
37/50 com marcadores de inglês, 0/50 de português; @uncover.ai 32/50
inglês — testado em 2026-12-09). Isso sustenta um veredito de
encaixe por idioma com confiança Média — mas nunca traduza isso em
idade, gênero, país ou cidade da audiência.

### 4. Quem a própria conta segue / quem a segue (só a própria lista)

```sh
/opt/hatch/bin/instagram-cli followers --account-id <user_own_fbid> --count 25
/opt/hatch/bin/instagram-cli following --account-id <user_own_fbid> --count 200
```

A lista de seguidores/seguindo de TERCEIROS não é suportada — só a
lista da conta conectada. Use-a só quando o pedido for sobre a
própria audiência.

### 5. Pontuar o encaixe e rotular a confiança

Compare com o mercado-alvo da pessoa (país, idioma, nicho, faixa de
tamanho) e rotule: encaixe Alto/Médio/Baixo, confiança Alta/Média/Baixa,
sempre com a evidência ao lado.

## Formato de saída

```markdown
# Pesquisa de Audiência: @{username}

## Resumo do encaixe
- Mercado-alvo:
- Encaixe: Alto/Médio/Baixo
- Confiança: Alta/Média/Baixa

## Evidência
| Sinal | Evidência | Fonte |
|---|---|---|

## Notas sobre a audiência
- Geografia:
- Idioma:
- Encaixe de nicho/conteúdo:
- Qualidade dos comentários:

## Recomendação de patrocínio
- Bom encaixe / Talvez / Encaixe ruim
- Por quê:
```

## O que NÃO prometer

- Não infira demografia exata a partir de impressão. Use a evidência
  disponível e rotule as suposições.
- Não prometa detalhes de audiência de plataformas que não expõem
  isso publicamente — aqui, nenhuma demografia de terceiros.
- Não ignore a diferença entre onde o criador está e onde a audiência
  dele está (quando houver evidência dos dois lados).
- Não use características sensíveis (idade, gênero) para selecionar
  candidatos — elas nem são devolvidas pelo conector.
- Não prometa top-conteúdo por views, taxa de engajamento da conta
  nem tópicos populares dos seguidores: vieram vazios/indisponíveis
  nos insights da própria conta em 2026-12-09.
- Não use likes de `posts` como medida de engajamento de terceiros:
  vêm frequentemente zerados ou nulos; use comentários e
  `follower-count-delta`.
