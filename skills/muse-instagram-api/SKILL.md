---
name: muse-instagram-api
description: Camada de dados do Muse para Instagram — substitui qualquer API externa de scraping. Use quando precisar buscar perfis, posts, comentários, curtidas, insights ou descobrir criadores, sempre pela conta de Instagram conectada de quem está usando, via instagram-cli. Sem chave de API, sem serviço externo.
version: 2.1.0-muse
author: Muse
license: MIT
---

# Muse Instagram API (camada de dados)

> **Esta skill substitui a antiga skill de API externa. Não existe API externa aqui.**
> Não há chave de API, não há serviço de scraping, não há endpoint
> externo. A única fonte de dados é o conector Instagram do Muse,
> através de `/opt/hatch/bin/instagram-cli`, usando a conta conectada de
> quem está usando.

## Regra nº 1 — resolver a conta (sempre o primeiro passo)

Em TODA execução, antes de qualquer outro comando:

```sh
/opt/hatch/bin/instagram-cli accounts
```

Pegue o `user_fbid` da conta que vai usar e passe como
`--account-id <user_own_fbid>` em todos os comandos seguintes.
Nunca passe o ID de outra pessoa como `--account-id`. Se `accounts`
voltar vazio, a conta não está conectada: rode `connect-url`, peça para
a pessoa conectar no Meta Accounts Center e rode `accounts` de novo.
Se um comando disser que o Instagram não está conectado, rode `accounts`
de novo e compare o `user_fbid` — ele pode ter mudado.

```sh
/opt/hatch/bin/instagram-cli connect-url
/opt/hatch/bin/instagram-cli accounts
```

## Comandos disponíveis (verificados em `instagram-cli help`)

Rode `instagram-cli help --account-id <user_own_fbid>` quando precisar
de um comando ou flag que não está listado aqui. Copie os nomes das
flags exatamente — flags desconhecidas podem ser ignoradas em silêncio.

### Contas e perfis

| Preciso de | Comando |
|---|---|
| Listar contas conectadas | `accounts` |
| Meu perfil | `profile --account-id <user_own_fbid>` |
| Perfil de outra conta | `profile --account-id <user_own_fbid> --username <username>` |
| Perfil por ID | `user-profile --account-id <user_own_fbid> --user-id <user_fbid>` |
| Buscar contas por nome/usuário | `account-search --account-id <user_own_fbid> --query "<nome>" --count 10` (máx. 20 por página; `--after <cursor>` pagina) |
| Meus seguidores | `followers --account-id <user_own_fbid> --count 25` (`--after <next_max_id>` pagina; `--sort-by follower_count` ranqueia) |
| Quem eu sigo (só a minha lista) | `following --account-id <user_own_fbid> --count 200` |
| Meus interesses | `current-interests --account-id <user_own_fbid>` |

### Posts, feed e salvos

| Preciso de | Comando |
|---|---|
| Meus posts | `posts --account-id <user_own_fbid> --limit 50` |
| Posts de até 10 contas | `posts --account-id <user_own_fbid> --username <a>,<b> --limit 50` |
| Filtrar por data/tipo/ordem | `posts --account-id <user_own_fbid> --username <u> --since 2026-01-01 --until 2026-02-01 --sort-order asc --post-types POST,REEL` |
| Um post por link ou ID | `post --account-id <user_own_fbid> --url https://www.instagram.com/reels/<shortcode>` |
| Feed de quem sigo / favoritos | `feed --account-id <user_own_fbid> --variant following` |
| Posts em que fui marcado | `tagged-posts --account-id <user_own_fbid> --limit 25` |
| Posts que curti / comentei | `recently-liked-posts --account-id <user_own_fbid> --limit 10` / `recently-commented-posts --account-id <user_own_fbid> --limit 10` |
| Salvos e coleções | `saved-collections --account-id <user_own_fbid>` / `saved-posts --account-id <user_own_fbid> --limit 50` |

> Linhas de `posts`/`feed`/`post` trazem **curtidas e comentários apenas**.
> Não trazem Views, salvamentos nem compartilhamentos por post. Para
> Views e métricas detalhadas dos PRÓPRIOS posts, use os insights abaixo.
>
> Algumas linhas trazem `video_url` (MP4 com vídeo + áudio): sempre
> nos posts do próprio Reel, e às vezes em Reels de terceiros que
> aparecem na lista de `posts` da própria conta. `posts --username`
> e `post --url` de terceiros **não** devolvem `video_url`. A URL é
> assinada e expira — baixe o vídeo logo após obtê-la. Ver
> `transcript-intelligence` (Modo C) para transcrever esse vídeo
> localmente com Whisper (modelo small, único modelo usado).
>
> **Baixar Reels com yt-dlp:** em muitos Reels públicos há faixa de
> áudio separada. Liste com `~/workspace/bin/yt-dlp -F <url do reel>`
> e baixe com `-f "bv+ba/best" --merge-output-format mp4` — o yt-dlp
> junta vídeo e áudio com o FFmpeg. Confirme o áudio com `ffprobe`
> antes de transcrever. Alguns Reels listam só vídeo (sem faixa de
> áudio) — nesses casos, use o `video_url` ou peça o arquivo.

