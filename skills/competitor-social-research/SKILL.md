---
name: competitor-social-research
description: Use quando quiser comparar concorrentes no Instagram, descobrir o que está funcionando num nicho, medir cadência e formatos e achar brechas de conteúdo. Só Instagram, pela conta conectada de quem está usando, com métricas públicas para terceiros.
version: 2.1.0-muse
author: Muse
license: MIT
---

# Pesquisa de Concorrentes (Instagram)

**Status: PARCIAL (só Instagram). Testado em 2026-12-09**
(@lucasmonteiro_ia vs @evolving.ai, @uncover.ai, @openai): a
comparação dentro do Instagram funciona — perfil, posts,
metric-cards, top-post e follower-delta rodaram para os 4 handles.
A comparação multi-plataforma do original (TikTok, YouTube,
LinkedIn, Facebook, X, Threads) não existe sem API externa.
Métricas privadas de terceiros (Views, saves, shares) não existem,
e a lista de quem um concorrente segue também não.

> **Conta:** use sempre a conta de Instagram conectada de quem está
> usando. Primeiro passo: `/opt/hatch/bin/instagram-cli accounts` e
> usar o `user_fbid` retornado como `--account-id <user_own_fbid>`.

## Quando usar

- comparar concorrentes no Instagram
- descobrir o que está funcionando num nicho
- medir cadência de postagem, formatos, temas e engajamento
- identificar brechas de conteúdo e oportunidades
- montar um briefing de estratégia a partir de pesquisa de concorrentes

## Fluxo

### 1. Definir os concorrentes

Use os handles/URLs que a pessoa informar. Se ela der só o nome da
empresa, busque candidatos e confirme antes de analisar:

```sh
/opt/hatch/bin/instagram-cli account-search --account-id <user_own_fbid> --query "<nome da empresa>" --count 10
```

Candidatos são possibilidades, não identidades verificadas. Se houver
ambiguidade, peça para a pessoa escolher pelo usuário e nome completo.
Nunca chute um handle. Para descobrir concorrentes parecidos com a
própria conta:

```sh
/opt/hatch/bin/instagram-cli analytics-competitors --account-id <user_own_fbid> --limit 10
```

Ordem de similaridade não é ranking de performance.

> **Cuidado:** `analytics-competitors` devolve "similar accounts"
> do grafo da própria conta e pode ser irrelevante para o nicho:
> no teste de 2026-12-09 trouxe 10 contas (corretor, maquiadora,
> academia...), só 2 com alguma relação com IA. Use-o como ponto
> de partida, nunca como lista final de concorrentes — prefira os
> handles que a pessoa informar ou que aparecem como referência
> no nicho.

### 2. Foto de perfil de cada concorrente

```sh
/opt/hatch/bin/instagram-cli profile --account-id <user_own_fbid> --username <username>
```

Seguidores, bio/posicionamento, links, verificação.

### 3. Conteúdo recente (janela igual para todos)

```sh
/opt/hatch/bin/instagram-cli posts --account-id <user_own_fbid> --username <a>,<b>,<c> --limit 50
```

No máximo 10 handles por chamada e 50 posts por autor. Use a mesma
janela (`--since`/`--until`) para todos, para a comparação ser justa.

- Uma chamada com vários `--username` pode devolver posts de autores
  não pedidos (teste em 2026-12-09: `uncover.ai,openai` devolveu 279
  posts de 37 autores) e mais que o `--limit` por autor (uncover.ai
  devolveu 100 com `--limit 50`). **Filtre as linhas por `username`
  e confira o campo `count` antes de calcular medianas ou cadência.**
- Algumas linhas vêm sem o campo `likes` (like count oculto no
  post); trate como dado faltante, não como zero.

### 4. Comparar com métricas públicas

```sh
/opt/hatch/bin/instagram-cli analytics-metric-cards --account-id <user_own_fbid> --username <a>,<b>,<c> --days 28
/opt/hatch/bin/instagram-cli analytics-top-post --account-id <user_own_fbid> --username <a>,<b>,<c> --days 30 --include-text
/opt/hatch/bin/instagram-cli analytics-follower-count-delta --account-id <user_own_fbid> --username <a>,<b>,<c> --days 28
```

Coloque os concorrentes numa só chamada para compartilharem a mesma
janela. Confira `window.complete` e `covered_days` em
`analytics-metric-cards` antes de comparar: contas de alto volume
podem não cobrir a janela pedida (teste em 2026-12-09: @evolving.ai
cobriu só 19,1 de 28 dias, limitado a 100 posts; @uncover.ai, 20,8).
Janela incompleta não invalida, mas precisa ser dita. Confira
também os erros de cada conta antes de comparar; série diária vazia
significa "sem histórico suficiente", não crescimento zero (teste:
@lucasmonteiro_ia teve só 4 pontos em 28 dias, delta 0, com a conta
ativa). Para a própria conta, use
`analytics-account-insights --time-range last-28d --include-top-content`.

### 5. Achar os destaques de cada um e analisar a estratégia

Aplique `outlier-post-finder` por concorrente (base própria de cada
um, com curtidas/comentários). Depois analise: pilares, formatos,
estilo de gancho, cadência, ofertas/CTAs, uso da personalidade do
criador e padrões de comentários (`comment-mining` nos melhores posts).

### 6. Brechas e oportunidades

- temas que os concorrentes evitam
- formatos que performam bem e poucos usam
- perguntas da audiência sem resposta
- ganchos fracos ou conteúdo repetitivo

## Formato de saída

```markdown
# Briefing de Concorrentes

## Resumo executivo
- Maior oportunidade:
- Concorrente para estudar de perto:
- Formato para testar primeiro:

## Foto dos concorrentes
| Concorrente | Seguidores | Cadência | Melhor formato | Notas |
|---|---|---:|---|---|

## O que está funcionando
### Concorrente A
- Pilares:
- Exemplos de destaque:
- Ganchos/formatos:

## Padrões entre concorrentes
1. ...

## Brechas e oportunidades
| Oportunidade | Evidência | Teste sugerido |
|---|---|---|

## Testes de conteúdo recomendados
1. ...

## Fontes
- [Post/perfil](url)
```

## O que NÃO prometer

- Não compare concorrentes só por número de seguidores. Engajamento
  e lift de destaque importam mais.
- Não apresente estratégia de concorrente como fato quando é inferência
  de conteúdo público. Use "parece" / "sugere".
- Não leia a lista de quem um concorrente segue — não é suportado:
  `followers --user-id <terceiro>` é bloqueado pelo servidor
  (HTTP 403, "reads only the linked account's followers") e
  `following` só lista a própria conta. Só a contagem
  (`following_count` no `profile`) existe.
- Não use `analytics-competitors` como lista de concorrentes do
  nicho sem checar um por um: a similaridade vem do grafo da
  própria conta e pode trazer perfis sem nenhuma relação com o tema.
- Não compare `analytics-metric-cards` entre contas sem conferir se
  todas cobriram a mesma janela (`window.complete` / `covered_days`).
- Não use métricas privadas de terceiros: só o que é público, mais
  os insights da própria conta.
- Não prometa outras plataformas — só Instagram.
