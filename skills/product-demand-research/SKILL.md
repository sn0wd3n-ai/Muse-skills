---
name: product-demand-research
description: Use quando quiser validar uma ideia de produto, achar dores, sinais de demanda, objeções e linguagem exata do cliente a partir de comentários e posts do Instagram. Evidência de nicho, não validação de mercado. Só Instagram, pela conta conectada.
version: 2.1.0-muse
author: Muse
license: MIT
---

# Pesquisa de Demanda de Produto (Instagram)

**Status: PARCIAL (testado 2026-12-09, ideia "curso de IA para
iniciantes").** O Reddit, TikTok e YouTube do original não existem
aqui, e não há busca por palavra-chave. A demanda é medida nos
comentários de posts relevantes do Instagram — chegando aos posts
pelas contas do nicho e filtrando as legendas manualmente — e no
que a própria audiência pede. Evidência de nicho, nunca validação
de mercado: no teste, 151 comentários lidos em 4 posts deram sinal
MÉDIO, com confiança média — e zero evidência de disposição para
pagar.

> **Conta:** use sempre a conta de Instagram conectada de quem está
> usando. Primeiro passo: `/opt/hatch/bin/instagram-cli accounts` e
> usar o `user_fbid` retornado como `--account-id <user_own_fbid>`.

## Quando usar

- validar uma ideia de produto ou startup
- achar dores num nicho
- minerar comentários em busca de ideias de produto
- achar linguagem e objeções de quem compraria
- entender as alternativas que as pessoas usam hoje
- criar mensagens a partir da evidência de demanda

## Sinais para extrair

- reclamações repetidas
- "queria que existisse" / "tem alguma ferramenta" / "como faço"
- gambiarras, planilhas e processos manuais
- menções a comparação e alternativas
- intenção de compra
- objeções a soluções existentes
- palavras exatas que as pessoas usam para o problema

## Fluxo

### 1. Transformar a ideia em contas e posts para ler

Sem busca por palavra-chave, chegue à demanda pelas contas do nicho:

```sh
/opt/hatch/bin/instagram-cli account-search --account-id <user_own_fbid> --query "<categoria>" --count 10
/opt/hatch/bin/instagram-cli analytics-competitors --account-id <user_own_fbid> --limit 10
/opt/hatch/bin/instagram-cli posts --account-id <user_own_fbid> --username <a>,<b> --limit 50
```

Escolha os posts que falam do problema/categoria e liste a cobertura.

- Sem busca por palavra-chave, filtre as legendas dos posts das
  contas do nicho manualmente (ou com regex local por termos do
  problema). No teste de 2026-12-09, `posts` de 4 contas de IA
  devolveu 195 posts; a filtragem por legenda achou os 5 posts
  minerados. `posts` multi-autor pode trazer autores não pedidos —
  filtre por `username` e confira o `count`.
- `analytics-competitors` devolve contas parecidas com a própria
  conta, não do nicho — não use como fonte de contas para demanda.

### 2. Minerar os comentários desses posts

```sh
/opt/hatch/bin/instagram-cli fetch-post-comments --account-id <user_own_fbid> --post-ids <media_id> --limit 50
```

Siga `comment-mining` para classificar. Complete com o que a
própria audiência já pediu nos posts da conta conectada:

```sh
/opt/hatch/bin/instagram-cli posts --account-id <user_own_fbid> --limit 50
/opt/hatch/bin/instagram-cli recently-commented-posts --account-id <user_own_fbid> --limit 10
```

- `fetch-post-comments` traz no máximo 50 comentários por chamada:
  posts com 272–282 comentários ficaram com 18% de cobertura no
  teste — declare a cobertura por post e nunca trate a amostra como
  censo.
- **Volume de comentários não é demanda.** Armadilha confirmada em
  2026-12-09: num post "comente EDIT", os 50 comentários lidos eram
  100% ruído (25× "EDIT" + 25 respostas-bot). Classifique antes de
  contar: perguntas "como", pedidos de link, dores, objeções — e
  descarte CTA-spam.
- Nem todo post tem comentários legíveis: 1 de 5 posts do teste
  falhou com `"Could not load Instagram media entity"`, persistente
  no retry. Registre a falha e siga com os outros posts — não
  trate como zero comentários.
- Os comentários vêm dentro de `post_groups[].comments`, não num
  campo `comments` de topo.

### 3. Complemento explícito na web pública (fallback)

Use `browser.search` / `social.search` para o problema/categoria e
marque "fonte: busca pública na web". Não apresente como dado do
Instagram.

### 4. Agrupar e pontuar a demanda

- Agrupe dores, gatilhos, alternativas e resultados desejados.
- Pontue por frequência, intensidade, recência e indícios de
  disposição para pagar.
- Diga o que é evidência e o que é inferência.
- Nenhum comentário mencionar preço ou compra é evidência de nicho,
  não validação: no teste de 2026-12-09, zero comentários falavam
  de preço — o veredito foi MÉDIO justamente por isso.

## Formato de saída

```markdown
# Pesquisa de Demanda: {ideia/categoria}

## Veredito
- Sinal de demanda: Forte/Médio/Fraco
- Confiança: Alta/Média/Baixa
- Por quê:
- Cobertura: {contas, posts e comentários lidos}

## Dores
| Dor | Evidência | Linguagem exata | Fonte |
|---|---|---|---|

## Alternativas / gambiarras atuais
- ...

## Objeções e barreiras
- ...

## Ângulos de mensagem
- "..."

## Ideias de produto / testes
1. ...
```

## O que NÃO prometer

- Não afirme validação de mercado a partir de alguns comentários.
- Não ignore evidência negativa nem alternativas existentes.
- Não parafraseie a melhor linguagem do cliente — cite exatamente.
- Não prometa busca no Reddit, TikTok ou YouTube — fora do escopo.
- Não confunda volume de comentários com demanda: posts com CTA de
  palavra-chave ("comente X") geram só ruído.
- Não trate post com erro de leitura de comentários como post sem
  comentários — reporte a falha.
