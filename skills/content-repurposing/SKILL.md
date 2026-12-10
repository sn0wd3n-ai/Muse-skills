---
name: content-repurposing
description: Use quando quiser transformar posts, legendas, comentários e pesquisas do Instagram em conteúdos reutilizáveis — posts, threads, roteiros, newsletter, carrossel ou calendário — adaptados à voz de quem está usando. Só Instagram, pela conta conectada.
version: 2.0.0-muse
author: Muse
license: MIT
---

# Reaproveitamento de Conteúdo (Instagram)

**Status: VIÁVEL (adaptado).** Funciona melhor depois de
`outlier-post-finder`, `comment-mining` ou
`creator-profile-teardown`. A fonte aqui é texto do Instagram
(legenda, comentários, descrições armazenadas) — não transcrição
de vídeo.

> **Conta:** use sempre a conta de Instagram conectada de quem está
> usando. Primeiro passo: `/opt/hatch/bin/instagram-cli accounts` e
> usar o `user_fbid` retornado como `--account-id <user_own_fbid>`.

## Quando usar

- transformar um post/Reel em outros formatos
- criar posts, threads, roteiros, newsletter ou carrossel a partir
  de ideias que já funcionaram
- montar um calendário a partir de padrões vencedores
- adaptar um padrão de outro criador sem plagiar

## Fluxo

### 1. Reunir o material de origem

Busque a origem no Instagram conectado — nunca invente o conteúdo
do vídeo:

```sh
/opt/hatch/bin/instagram-cli post --account-id <user_own_fbid> --url '<link do post>'
/opt/hatch/bin/instagram-cli media-understanding --account-id <user_own_fbid> --media-ids <media_id>
/opt/hatch/bin/instagram-cli fetch-post-comments --account-id <user_own_fbid> --post-ids <media_id> --limit 50
```

- Legenda: vem de `post` / `posts`.
- Descrição da mídia: `media-understanding` (só o que já está
  armazenado; não é transcrição nem análise nova).
- Reação da audiência: comentários (veja `comment-mining`).
- Se a pessoa colar a transcrição ou o roteiro, use o texto dela
  como fonte — e cite que a fonte foi fornecida por ela.

### 2. Extrair átomos de conteúdo

- ganchos, histórias, afirmações, frameworks, exemplos, dados, CTAs
- guarde a fonte (link do post) de cada átomo

### 3. Escolher formatos e reescrever

- Respeite o limite e o tom de cada formato (um roteiro curto não é
  um post longo).
- Reescreva para a voz e a audiência de quem está usando.
- Não perca o gancho original se ele for a parte mais forte.

### 4. Entregar rascunhos prontos + variantes

## Formato de saída

```markdown
# Pacote de Conteúdo Reaproveitado

## Material de origem
- [origem](url)

## Átomos de conteúdo
| Átomo | Origem | Melhor formato |
|---|---|---|

## Posts
1. ...

## Threads
1. ...

## Roteiros curtos
### Roteiro 1
- Gancho:
- Corpo:
- CTA:

## Ideias de newsletter / blog
- ...
```

## O que NÃO prometer

- Não plagie. Adapte estrutura e ideia, não a redação única de
  outra pessoa — salvo citação com atribuição.
- Não afirme que o vídeo "disse X" sem transcrição ou texto
  fornecido. Trabalhe com legenda, descrição e comentários.
- Não achate todos os formatos no mesmo texto.
- Não prometa reaproveitar vídeos do TikTok/YouTube — só material
  do Instagram conectado ou texto fornecido pela pessoa.
