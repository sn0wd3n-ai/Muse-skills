---
name: social-listening-brief
description: Use quando quiser um briefing sobre o que as pessoas estão dizendo no Instagram sobre uma marca, produto, tema ou nicho, a partir de comentários, feed e posts públicos. Foto única, não monitoramento contínuo. Só Instagram, pela conta conectada.
version: 2.1.0-muse
author: Muse
license: MIT
---

# Briefing de Escuta Social (Instagram)

**Status: PARCIAL (testado 2026-12-09, tema Jensen Huang / NVIDIA).**
Não há busca por palavra-chave, hashtag ou monitoramento contínuo,
nem Reddit/TikTok/YouTube. Esta skill faz uma foto única do que está
visível no Instagram conectado — e, para tema de notícia, 100% do
sinal veio de contas de nicho + comentários: feed, salvos, curtidos
e comentados renderam zero sobre o tema. O briefing existe (200
comentários lidos em 4 posts), com cobertura declarada e fallback
web marcado.

> **Conta:** use sempre a conta de Instagram conectada de quem está
> usando. Primeiro passo: `/opt/hatch/bin/instagram-cli accounts` e
> usar o `user_fbid` retornado como `--account-id <user_own_fbid>`.

## Quando usar

- "o que estão falando sobre X?"
- achar reclamações ou elogios sobre um produto
- resumir a conversa recente sobre um tema
- comparar o tom da conversa entre contas do nicho

## Fluxo

### 1. Definir tema, apelidos, nomes de concorrentes e janela

Sem isso, a busca vira pescaria. Pergunte o que faltar.

### 2. Achar os posts relevantes (sem busca por palavra-chave)

Como não há busca por tema, chegue aos posts por contas:

```sh
/opt/hatch/bin/instagram-cli account-search --account-id <user_own_fbid> --query "<marca ou tema>" --count 10
/opt/hatch/bin/instagram-cli posts --account-id <user_own_fbid> --username <a>,<b> --limit 50
/opt/hatch/bin/instagram-cli feed --account-id <user_own_fbid> --variant following
/opt/hatch/bin/instagram-cli saved-posts --account-id <user_own_fbid> --limit 50
/opt/hatch/bin/instagram-cli recently-liked-posts --account-id <user_own_fbid> --limit 10
/opt/hatch/bin/instagram-cli recently-commented-posts --account-id <user_own_fbid> --limit 10
```

Liste as contas usadas e a janela — isso é a cobertura real do briefing.

- **As fontes pessoais não são equivalentes às do nicho.** No teste
  de 2026-12-09, feed (5 posts), salvos (50 de 134), curtidos (10 de
  599) e comentados (10 de 60) renderam **zero** sobre o tema — o
  feed de seguidos é minúsculo e eclético e só rende se o tema
  coincidir com o consumo da pessoa. Para tema de notícia, comece
  pelas contas do nicho; use as fontes pessoais como complemento e
  declare o que cada uma rendeu.
- **Esquemas diferentes por comando:** `posts`/`feed` usam
  `post_caption` + `url`; `saved-posts`/`recently-liked`/
  `recently-commented` usam `post_caption_text` +
  `media_permalink` + `author_info.name`. Quem lê `post_caption`
  nesses últimos acha que veio tudo vazio. E `fetch-post-comments`
  devolve os comentários dentro de `post_groups[].comments`, não
  num campo `comments` de topo.

### 3. Ler os comentários dos posts relevantes

```sh
/opt/hatch/bin/instagram-cli fetch-post-comments --account-id <user_own_fbid> --post-ids <media_id> --limit 50
```

Classifique com `comment-mining`: perguntas, objeções, elogios,
reclamações, intenção de compra.

- Cobertura por post é baixa quando o post é grande: no teste, o
  post com 1.094 comentários rendeu 50 lidos (4,6% — limite do
  fetch). O briefing é uma amostra da amostra; declare a cobertura
  por post.

### 4. Complemento explícito na web pública (fallback)

Use `browser.search` / `social.search` para o tema e marque:
"fonte: busca pública na web". Nunca apresente isso como escuta
completa do Instagram nem como monitoramento.

- **Compare IG × imprensa e marque a divergência:** no teste de
  2026-12-09, a imprensa cobria chips/contrabando e o Instagram
  cobria caso pessoal/teatro/dinheiro. Sem o fallback web, o
  briefing perderia os fatos; sem o Instagram, perderia o tom.

### 5. Agrupar temas, separar o tom e recomendar ações

- Separe positivo, negativo, neutro e misto — sem tirar média de
  sentimento entre comunidades muito diferentes. Sentimento não é
  agregável numa média única: os comentários misturam ironia,
  acusação, defesa e conspiração — o tom é uma caracterização
  qualitativa, não um número.
- Diga o volume (Baixo/Médio/Alto) **dentro da cobertura lida**,
  não do mercado inteiro.

## Formato de saída

```markdown
# Briefing de Escuta Social: {tema}

## Resumo executivo
- Principal conclusão:
- Volume na cobertura lida: Baixo/Médio/Alto
- Tom: Positivo/Neutro/Negativo/Misto
- Confiança: Alta/Média/Baixa
- Cobertura: {contas e janela lidas}

## Principais temas
| Tema | Tom | Evidência | Citação/fonte representativa |
|---|---|---|---|

## Posts relevantes
- [fonte](url) — por que importa

## Riscos / oportunidades
- ...

## Ações recomendadas
1. ...
```

## O que NÃO prometer

- Não finja que é monitoramento exaustivo. É pesquisa de dados
  públicos, numa foto única e com cobertura declarada.
- Não use engajamento como prova de verdade.
- Não afirme que "ninguém fala de X" porque a busca não achou:
  sem busca por palavra-chave, ausência de evidência não é
  evidência de ausência.
- Não prometa outras plataformas — só Instagram (+ busca pública
  na web como complemento marcado).
