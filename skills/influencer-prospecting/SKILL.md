---
name: influencer-prospecting
description: Use quando quiser montar uma lista de criadores no Instagram para outreach, parceria, patrocínio, UGC ou seeding num nicho, com pontuação de encaixe a partir de dados públicos. Só Instagram, pela conta conectada. Sem busca por hashtag.
version: 2.1.0-muse
author: Muse
license: MIT
---

# Prospecção de Influenciadores (Instagram)

**Status: PARCIAL (testado 2026-12-09, nicho IA).** Dá para montar
lista real de prospects com validação pública, mas com 3 ressalvas:
(1) `creator-marketplace-discover` veio `eligible: false` para
conta profissional ("not supported yet for this account type");
(2) a descoberta é por NOME de conta, não por nicho/hashtag em
posts; (3) likes são pouco confiáveis — valide por comentários,
crescimento e cadência. Sem busca por hashtag, sem contato privado.

> **Conta:** use sempre a conta de Instagram conectada de quem está
> usando. Primeiro passo: `/opt/hatch/bin/instagram-cli accounts` e
> usar o `user_fbid` retornado como `--account-id <user_own_fbid>`.

## Quando usar

- achar influenciadores/criadores num nicho
- montar lista de UGC, afiliados, patrocínio ou seeding
- achar micro-influenciadores com bom engajamento
- identificar criadores que já falam de uma categoria
- exportar prospects como CSV

## Fluxo

### 1. Descobrir candidatos (use 2–3 fontes, não uma só)

```sh
/opt/hatch/bin/instagram-cli account-search --account-id <user_own_fbid> --query "<nicho ou nome>" --count 10
/opt/hatch/bin/instagram-cli analytics-competitors --account-id <user_own_fbid> --limit 10 --country BR
/opt/hatch/bin/instagram-cli creator-marketplace-discover --account-id <user_own_fbid> --query "<nicho>" --country BR --audience-country BR --min-followers 1000 --max-followers 50000 --limit 10
```

- `account-search` busca por NOME/usuário (substring — "AI" traz
  "Aianny" e "Aita"; "IA" traz contas locais sem relação com IA).
  Prefira o termo em inglês do nicho ("artificial intelligence",
  "AI news" trouxeram 7/7 e 8/8 contas de IA em 2026-12-09) e use
  "IA" para achar os BRs. Não devolve seguidores nem bio — cada
  candidato precisa de `profile` depois.
- `analytics-competitors` acha contas parecidas com a PRÓPRIA conta
  (geografia + tamanho parecidos), não contas do nicho: em
  2026-12-09 trouxe 10 contas BR de 634–2.179 seguidores, quase
  todas locais, com só 2 de IA. Use para micro-influenciadores BR,
  não para o nicho global.
- `creator-marketplace-discover` só funciona se a conta for elegível;
  em 2026-12-09 veio `eligible: false` com `reason: "This capability
  is not supported yet for this account type."` Reporte o motivo e
  siga com as outras fontes.
- Sem nomes de partida, comece pelos concorrentes parecidos e pelos
  perfis que a própria conta já segue (`following`).

### 2. Validar cada candidato (máx. 50 por tarefa)

```sh
/opt/hatch/bin/instagram-cli profile --account-id <user_own_fbid> --username <username>
/opt/hatch/bin/instagram-cli posts --account-id <user_own_fbid> --username <username> --limit 50
/opt/hatch/bin/instagram-cli analytics-metric-cards --account-id <user_own_fbid> --username <a>,<b> --days 28
/opt/hatch/bin/instagram-cli analytics-follower-count-delta --account-id <user_own_fbid> --username <username> --days 28
```

- `posts --limit` NÃO é respeitado (em 2026-12-09, `--limit 5`
  retornou de 10 a 69 posts) e a ordem é por `rank`, não por data —
  não trate a amostra como "posts recentes".
- NÃO pontue por likes: em `posts` eles vêm frequentemente `0` ou
  `null`, e `avg_likes` de `metric-cards` também zera em contas com
  likes visíveis (ex.: @artificialintelligence.co, 97 posts em 28d,
  `avg_likes: 0`). Use a MEDIANA de comentários e `avg_comments`
  de `metric-cards`, mais o crescimento de `follower-count-delta`.
- Desconfie de `posts_per_week > ~35`: ele é inflado quando
  `posts_in_covered_days` bate o teto de 100.
- `metric-cards` todo `null` + `posts_per_week: 0` = conta sem posts
  nos últimos 28 dias: descarte ou sinalize como inativa.
- `business_info` veio `null` e nenhuma bio trouxe e-mail público
  nas 13 contas testadas — contato é só o link da bio.

No máximo 10 handles por chamada de `posts`/`analytics-*`. Para
mais de 50 candidatos, fique com os 50 mais promissores e diga
quantos ficaram de fora.

### 3. Pontuar cada prospect (1–5)

- **Encaixe de nicho** — o conteúdo combina com a categoria
- **Encaixe de audiência** — país/idioma, quando houver evidência
- **Alcance** — seguidores e curtidas recentes
- **Qualidade do engajamento** — use comentários (média/mediana) e
  não likes. Sugestão de escala para `avg_comments` (28d): ≥500: 1,0 ·
  ≥100: 0,9 · ≥30: 0,75 · ≥10: 0,6 · ≥5: 0,5 · >0: 0,25 · 0/null: 0.
- **Segurança de marca** — controvérsia ou incompatibilidade óbvia
- **Contatabilidade** — link/e-mail público na bio

### 4. Entregar a lista

## Formato de saída

```markdown
# Lista de Prospects: {nicho}

| Criador | Seguidores | Comentários médios (28d) | Encaixe | Contato | Notas |
|---|---|---:|---:|---:|---|---|

## Melhores encaixes
1. ...

## Ângulos de abordagem
- ...

## CSV
```csv
creator,platform,profile_url,followers,avg_comments_28d,fit_score,contact_path,notes
```
```

## O que NÃO prometer

- Não iguale número alto de seguidores a bom encaixe.
- Não raspe nem exponha contato privado. Use só links públicos.
- Não esconda a incerteza quando o perfil tem poucos dados públicos.
- Não prometa busca por hashtag, som ou palavra-chave — não existe.
- Não infira idade/gênero dos criadores — esses dados não são
  devolvidos.
- Não prometa número de seguidores na etapa de busca: `account-search`
  não devolve seguidores — só `profile` (1 chamada por candidato).
- Não use a média de likes de `posts` nem `avg_likes` de
  `metric-cards` para ranquear: ambos zeram/nulificam com frequência.
- Não trate `posts_per_week` acima de ~35 como cadência real sem
  checar `posts_in_covered_days` (teto de 100).
- Não prometa e-mail de contato: nas contas testadas, só há link
  público na bio.
