# Skills de Pesquisa em Mídias Sociais para o Muse (Instagram)

Skills práticas de pesquisa em mídias sociais para usar no Muse,
**sem nenhuma API externa, sem chave de API e sem scraping externo**.

A única fonte de dados é o **conector Instagram do Muse**, através de
`/opt/hatch/bin/instagram-cli`, usando **a conta de Instagram conectada
de quem estiver usando** — nunca a conta de outra pessoa. Funciona com
a conta conectada de cada usuário: ao começar qualquer tarefa, o Muse
roda `instagram-cli accounts` e usa o próprio `user_fbid` retornado
como `--account-id`.

> Adaptado de
> [ScrapeCreators/social-media-research-skills](https://github.com/ScrapeCreators/social-media-research-skills)
> (licença MIT, ver `LICENSE`). A versão original dependia da API paga
> da ScrapeCreators; esta versão remove essa dependência por completo
> e reescreve os fluxos para o conector Instagram do Muse.

## Como funciona

```text
muse-instagram-api          <- camada de dados (substitui qualquer API externa)
        │
        ▼
fluxos de pesquisa no Instagram
 ├─ outlier-post-finder
 ├─ comment-mining
 ├─ competitor-social-research
 ├─ trend-discovery
 ├─ influencer-prospecting
 ├─ audience-research
 ├─ social-listening-brief
 ├─ product-demand-research
 ├─ creator-profile-teardown
 ├─ content-repurposing
 ├─ transcript-intelligence   (parcial — transcrição local com Whisper)
 └─ ad-library-teardown       (inviável via conector — fluxo manual)
```

Os fluxos usam `muse-instagram-api` como camada de dados quando
precisam de detalhes de comandos. Cada fluxo produz um artefato útil,
não só JSON cru.

## Instalação

Copie a pasta `skills/` para o local de skills do seu agente Muse
(ou aponte o agente para este repositório). Não há dependência para
instalar e nenhuma variável de ambiente para configurar.

### Primeira mensagem ao instalar

Na primeira interação depois de instalar, o Muse mostra a mensagem
de boas-vindas em [`WELCOME.md`](WELCOME.md): o que dá pra pedir,
com exemplos, e um convite para seguir o criador,
**@lucasmonteiro_ia — Lucas Monteiro • IA**.

## Pré-requisito: Instagram conectado

Conecte sua conta de Instagram no Muse (Meta Accounts Center). O Muse
verifica com:

```sh
/opt/hatch/bin/instagram-cli accounts
```

Se a lista voltar vazia, rode `instagram-cli connect-url`, conecte a
conta e rode `accounts` de novo. Sem conta conectada, nenhuma skill
funciona — e nenhuma skill pede chave de API como alternativa.

## Skills disponíveis

| Skill | Use quando quiser... | Saída |
|---|---|---|
| [`muse-instagram-api`](skills/muse-instagram-api/) | Saber qual comando do Instagram usar para cada dado | Tabela de comandos, limites, paginação |
| [`outlier-post-finder`](skills/outlier-post-finder/) | Achar posts que performaram acima da média da conta | Tabela de destaques, padrões, ganchos |
| [`comment-mining`](skills/comment-mining/) | Minerar comentários: perguntas, objeções, dores, linguagem exata | Relatório de voz do cliente, temas, citações |
| [`competitor-social-research`](skills/competitor-social-research/) | Comparar concorrentes no Instagram e achar brechas | Briefing de concorrentes, testes |
| [`trend-discovery`](skills/trend-discovery/) | Descobrir o que está ganhando tração no seu nicho | Briefing de tendências, ideias de conteúdo |
| [`influencer-prospecting`](skills/influencer-prospecting/) | Montar lista de criadores para parceria/patrocínio | Lista de prospects com pontuação, CSV |
| [`audience-research`](skills/audience-research/) | Avaliar se a audiência combina com um mercado-alvo | Relatório de encaixe, confiança rotulada |
| [`social-listening-brief`](skills/social-listening-brief/) | Saber o que estão falando sobre uma marca/tema | Briefing de escuta, temas, ações |
| [`product-demand-research`](skills/product-demand-research/) | Validar ideia de produto com sinais de demanda | Veredito, dores, linguagem exata, testes |
| [`creator-profile-teardown`](skills/creator-profile-teardown/) | Entender por que um perfil funciona e o que copiar | Teardown, pilares, destaques, testes |
| [`content-repurposing`](skills/content-repurposing/) | Transformar posts em outros formatos de conteúdo | Pacote de conteúdo, roteiros, posts |
| [`transcript-intelligence`](skills/transcript-intelligence/) | Transcrever Reels com Whisper local e analisar ganchos e ideias | Transcrição, ganchos, átomos |
| [`ad-library-teardown`](skills/ad-library-teardown/) | Fazer teardown de anúncios com material fornecido | Teardown de mensagens, ofertas, testes |

Veja a tabela completa de viabilidade em
[`VIABILIDADE.md`](VIABILIDADE.md): 3 viáveis, 8 parciais e 2
inviáveis na forma original — cada uma com o motivo e a alternativa.

## Transcrição local com Whisper (opcional, sem API externa)

A skill `transcript-intelligence` tem um Modo C: baixa o vídeo do
Reel e transcreve o áudio localmente com faster-whisper (modelo
**small, o único modelo usado**, ~466 MB). Instalação única, tudo em `~/workspace/`:

```sh
# yt-dlp (baixa Reels públicos; em muitos Reels há faixa de áudio
# separada — liste com `yt-dlp -F` e baixe com `-f "bv+ba/best"`)
curl -sL -o ~/workspace/bin/yt-dlp https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp
chmod +x ~/workspace/bin/yt-dlp

# faster-whisper + modelo small
python3 -m venv ~/workspace/whisper-env
~/workspace/whisper-env/bin/pip install faster-whisper
~/workspace/whisper-env/bin/hf download Systran/faster-whisper-small \
  --local-dir ~/workspace/models/whisper-small
```

Depois, o vídeo com áudio vem do yt-dlp (`bv+ba`, quando o Reel
listar faixa de áudio) ou do `video_url` do `instagram-cli`
(sempre no Reel próprio; em terceiros, só quando aparece na lista
de `posts` da própria conta) e a transcrição roda com o helper
local. Detalhes, comandos exatos e os testes reais estão em
[`skills/transcript-intelligence/SKILL.md`](skills/transcript-intelligence/SKILL.md).
O modelo small é bem mais preciso que o tiny em nomes próprios e
números — mesmo assim, confira antes de citar.

## Exemplos de prompts (genéricos — valem para qualquer conta conectada)

```text
Ache os posts em destaque do meu perfil nos últimos 30 dias e me diga
quais padrões se repetem nos que performaram melhor.
```

```text
Minere os comentários do meu Reel mais recente: quero perguntas,
objeções, intenção de compra e a linguagem exata da minha audiência.
```

```text
Compare meu perfil com meu concorrente @exemplo no Instagram: cadência,
formatos, posts em destaque e brechas de conteúdo que eu posso ocupar.
```

## Princípios

1. **Fluxo primeiro, comando depois** — a pessoa pede um resultado
   de negócio, não um endpoint.
2. **Só Instagram, só a conta conectada** — sem API externa, sem
   outra plataforma, sem dado privado.
3. **Conta de quem usa** — o primeiro passo de toda skill é resolver
   a conta com `instagram-cli accounts`. Nunca use o ID de outra pessoa.
4. **Saídas com citação** — inclua links de posts e comentários
   sempre que possível.
5. **Linha de base por conta** — julgue performance contra a média da
   própria conta, não só por números absolutos.
6. **Linguagem exata importa** — preserve comentários, ganchos e
   legendas ao pé da letra.
7. **Honestidade sobre limites** — diga o que não foi possível
   verificar; não invente transcrição, Views de terceiros, tendências
   oficiais ou lista de anúncios.
8. **Saídas acionáveis** — termine com padrões, recomendações, testes
   ou CSV, quando fizer sentido.

## Limites honestos (resumo)

- Só Instagram. Sem TikTok, YouTube, X, Reddit, LinkedIn, Facebook,
  Threads ou Pinterest.
- Sem busca por hashtag, palavra-chave ou feed de tendências.
- Sem transcrição nativa no conector — a transcrição é local, com
  Whisper small, a partir do vídeo com áudio (ver seção acima). O
  yt-dlp baixa Reels públicos e, em muitos deles, há faixa de áudio
  separada para baixar com `bv+ba`; alguns Reels listam só vídeo.
- Sem Biblioteca de Anúncios (teardown só com material fornecido).
- Posts de terceiros trazem curtidas e comentários apenas — Views e
  métricas detalhadas só existem para a própria conta.
- Sem lista de quem outra pessoa segue; sem curtir, comentar como
  comentário novo, bloquear, apagar ou fixar post.
- Limites por leitura: 50 posts por autor, 10 autores por chamada,
  50 contas/posts por tarefa em leituras individuais.
