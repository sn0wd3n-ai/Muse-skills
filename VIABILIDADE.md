# Inventário de viabilidade — adaptação para o Muse (100% sem API externa)

Fonte de dados única: conector Instagram do Muse via
`/opt/hatch/bin/instagram-cli`, com a conta conectada de quem estiver
usando (primeiro passo de toda skill: `instagram-cli accounts`).

Verificado contra `instagram-cli help` e a documentação do conector:
58 comandos, incluindo `profile`, `posts` (máx. 50/autor, 10 autores),
`fetch-post-comments`, `fetch-post-likers`, `analytics-*`,
`insights-*`, `analytics-competitors`, `creator-marketplace-discover`,
`account-search` (máx. 20/página), `feed --variant following|favorites`,
`saved-posts`, `stories-tray`, `media-understanding`.

## Tabela

| # | Skill original | Status | Motivo |
|---|---|---|---|
| 1 | ad-library-teardown | **PARCIAL** | Sem Ad Library no conector. A Biblioteca de Anúncios da Meta é pública na web (facebook.com/ads/library, sem login) e pode ser lida pelo navegador — fluxo documentado na skill; teste end-to-end no navegador ainda pendente. Google/LinkedIn: só teardown manual com material fornecido. Sem gasto, segmentação ou performance (não são públicos). |
| 2 | audience-research | **PARCIAL** | Demografia e horários ativos só da própria conta (`analytics-account-insights` / `insights-account`) — testado 2026-12-09: idade, gênero, país, cidade, idioma e pico 18–21h. Terceiros: só sinais públicos (bio, conteúdo, comentários, série diária de seguidores); idioma de quem engaja via comentários (ex.: @evolving.ai 37/50 inglês, 0 português). `top_content_by_views`, `engagement_rate` e `popular_topics_with_followers` vieram vazios na própria conta. Sem demografia do TikTok. |
| 3 | comment-mining | **VIÁVEL** | `fetch-post-comments` + `fetch-post-likers` cobrem o essencial no Instagram. Cai TikTok/YouTube/Reddit/Facebook. |
| 4 | competitor-social-research | **PARCIAL** | Comparação funciona no Instagram (`profile`, `posts`, `analytics-metric-cards`, `analytics-top-post`, `analytics-follower-count-delta`). Testado 2026-12-09 com @evolving.ai, @uncover.ai, @openai: `analytics-competitors` devolve "similar accounts" irrelevantes para o nicho; `posts` multi-autor mistura autores não pedidos (filtrar por `username`); `metric-cards` pode não cobrir a janela (`window.complete`/`covered_days` — @evolving.ai cobriu 19,1/28 dias). Cai o multi-plataforma; sem lista de quem o concorrente segue (403); métricas privadas de terceiros não existem. |
| 5 | content-repurposing | **VIÁVEL** | Reescrita a partir de legenda, descrição armazenada e comentários. Cai a transcrição como fonte — nunca afirmar o que o vídeo disse sem texto fornecido. |
| 6 | creator-profile-teardown | **VIÁVEL** | `profile` + `posts` + `analytics-top-post`/`metric-cards` + comentários cobrem o fluxo no Instagram. |
| 7 | influencer-prospecting | **PARCIAL** | Descoberta via `account-search` (por nome, ruidosa — prefira o termo em inglês do nicho), `analytics-competitors` (só micro-BR, não o nicho) e `creator-marketplace-discover` (só se a conta for elegível — em 2026-12-09 veio `eligible: false`). Lista real de 10 prospects de IA montada e validada em 2026-12-09. Likes não são confiáveis (zeram/nulificam) — validar por comentários, crescimento e cadência. Sem busca por hashtag/nicho em posts, sem TikTok/YouTube, sem contato privado — só bio pública. |
| 8 | outlier-post-finder | **PARCIAL** | Viável por completo na própria conta (Views via `insights-media-list` / `individual-post-insights`). Para terceiros, só curtidas/comentários como base via conector — `posts` não devolve Views, salvamentos nem compartilhamentos. **Views de terceiros vêm pela grade de Reels no navegador** (testado 2026-12-09: os 10 primeiros Reels de @evolving.ai exibiam Views, de 342 mil a 1,9 mi, com ícone de olho; a página individual do Reel mostra só curtidas/comentários). |
| 9 | product-demand-research | **PARCIAL** | Demanda medida nos comentários de posts relevantes do Instagram. Testado 2026-12-09 (ideia "curso de IA para iniciantes"): 151 comentários lidos em 4 posts, sinal MÉDIO, confiança média, zero evidência de disposição para pagar. Sem Reddit/TikTok/YouTube e sem busca por palavra-chave — chegar aos posts pelas contas do nicho e filtrar legendas manualmente. `fetch-post-comments` traz no máximo 50/chamada; volume de comentários não é demanda (CTA-spam é 100% ruído); nem todo post tem comentários legíveis (erro "Could not load Instagram media entity"). |
| 10 | scrapecreators-api | **INVIÁVEL / SUBSTITUÍDA** | API externa removida. Substituída por `muse-instagram-api`, a camada de dados do Muse. |
| 11 | social-listening-brief | **PARCIAL** | Foto única a partir de comentários, feed de quem a pessoa segue, salvos e curtidos. Testado 2026-12-09 (Jensen Huang / NVIDIA): 200 comentários lidos em 4 posts; para tema de notícia, feed/salvos/curtidos renderam zero — 100% do sinal veio de contas de nicho + comentários. Esquemas JSON diferentes por comando (`post_caption` vs `post_caption_text`); comentários em `post_groups[].comments`; sentimento não é agregável numa média. Sem busca por palavra-chave/hashtag, sem monitoramento contínuo, sem outras plataformas. Fallback explícito: busca pública na web, marcada como tal — e a divergência IG × imprensa é o achado principal. |
| 12 | transcript-intelligence | **PARCIAL** | Sem transcrição nativa no conector, mas com caminho local testado: Whisper (faster-whisper, modelo small, único modelo usado) transcreve o áudio do vídeo baixado, 100% local, sem API externa. yt-dlp baixa muitos Reels públicos com áudio (faixa de áudio separada, `-f "bv+ba/best"` com merge via FFmpeg); alguns Reels listam só vídeo — aí a rota é o `video_url` do `instagram-cli` (sempre no Reel próprio; em terceiros, só quando aparece na lista de `posts` da própria conta) ou o arquivo enviado. Reteste em 2026-12-09: mesma entrada → transcrição idêntica (`diff` vazio), 39,3 s. Dois quirks novos: o yt-dlp enumera posts vizinhos (ignore os erros de imagem) e áudio presente pode ser silêncio (−91 dB = Reel sem fala, transcrição vazia é comportamento correto — confira com `ffmpeg volumedetect`). Modos A (transcrição fornecida) e B (legenda + descrição + comentários) mantidos. |
| 13 | trend-discovery | **PARCIAL** | Sem feed de tendências, hashtag ou sons populares. Tendências inferidas de posts de contas do nicho (fonte principal, lista manual), feed, stories, salvos e comentários — só vale o que se repete em mais de uma fonte. Testado 2026-12-09 (5 contas de IA, 186 posts): 7 tendências confirmadas em 3–5 contas. `posts --limit` não é respeitado (filtrar por `created_at`); feed/stories/salvos fracos para este usuário; `analytics-competitors` não serve para descobrir o nicho. |

