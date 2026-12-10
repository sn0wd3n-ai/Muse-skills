---
name: creator-profile-teardown
description: Use quando quiser analisar um perfil de criador, influenciador, fundador ou marca no Instagram e entender posicionamento, pilares de conteúdo, posts que se destacaram, ganchos, formatos e o que copiar ou testar. Só Instagram, pela conta conectada de quem está usando.
version: 2.0.0-muse
author: Muse
license: MIT
---

# Teardown de Perfil de Criador (Instagram)

**Status: VIÁVEL (só Instagram).**

> **Conta:** use sempre a conta de Instagram conectada de quem está
> usando. Primeiro passo: `/opt/hatch/bin/instagram-cli accounts` e
> usar o `user_fbid` retornado como `--account-id <user_own_fbid>`.

## Quando usar

- analisar um perfil de criador ou marca
- explicar por que uma conta parece estar crescendo ou performando
- criar um arquivo de referências (swipe file) de um criador
- identificar pilares, ganchos, CTAs e formatos
- aprender o que copiar de um concorrente ou criador

## Fluxo

### 1. Perfil

```sh
/opt/hatch/bin/instagram-cli profile --account-id <user_own_fbid> --username <username>
```

Leia bio, links, seguidores, seguindo, verificação e categoria.
Se já tiver o ID da conta, prefira:

```sh
/opt/hatch/bin/instagram-cli user-profile --account-id <user_own_fbid> --user-id <user_fbid>
```

### 2. Posts recentes e destaques

```sh
/opt/hatch/bin/instagram-cli posts --account-id <user_own_fbid> --username <username> --limit 50
/opt/hatch/bin/instagram-cli analytics-top-post --account-id <user_own_fbid> --username <username> --days 30 --include-text
/opt/hatch/bin/instagram-cli analytics-metric-cards --account-id <user_own_fbid> --username <username> --days 28
```

- Linhas de `posts` trazem curtidas e comentários apenas — sem Views,
  salvamentos ou compartilhamentos. Para a PRÓPRIA conta, complemente
  com `insights-media-list` / `individual-post-insights` (veja
  `outlier-post-finder` e `muse-instagram-api`).
- No máximo 50 posts por autor por chamada; no máximo 10 autores por
  chamada. Para análise de um perfil só, 50 posts recentes bastam.

### 3. O que o público diz dos melhores posts

Pegue os `media_id` dos posts de destaque e rode:

```sh
/opt/hatch/bin/instagram-cli fetch-post-comments --account-id <user_own_fbid> --post-ids <media_id> --limit 50
```

Siga `comment-mining` para classificar perguntas e objeções.

### 4. Descrever a mídia (sem inventar)

```sh
/opt/hatch/bin/instagram-cli media-understanding --account-id <user_own_fbid> --media-ids <media_id>
```

Isso devolve descrições já armazenadas, não uma análise nova e não
uma transcrição. Campo vazio = nada armazenado. Nunca descreva o
conteúdo falado do vídeo como se tivesse transcrição.

### 5. Síntese

- Posicionamento: quem serve, promessa, voz/personalidade.
- Pilares de conteúdo com evidência e exemplos.
- Formatos, séries, ganchos e CTAs que se repetem.
- O que NÃO copiar e por quê.
- Testes recomendados para a própria conta, baseados nos padrões.

## Formato de saída

```markdown
# Teardown de Perfil: @{username}

## Posicionamento
- Para quem:
- Promessa:
- Voz/personalidade:

## Pilares de conteúdo
| Pilar | Evidência | Exemplos |
|---|---|---|

## Posts em destaque
| Post | Métrica | Por que importa | Padrão |
|---|---|---:|---|

## Ganchos e formatos para adaptar
- ...

## O que não copiar
- ...

## Testes para nós
1. ...
```

## O que NÃO prometer

- Não reduza o teardown a um resumo de perfil. Busque mecânicas
  repetíveis.
- Não assuma causa a partir de performance. Diga o que a evidência
  sugere ("parece", "sugere").
- Não copie dados pessoais ou privados.
- Não use métricas de Views/salvamentos de terceiros: elas não são
  devolvidas para contas que não são a própria.
- Não prometa TikTok, YouTube ou LinkedIn — só Instagram.