### Comentários e curtidas de um post

```sh
/opt/hatch/bin/instagram-cli fetch-post-comments --account-id <user_own_fbid> --post-ids <media_id>,<media_id> --limit 50
/opt/hatch/bin/instagram-cli fetch-post-likers --account-id <user_own_fbid> --post-ids <media_id>
```

Use sempre `--post-ids` (plural), mesmo para um só post. Cada post
pagina separadamente: para continuar, passe só aquele `media_id` com
o `end_cursor` dele em `--after`.

### Stories e entendimento de mídia

```sh
/opt/hatch/bin/instagram-cli own-stories --account-id <user_own_fbid>
/opt/hatch/bin/instagram-cli stories-tray --account-id <user_own_fbid> --count 25
/opt/hatch/bin/instagram-cli story-media --account-id <user_own_fbid> --ids <story_id>,<story_id>
/opt/hatch/bin/instagram-cli media-understanding --account-id <user_own_fbid> --media-ids <media_id>
```

`media-understanding` devolve descrições **já armazenadas** — não
analisa a mídia de novo e não é transcrição. Campo vazio = nada
armazenado, não "não há nada na mídia".

### Insights e comparação (conta profissional / própria)

```sh
/opt/hatch/bin/instagram-cli analytics-account-insights --account-id <user_own_fbid> --time-range last-28d --include-time-series --include-top-content
/opt/hatch/bin/instagram-cli insights-account --account-id <user_own_fbid> --time-range last_30_days
/opt/hatch/bin/instagram-cli individual-post-insights --account-id <user_own_fbid> --post <media_id>
/opt/hatch/bin/instagram-cli insights-media-list --account-id <user_own_fbid> --time-range last_30_days --content-type reels
/opt/hatch/bin/instagram-cli analytics-top-post --account-id <user_own_fbid> --username <a>,<b> --days 30 --include-text
/opt/hatch/bin/instagram-cli analytics-follower-count-delta --account-id <user_own_fbid> --username <a>,<b> --days 28
/opt/hatch/bin/instagram-cli analytics-metric-cards --account-id <user_own_fbid> --username <a>,<b> --days 28
/opt/hatch/bin/instagram-cli analytics-competitors --account-id <user_own_fbid> --limit 5
/opt/hatch/bin/instagram-cli analytics-metric-metadata --account-id <user_own_fbid> --metric-name <metrica>
```

`individual-post-insights` e `insights-media` só funcionam para mídia
da própria conta. Para outras contas, os comandos `analytics-*`
devolvem apenas métricas públicas. Antes de nomear uma métrica no
relatório, resolva o nome de exibição com
`analytics-metric-metadata` e use o nome devolvido exatamente.

### Descoberta e orientação de criador

```sh
/opt/hatch/bin/instagram-cli creator-marketplace-discover --account-id <user_own_fbid> --query "<nicho>" --country BR --min-followers 1000 --max-followers 50000 --limit 10
/opt/hatch/bin/instagram-cli creator-best-practices --account-id <user_own_fbid>
/opt/hatch/bin/instagram-cli post-coach --account-id <user_own_fbid>
```

O Marketplace só devolve candidatos quando a conta é elegível; se
vier `eligible: false`, reporte o motivo devolvido, não invente lista.

### Escrita (só com pedido explícito e aprovação)

`comment-reply`, `hide-comment`, `edit-post`, `post-feed`,
`post-story`, `update-bio`, `save-post`, `follow-user`. Toda escrita
pede aprovação, não se repete em caso de erro incerto e nunca usa
`--retries` diferente de 0 nesses comandos.

## Paginação e limites — regras para todas as skills

- `posts`: no máximo 50 por autor por chamada, no máximo 10 autores
  por chamada. Para mais, pagine com `--after <next_cursor>` e nunca
  reutilize um cursor já usado na mesma lista; se uma página não
  trouxer itens novos, pare e diga o que ficou de fora.
- Leituras que precisam de um `profile`/`post` separado por item:
  no máximo 50 contas ou posts por tarefa. Faça os 50 mais recentes
  e diga quantos ficaram.