**Resumo: 3 viáveis · 9 parciais · 1 inviável** (a 10ª conta como
inviável/substituída — `scrapecreators-api`, API externa removida).
A `ad-library-teardown` subiu de inviável para parcial: a Biblioteca
de Anúncios da Meta é pública na web e pode ser lida pelo navegador
(fluxo documentado na skill; teste end-to-end no navegador ainda
pendente). A `transcript-intelligence` subiu de inviável para parcial
com o Modo C (Whisper local, modelo small, testado em 2026-12-09 em
Reels reais: @fonteoeste_, 60,3 s, e @evolving.ai, 79,6 s, ambos via
yt-dlp com áudio).

Em 2026-12-09 as 8 parciais foram testadas uma por uma, com
@evolving.ai e com a conta própria para comparação: nenhuma virou
inviável, nenhuma virou viável plena — todas entregam resultado real
com workaround documentado. Evidências em
`~/workspace/whisper-test/partial-tests/` (um `RESUMO.md` por skill).
O maior achado do teste: Views de terceiros não vêm por nenhuma rota
de CLI, mas vêm pela grade de Reels no navegador — rota incorporada à
`outlier-post-finder` (passo 3B). Em 2026-12-09, os workarounds
testados foram incorporados como fluxo principal de cada skill
parcial (e à `muse-instagram-api`, como seção de armadilhas) —
ver o histórico de commits do repo.

## Limites globais que afetam todas as skills

- Só Instagram; nenhuma outra plataforma.
- Sem transcrição nativa, Ad Library, busca por hashtag/palavra-chave, feed
  de tendências ou timeline ranqueada da home.
- Transcrição só via Whisper local (Modo C, modelo small, único
  modelo usado): precisa do vídeo com áudio. `video_url` nem sempre
  vem para Reels de terceiros; o yt-dlp baixa muitos Reels com
  áudio (faixa separada, `bv+ba`), mas alguns listam só vídeo.
  O modelo small é bem mais preciso que o tiny em nomes próprios e
  números — mesmo assim, confira antes de citar.
- Instalações locais (yt-dlp, faster-whisper, modelos) vivem em
  `~/workspace/` — nunca em `/tmp` (512 MB, some no reinício).
- `posts`: 50 por autor, 10 autores por chamada; leituras individuais
  de perfil/post: 50 por tarefa. **Na prática, `--limit` não é
  respeitado** (pode devolver bem mais que o pedido) e chamada
  multi-autor pode trazer autores não pedidos — confira `count` e
  filtre por `username`. Likes ausentes são dado faltante, não zero.
- `account-search`: 20 por página; `analytics-competitors`: 25 no máximo.
  `analytics-competitors` devolve contas parecidas com a própria
  conta, não do nicho. `analytics-metric-cards`: confira
  `window.complete`/`covered_days` antes de comparar; `posts_per_week`
  infla quando `posts_in_covered_days` bate o teto de 100.
- `fetch-post-comments`: no máximo 50 comentários por chamada;
  comentários vivem em `post_groups[].comments`. Esquemas JSON
  variam por comando (`post_caption` vs `post_caption_text`).
- Em `429`, parar todas as chamadas e reportar o que falta.
- Escrita no Instagram (`comment-reply`, `post-feed`, `edit-post` etc.)
  só com pedido explícito e aprovação — nenhuma skill de pesquisa
  publica nada sozinha.
