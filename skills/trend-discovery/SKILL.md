---
name: trend-discovery
description: Use quando quiser descobrir o que está ganhando tração no Instagram do seu nicho — temas, formatos e ganchos que se repetem — a partir do seu feed, dos salvos, dos concorrentes e dos comentários. Direcional, sem feed de tendências nem busca por hashtag. Só Instagram, pela conta conectada.
version: 2.1.0-muse
author: Muse
license: MIT
---

# Descoberta de Tendências (Instagram)

**Status: PARCIAL — tendências inferidas a partir de posts de
várias contas do nicho, não um feed de tendências.**
Não existe feed de trending, busca por hashtag, sons populares ou
busca por palavra-chave no conector. O que esta skill faz é juntar
vários sinais do Instagram conectado e dizer o que se repete — com
confiança rotulada. Testado em 2026-12-09 no nicho de IA (5 contas,
186 posts): a inferência multi-fonte produziu um briefing útil com
7 tendências confirmadas em 3–5 contas, mas o resultado depende
quase todo de `posts --username` numa lista manual de contas do
nicho — feed, stories, salvos e `analytics-competitors` contribuem
pouco (ver §2).

> **Conta:** use sempre a conta de Instagram conectada de quem está
> usando. Primeiro passo: `/opt/hatch/bin/instagram-cli accounts` e
> usar o `user_fbid` retornado como `--account-id <user_own_fbid>`.

## Quando usar

- achar tendências num nicho ou categoria
- descobrir ideias de Reels e formatos
- montar um briefing semanal de tendências
- decidir em quais formatos/ângulos vale apostar

## Fluxo

### 1. Definir nicho, região e janela de tempo

Peça o que faltar. Sem nicho definido, a "tendência" vira achismo.

### 2. Juntar sinais do Instagram conectado

**Fonte principal — posts recentes de contas do nicho (lista
manual).** Descubra 3–6 contas do nicho (a pessoa indica, ou
reaproveite contas que ela já segue/cita) e leia os posts recentes
de cada uma:

```sh
/opt/hatch/bin/instagram-cli posts --account-id <user_own_fbid> --username <conta-do-nicho> --limit 15
```

- **Atenção: `--limit` não é respeitado.** Testado em 2026-12-09:
  `--limit 15` devolveu 30–45 posts por conta, incluindo posts de
  mais de 1 ano atrás. **Filtre por `created_at`** e use só a
  janela pedida (ex.: últimos 7 dias) — sem isso, temas antigos
  parecem tendência atual.
- Para cada conta, aplique `outlier-post-finder` nos posts da
  janela: o que se destaca agora é um sinal mais forte que um post
  isolado.

**Fontes secundárias (use com ressalvas — testado 2026-12-09):**

```sh
/opt/hatch/bin/instagram-cli feed --account-id <user_own_fbid> --variant following
/opt/hatch/bin/instagram-cli stories-tray --account-id <user_own_fbid> --count 25
/opt/hatch/bin/instagram-cli saved-posts --account-id <user_own_fbid> --limit 50
/opt/hatch/bin/instagram-cli fetch-post-comments --account-id <user_own_fbid> --post-ids <post_id real> --limit 30
```

- `feed --variant following`: amostra pequena e ruidosa (teste:
  5 posts, 1 fora do nicho). Não use como fonte principal.
- `stories-tray`: só vale se a pessoa segue contas do nicho
  (teste: 0 contas de IA entre 25 trays — seguidos
  pessoais/locais). Verifique antes de prometer.
- `saved-posts`: reflete o interesse pessoal de quem usa, não o
  nicho (teste: 134 salvos, maioria fora do nicho). Use como "o que
  a pessoa achou digno de guardar", não como tendência.
- `fetch-post-comments`: funciona, mas **só com o `post_id`
  numérico real** vindo do JSON de `posts` — um id inventado
  devolve `Could not load Instagram media entity`. Serve para
  medir sentimento da audiência (ex.: medo/fascínio com curtas
  100% em IA). Peça no máximo 30 comentários por post: é
  amostra, não censo.

**Não use para descobrir concorrentes de nicho:**

- `analytics-competitors` devolve contas parecidas com o perfil
  de quem usa ("similar_accounts"), não concorrentes do nicho
  (teste: devolveu corretor de imóveis e maquiadora para um
  perfil de IA). **A lista de contas do nicho é manual.**
- `creator-best-practices` e `post-coach` funcionam, mas dão
  orientação genérica de criação — não são dado de tendência.

### 3. Complemento explícito na web pública (fallback, não API)

Quando o Instagram conectado não basta, use `browser.search` /
`social.search` para buscar o tema publicamente e marque no relatório:
"fonte: busca pública na web". Isso não é monitoramento nem dado do
Instagram — é contexto.

### 4. Normalizar, agrupar e ranquear

- Guarde por evidência: link do post, criador, métrica, data, tema,
  formato, gancho.
- Agrupe por tema, formato, gancho ou problema da audiência.
- Só chame de tendência o que aparece em **mais de uma fonte** ou
  em mais de um criador. Um post só é exemplo, não tendência.
- Ranqueie por força da evidência e relevância para o nicho, não
  só por curtidas.

### 5. Transformar em ideias que a pessoa consegue fazer

## Formato de saída

```markdown
# Briefing de Tendências: {nicho}

## Tendências que valem ação
| Tendência | Evidência | Por que importa | Ângulo de conteúdo |
|---|---|---|---|

## Formatos / ganchos que se repetem
- ...

## Posts de exemplo para estudar
- [gancho/título](url) — por que importa

## Ideias de conteúdo
1. ...

## Ressalvas
- Sinais do Instagram conectado + busca pública; não é um feed oficial de tendências.
- Evidência direcional, salvo repetição em várias fontes.
```

## O que NÃO prometer

- Não chame algo de tendência a partir de um só post, salvo se a
  pessoa pediu só exemplos.
- Não prometa sons em alta, hashtags em alta ou ranking de tendências
  — não existem no conector.
- Não recomende entrar numa tendência que não combina com a marca
  ou a audiência da pessoa.
- Não apresente a busca pública na web como dado do Instagram.
- Não apresente `analytics-competitors` como descoberta de
  concorrentes do nicho — ele devolve contas parecidas com o
  perfil de quem usa, não com o nicho.
- Não trate `feed`, `stories-tray` ou `saved-posts` como
  representativos do nicho sem checar: no teste de 2026-12-09
  nenhum dos três refletia o nicho de IA do usuário.
- Não confie no `--limit` de `posts --username`: filtre por
  `created_at` antes de chamar qualquer tema de tendência.
