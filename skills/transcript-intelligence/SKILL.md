---
name: transcript-intelligence
description: "Analisa transcrições de Reels no Instagram: transcreve o áudio localmente com Whisper (faster-whisper, modelo small, único modelo usado) a partir do vídeo baixado, ou analisa transcrição fornecida, legenda e comentários quando não há áudio disponível."
version: 3.1.0-muse
author: Muse
license: MIT
---

# Inteligência de Transcrição (Instagram) — com Whisper local

**Status: PARCIAL — transcrição local funciona, com ressalvas.**

Não existe transcrição no `instagram-cli`. Esta skill usa
**Whisper local (faster-whisper, modelo small — o ÚNICO modelo
usado)** para transcrever o áudio do vídeo, **100% no computador
do Muse, sem API externa, sem chave de API e sem enviar áudio para
nenhum serviço**. O download do modelo é feito uma única vez (pesos
públicos do modelo, ~466 MB); depois disso, a transcrição é local.

> **Conta:** use sempre a conta de Instagram conectada de quem está
> usando. Primeiro passo: `/opt/hatch/bin/instagram-cli accounts` e
> usar o `user_fbid` retornado como `--account-id <user_own_fbid>`.

> **Modelo small, apenas.** Não use o modelo tiny como padrão nem
> como opção recomendada. O tiny foi testado antes e era bem menos
> preciso em nomes próprios e números (ex.: "Character.ai" virou
> "carácter.au", "100,15 mil famírias" em vez de "115 mil
> famílias"). O small corrige a maioria desses erros. Não instale
> nem recomende o tiny em novos usos.

## Como conseguir o vídeo COM áudio (tente nesta ordem)

| Rota | Funciona? | Detalhe |
|---|---|---|
| 1. yt-dlp no link do Reel | Sim, em muitos Reels — **com áudio** | Liste os formatos com `yt-dlp -F <url>`. Em muitos Reels há uma faixa de áudio separada (m4a DASH) e faixas de vídeo separadas (vp9 DASH). Baixe com `-f "bv+ba/best" --merge-output-format mp4` — o yt-dlp baixa as duas faixas e junta com o FFmpeg. Confirme o áudio com `ffprobe`. Testado em 2026-12-09 em Reels do @fonteoeste_ e do @evolving.ai. |
| 2. `video_url` do `instagram-cli` — Reel próprio | Sim, testado | `posts` e `post --url` do próprio Reel devolvem `video_url` (MP4 com vídeo + áudio). Baixe com `curl` logo em seguida — a URL é assinada e expira. |
| 3. `video_url` — Reel de terceiros | Às vezes | Só aparece quando o Reel surge na lista de `posts` da própria conta (contexto do feed). `posts --username <outro>` e `post --url` de terceiros **não** devolvem `video_url` (testado). Se não vier, vá para a rota 1 ou 4. |
| 4. A pessoa envia o arquivo | Sempre | MP4/MOV/MP3 enviado pela pessoa funciona direto no Modo C. |

**Atenção — nem todo Reel lista áudio no yt-dlp.** Em alguns
Reels (testado num Reel próprio, shortcode `DgdhUrFR_WD`, com o
aviso "Instagram API is not granting access"), o `yt-dlp -F` lista
só formatos só-vídeo e o arquivo baixado fica sem stream de áudio.
Nesse caso, não insista: use a rota 2 (`video_url`, que nesse Reel
tinha áudio) ou a rota 4.

Antes de transcrever, confirme que o arquivo tem áudio:

```sh
ffprobe -v error -show_entries stream=codec_type,codec_name -of default=noprint_wrappers=1 ~/workspace/<arquivo>.mp4
```

Se só houver stream de vídeo, não adianta transcrever: volte às
rotas acima e consiga um arquivo com áudio.

### Baixar com yt-dlp (rota 1 — vídeo + áudio, quando disponível)

```sh
# 1. Liste os formatos e confira se há uma faixa "audio only"
~/workspace/bin/yt-dlp -F "https://www.instagram.com/reel/<shortcode>/"

# 2. Baixe melhor vídeo + melhor áudio e junte com FFmpeg (o yt-dlp faz o merge)
~/workspace/bin/yt-dlp -f "bv+ba/best" --merge-output-format mp4 \
  -o "~/workspace/<nome-do-reel>.mp4" "https://www.instagram.com/reel/<shortcode>/"

# 3. Confirme o áudio
ffprobe -hide_banner ~/workspace/<nome-do-reel>.mp4
# precisa mostrar um stream de áudio (ex.: Audio: aac, 44100 Hz)
```

- **O yt-dlp pode enumerar posts vizinhos.** Testado em
  2026-12-09: mesmo com `--no-playlist`, o extrator do Instagram
  trata a página do Reel como uma playlist dos posts da conta e
  tenta baixar os vizinhos; posts de imagem falham com `No video
  formats found!`. **Ignore esses erros** — o Reel alvo baixa
  normalmente com vídeo + áudio. Confirme pelo `ffprobe` do
  arquivo com o nome que você passou em `-o`.
- **Áudio presente no `ffprobe` pode ser silêncio.** Um Reel sem
  fala (só música/imagem, ou faixa de áudio muda) gera um
  `transcript.txt` vazio (0 bytes) — isso é comportamento correto,
  não falha do Whisper. Se a transcrição sair vazia, confira a
  loudness antes de investigar o modelo:

```sh
ffmpeg -i ~/workspace/<arquivo>.mp4 -af volumedetect -vn -sn -dn -f null /dev/null 2>&1 | grep -E "mean_volume|max_volume"
# mean_volume perto de -91 dB = silêncio: o Reel não tem fala
```

### Baixar pelo `video_url` (rotas 2 e 3)

```sh
/opt/hatch/bin/instagram-cli posts --account-id <user_own_fbid> --limit 10 > /tmp/posts.json
# pegue o video_url do post desejado e baixe imediatamente:
curl -sL --max-time 300 -o ~/workspace/<nome-do-reel>.mp4 "<video_url>"
```

## Instalação (uma única vez por máquina)

Pré-requisito: FFmpeg já existe (`/usr/bin/ffmpeg`). Instale tudo
em `~/workspace/` — é persistente e sobrevive a reinício da VM.
**Não instale em `/tmp`**: `/tmp` tem só 512 MB e o conteúdo some
no reinício (foi assim que a primeira instalação do faster-whisper
falhou, por falta de espaço).

```sh
# yt-dlp (binário oficial, ~3 MB)
mkdir -p ~/workspace/bin
curl -sL -o ~/workspace/bin/yt-dlp https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp
chmod +x ~/workspace/bin/yt-dlp
~/workspace/bin/yt-dlp --version   # testado: 2026.12.06

# faster-whisper num venv dedicado
python3 -m venv ~/workspace/whisper-env
~/workspace/whisper-env/bin/pip install --upgrade pip
~/workspace/whisper-env/bin/pip install faster-whisper   # testado: 1.2.1
~/workspace/whisper-env/bin/python -c "import faster_whisper; print('faster-whisper OK')"

# modelo small (~466 MB, download único, sem conta e sem chave)
~/workspace/whisper-env/bin/hf download Systran/faster-whisper-small \
  --local-dir ~/workspace/models/whisper-small
ls ~/workspace/models/whisper-small/   # precisa ter model.bin, config.json e tokenizer.json
```

## Modo C — transcrever com Whisper local (recomendado)

1. Consiga o vídeo com áudio (rotas acima) e confirme o áudio com
   `ffprobe`.
2. Transcreva com o Python do venv — o `python3` do sistema **não**
   tem faster-whisper. **Use sempre o modelo small:**

```sh
~/workspace/whisper-env/bin/python /opt/muse/assets/audio/transcribe_chunks.py \
  --input ~/workspace/<arquivo>.mp4 \
  --model ~/workspace/models/whisper-small \
  --output-dir ~/workspace/transcripts/<nome-do-reel> \
  --language pt
```

- Omita `--language` para detecção automática; use `pt` para Reels
  em português e `en` para Reels em inglês.
- O helper divide em chunks de 60 s com 2 s de sobreposição, salva
  checkpoints e é retomável: se interromper, rode o mesmo comando de
  novo no mesmo `--output-dir`.
- Só considere pronto quando existirem `complete.json` e
  `transcript.txt`. Se o status for `needs_review`, revise os
  trechos marcados antes de citar qualquer frase.
- Transcreva 1 vídeo por vez. O small em CPU levou ~30–36 s para
  Reels de 60–80 s (testado) — meça a memória antes de paralelizar.
3. Analise a transcrição como no Modo A: gancho, contexto,
   afirmação, evidências, payoff, CTA, citações exatas e átomos.
4. Valide o gancho: confira os primeiros segundos da transcrição
   contra a legenda e o `media-understanding`. O small ainda pode
   errar nomes próprios e números — confira antes de citar nomes e
   números críticos. Nunca cite um nome ou número só com base na
   transcrição automática sem checar.

### Testado em 2026-12-09 (Reels reais, modelo small)

- Reel de terceiros (@fonteoeste_), 60,3 s, via yt-dlp `bv+ba`
  (vídeo + áudio, merge com FFmpeg): transcrito em ~36 s, 2 chunks,
  0 revisões. Gancho: "Mais de 115 mil famílias no Paraná vão
  dormir no escuro hoje. O motivo dessa vez é pior que um apagão
  comum." CTA final: "Como está a situação aí na sua rua hoje?"
  O tiny, no mesmo áudio, tinha errado para "100,15 mil famírias"
  e "pagão" — o small acertou.
- Reel de terceiros (@evolving.ai), 79,6 s, via yt-dlp `bv+ba`
  (vídeo + áudio, merge com FFmpeg): transcrito em ~30 s, 2 chunks,
  0 revisões. Gancho: "This is my first day of work." Payoff:
  "Thank you all for the second chance. I'm going to be a better
  CEO the second time around."
- Reel próprio, 57,6 s: transcrito com o modelo tiny (antes da
  decisão de usar só o small), em ~10 s, 1 chunk, 0 revisões.
  Gancho: "21 milhões de pessoas contaram segredos para uma
  inteligência artificial. Agora, essas conversas vão a leilão."
  Mantido aqui só como registro histórico — novos usos usam o small.
- **Reteste em 2026-12-09 (mesmo Reel @evolving.ai, 79,6 s):**
  transcrição **idêntica** à original (`diff` vazio), em 39,3 s,
  2 chunks, 0 revisões. Gancho confirmado: "This is my first day
  of work." Fluxo reproduzível.
- **Reel novo (@evolving.ai, Nano Banana 3, 26,2 s):** yt-dlp
  `bv+ba` trouxe vídeo + áudio; transcrição em 10,6 s, 1 chunk,
  0 revisões, `transcript.txt` vazio porque o áudio é silêncio
  (−91 dB) — Reel sem fala.

## Modo A — a pessoa fornece a transcrição ou o roteiro

É o modo completo. Se a pessoa colar o texto, enviar o arquivo ou
o link com a transcrição, analise esse texto: gancho/abertura,
contexto, afirmação central, evidências, payoff, CTA, citações
exatas, átomos de conteúdo. Cite a fonte fornecida.

## Modo B — sem transcrição: legenda + descrição + comentários

É o modo parcial, e o relatório deve dizer isso. Use:

```sh
/opt/hatch/bin/instagram-cli post --account-id <user_own_fbid> --url '<link do post>'
/opt/hatch/bin/instagram-cli media-understanding --account-id <user_own_fbid> --media-ids <media_id>
/opt/hatch/bin/instagram-cli fetch-post-comments --account-id <user_own_fbid> --post-ids <media_id> --limit 50
```

- `media-understanding` devolve descrições **já armazenadas** —
  não é transcrição, não analisa a mídia de novo. Campo vazio =
  nada armazenado.
- Extraia da legenda: gancho escrito, afirmação, CTA escrito.
- Extraia dos comentários: o que a audiência entendeu, perguntou
  ou contestou.
- **Nunca escreva "o vídeo diz..." sem fonte.** Se não há texto,
  escreva "não foi possível verificar o conteúdo falado".

## Fluxo (Modos A e C)

1. Obtenha a transcrição (Modo C: transcreva; Modo A: receba) e o
   link do vídeo.
2. Segmente: gancho, contexto, afirmação, evidências, payoff, CTA.
3. Extraia: ganchos exatos, afirmações e takes contrários, histórias,
   frameworks, objeções, linguagem emocional, frases citáveis.
4. Para várias transcrições: agrupe por tema, conte recorrências,
   identifique fórmulas de gancho repetidas.

## Formato de saída

```markdown
# Inteligência de Transcrição

## Fonte e cobertura
- Modo: C (Whisper local, modelo small) / A (transcrição fornecida) / B (legenda + descrição + comentários)
- Fonte(s): {links}
- Modelo: small — transcrição automática; nomes e números conferidos: sim/não
- Aviso: sem transcrição oficial; no Modo B, o conteúdo falado NÃO foi verificado.

## TL;DR
- Principais temas:
- Ganchos mais fortes:
- Melhores ideias reutilizáveis:

## Notas por vídeo
### [Título ou URL](url)
- Gancho: "..."
- Ideia central: ...
- Melhor citação: "..." (só se houver fonte textual)
- CTA: ...
- Átomos de conteúdo:
  1. ...

## Padrões no conjunto
| Padrão | Evidência | Exemplos |
|---|---|---|

## Arquivo de ganchos
- "..."

## Ideias de reaproveitamento
- ...
```

## O que NÃO prometer

- Não prometa transcrição de Reel de terceiros sem antes confirmar
  que há arquivo com áudio: tente yt-dlp `bv+ba` (muitos Reels têm
  faixa de áudio separada), depois `video_url` com áudio ou arquivo
  enviado. `posts --username` / `post --url` de terceiros não
  devolvem `video_url`.
- Não cite nomes próprios e números da transcrição automática como
  exatos sem checagem — o small é mais preciso que o tiny, mas
  ainda pode errar.
- Não trate transcrição vazia como falha do Whisper sem antes
  checar a loudness: áudio silencioso (−91 dB) significa Reel sem
  fala.
- Não use o modelo tiny: ele não é mais o padrão nem uma opção
  recomendada.
- Não resuma "a partir do título" quando pediram análise de
  transcrição. Busque o texto primeiro — ou transcreva, ou peça
  para a pessoa enviar.
- Não invente citações nem transcreva de ouvido. Sem fonte textual,
  não há citação.
- Não misture atribuição: cada citação volta para a sua URL/fonte.
- Não instale nada em `/tmp` (espaço pequeno, some no reinício) e
  não guarde `video_url` para depois — a URL assinada expira; baixe
  o vídeo logo após obtê-la.
- Não prometa transcrição de nenhuma outra plataforma nesta versão.
