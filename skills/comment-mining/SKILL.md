---
name: comment-mining
description: Use quando quiser minerar comentários de posts do Instagram para perguntas, objeções, dores, ideias de produto, intenção de compra e linguagem exata da audiência. Só Instagram, só pela conta conectada de quem está usando, via instagram-cli. Sem API externa.
version: 2.0.0-muse
author: Muse
license: MIT
---

# Mineração de Comentários (Instagram)

**Status: VIÁVEL (só Instagram).** A parte do original sobre TikTok,
YouTube, Facebook, Reddit e Rumble não existe nesta versão — não há
como ler comentários dessas plataformas sem API externa.

> **Conta:** use sempre a conta de Instagram conectada de quem está
> usando. Primeiro passo: `/opt/hatch/bin/instagram-cli accounts` e
> usar o `user_fbid` retornado como `--account-id <user_own_fbid>`.

## Quando usar

- analisar comentários de um Reel, post ou carrossel (seu ou de outra
  conta pública)
- achar perguntas, objeções, reclamações e intenção de compra
- extrair linguagem exata da audiência (voz do cliente)
- gerar ideias de conteúdo, FAQ e copy a partir dos comentários

## Fluxo

### 1. Resolver a conta e o post

```sh
/opt/hatch/bin/instagram-cli accounts
/opt/hatch/bin/instagram-cli post --account-id <user_own_fbid> --url '<link do post>'
```

Guarde o `post_id`/`media_id` devolvido. Para escolher quais posts
minerar, liste os posts da conta primeiro:

```sh
/opt/hatch/bin/instagram-cli posts --account-id <user_own_fbid> --username <username> --limit 50
```

### 2. Buscar os comentários

```sh
/opt/hatch/bin/instagram-cli fetch-post-comments --account-id <user_own_fbid> --post-ids <media_id> --limit 50
```

- Use sempre `--post-ids` (plural), mesmo para um só post.
- Para vários posts, passe os IDs separados por vírgula — mas cada
  post pagina separadamente: para continuar um post, passe só aquele
  `media_id` com o `end_cursor` dele em `--after`.
- Filtros úteis: `--since 2026-01-01 --until 2026-02-01`,
  `--sort-order desc`, `--author-ids <user_fbid>` para um autor.
- Para entender quem curtiu (não o que disseram):

```sh
/opt/hatch/bin/instagram-cli fetch-post-likers --account-id <user_own_fbid> --post-ids <media_id>
```

### 3. Limpar levemente

- Remova spam e duplicados óbvios.
- Mantenha gíria, erro de digitação e emoção quando for linguagem
  útil do cliente. Não normalize as citações.

### 4. Classificar cada comentário útil

- perguntas
- objeções
- reclamações / dores
- elogios
- confusão
- pedidos / ideias de recurso
- intenção de compra
- controvérsia / debate
- piadas / memes / sinais de cultura

### 5. Agrupar temas e transformar em ação

- Agrupe comentários parecidos, pontue por frequência e intensidade.
- Um comentário alto não é um padrão: só chame de tema o que se repete.
- Gere: ideias de conteúdo, FAQ, ângulos de copy, ideias de produto,
  respostas para objeções.

## Formato de saída

```markdown
# Mineração de Comentários

## Resumo
- Fonte(s): {links}
- Comentários analisados: {quantidade}
- Confiança: Alta/Média/Baixa

## Principais temas
| Tema | Tipo | Frequência | Intensidade | Citação representativa |
|---|---|---:|---|---|

## Perguntas da audiência
- "..."

## Objeções e preocupações
- **Objeção:** ...
  - Evidência: "..."
  - Ângulo de resposta: ...

## Intenção de compra / sinais de demanda
- "..."

## Linguagem exata para reutilizar
- "..."

## Ideias de conteúdo a partir dos comentários
1. ...
```

## O que NÃO prometer

- Não há leitura de comentários do TikTok, YouTube, Reddit ou
  Facebook nesta versão.
- Não afirme sentimento geral do mercado a partir de um só post.
- Não exponha dados pessoais além do que já é público e necessário.
- Não trate comentário de bot/spam como sinal da audiência.
- Não invente transcrição do vídeo: se precisar do que foi dito no
  vídeo, veja `transcript-intelligence` (limitada) ou peça o texto
  para a pessoa.