- Em `429 Too Many Requests`: pare TODAS as chamadas do `instagram-cli`
  na tarefa e reporte o que já foi feito e o que falta. Não tente
  outro endpoint, outra ferramenta ou outro ritmo para contornar.
- Erro 500 repetido numa leitura em massa: pare a leitura e diga até
  onde chegou. Um 500 sozinho não prova post privado ou apagado.
- Nunca mostre FBIDs, cursores, timestamps Unix ou termos internos
  para o usuário. Mostre usuário, nome, texto, link e data legível.

## Armadilhas confirmadas em testes (2026-12-09)

Todas testadas com @evolving.ai, @uncover.ai, @openai e a conta
própria. Cheque estes pontos antes de concluir qualquer análise:

- **`posts --limit` não é respeitado.** `--limit 50` devolveu 101
  posts de @evolving.ai; `--limit 15` devolveu 30–45 por conta;
  `--limit 5` devolveu de 10 a 69. Confira o campo `count` da
  resposta e use-o como tamanho real da amostra; filtre por
  `created_at` quando a janela importa.
- **Chamada multi-autor de `posts` mistura autores não pedidos.**
  `uncover.ai,openai` devolveu 279 posts de 37 autores. **Filtre
  as linhas por `username` antes de qualquer cálculo.**
- **`likes` ausente é dado faltante, não zero.** Linhas de `posts`
  vêm sem o campo `likes` (like count oculto) e `avg_likes` de
  `metric-cards` também zera em contas com likes visíveis.
  Prefira comentários e medianas; nunca some likes ausentes como 0.
- **`analytics-metric-cards`: confira `window.complete` e
  `covered_days` antes de comparar.** Contas de alto volume podem
  não cobrir a janela pedida (@evolving.ai: 19,1 de 28 dias).
  `posts_per_week` é inflado quando `posts_in_covered_days` bate o
  teto de 100 — desconfie de valores acima de ~35.
- **`analytics-competitors` devolve "similar accounts" do grafo da
  própria conta, não concorrentes do nicho.** Nunca use como lista
  final de concorrentes.
- **`analytics-metric-metadata` exige `--metric-name`.** Sem o
  parâmetro, dá erro 400.
- **`fetch-post-comments` traz no máximo 50 comentários por
  chamada**, e os comentários vivem em `post_groups[].comments`,
  não num campo `comments` de topo. Use o `post_id` numérico real
  do JSON de `posts` — um id inventado devolve `Could not load
  Instagram media entity`.
- **Esquemas diferentes por comando:** `posts`/`feed` usam
  `post_caption` + `url`; `saved-posts`/`recently-liked`/
  `recently-commented` usam `post_caption_text` +
  `media_permalink` + `author_info.name`.
- **`individual-post-insights` só funciona para mídia da própria
  conta** — em mídia de terceiro devolve `media_not_found`.
- **`media-understanding` funciona em mídia de terceiros** (resumo
  semântico, sem métricas) — é o melhor enriquecimento disponível
  para concorrentes.
- **Campos de insights podem vir `null` mesmo na própria conta:**
  `top_content_by_views` veio `null` em last-28d e last-7d;
  `engagement_rate` e `popular_topics_with_followers` vieram
  vazios/indisponíveis. Não prometa esses campos.
- **Seguidores de terceiros não são legíveis:** `followers
  --user-id <terceiro>` dá HTTP 403 ("reads only the linked
  account's followers").

## O que NÃO existe aqui (não prometa)

- Busca por hashtag, por palavra-chave em posts ou feed de tendências.
- Transcrição nativa de vídeo/áudio no conector — a transcrição é
  feita localmente com Whisper (modelo small, único modelo usado)
  a partir do vídeo baixado; ver
  `transcript-intelligence` (Modo C).
- Biblioteca de Anúncios no conector (não há comando). A Biblioteca
  de Anúncios da Meta é pública na web e pode ser lida pelo
  navegador — ver `ad-library-teardown`. Google/LinkedIn só com
  material fornecido.
- Timeline ranqueada da home (só `feed --variant following|favorites`).
- Lista de quem outra pessoa segue; seguidores/curtidas de terceiros
  além do que os comandos acima devolvem.
- Curtir, comentar como comentário novo (top-level), bloquear,
  apagar ou fixar post.
- TikTok, YouTube, X, Reddit, LinkedIn, Facebook, Threads, Pinterest
  ou qualquer outra plataforma — só Instagram, só a conta conectada.

## Fallback explícito (só quando o `instagram-cli` não cobre)

Para pergunta sobre perfil/post **público** sem precisar da conta
conectada, use `browser.search` / `social.search` com a URL exata e
diga que foi busca pública na web, não dado do Instagram conectado.
Nunca apresente esse fallback como API paga, nem como dado completo
de monitoramento.
