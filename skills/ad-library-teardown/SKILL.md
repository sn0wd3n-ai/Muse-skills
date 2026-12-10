---
name: ad-library-teardown
description: "PARCIAL — sem Ad Library no instagram-cli, mas a Biblioteca de Anúncios da Meta é pública na web e pode ser lida pelo navegador (sem login). Esta versão ensina o fluxo via navegador para anúncios ativos da Meta e mantém o teardown manual com material fornecido para Google/LinkedIn. Sem API externa."
version: 2.1.0-muse
author: Muse
license: MIT
---

# Teardown de Biblioteca de Anúncios — PARCIAL (Meta via navegador)

**Status: PARCIAL.** Não existe busca nem leitura de Biblioteca de
Anúncios no conector Instagram do Muse — por isso a skill nasceu
como INVIÁVEL. Mas a **Biblioteca de Anúncios da Meta é pública na
web** (facebook.com/ads/library): qualquer pessoa pode pesquisar por
nome de anunciante ou palavra-chave, sem login e sem conta, e ver os
anúncios ativos. O fluxo principal desta skill é ler essa biblioteca
pública pelo navegador. Google e LinkedIn continuam só com material
fornecido (ver "O que NÃO prometer").

> **Atenção:** o fluxo via navegador foi documentado a partir da
> documentação pública da Meta e de guias de 2026 — o teste
> end-to-end no navegador, com um anunciante real, ainda está
> pendente. Se a biblioteca não carregar ou pedir login, volte ao
> teardown manual do Passo 2 e diga isso.

> **Conta:** esta skill não usa a conta conectada para buscar anúncios
> (não há comando para isso). Se a análise precisar de posts orgânicos
> do anunciante como contexto, aí sim o primeiro passo é
> `/opt/hatch/bin/instagram-cli accounts` e usar o `user_fbid`
> retornado como `--account-id <user_own_fbid>`.

## Por que não é pelo conector

- `instagram-cli help` não lista nenhum comando de Ad Library.
- Não há endpoint de busca de anunciantes, listagem de anúncios
  ativos, detalhe de anúncio nem transcrição de anúncio em vídeo.
- Sem API externa, não há como listar "todos os anúncios ativos de
  uma marca" automaticamente pelo conector.

## Fluxo principal: ler a Biblioteca de Anúncios da Meta no navegador

A biblioteca é pública, gratuita e pesquisável sem login. Abra no
navegador `facebook.com/ads/library` e:

1. **Escolha o país** — só aparecem anúncios exibidos naquele país.
   Para o Brasil, escolha Brasil (ou "All" para ver todos os países).
2. **Categoria: "All ads"** (a menos que o tema seja político/
   eleitoral, habitação, emprego ou produtos financeiros — categorias
   especiais com arquivo próprio).
3. **Pesquise pelo nome do anunciante** — digite o nome exato da
   Página e escolha a Página sugerida para ver todos os anúncios
   ativos dela. Buscar pelo nome do anunciante é mais confiável que
   por palavra-chave (a busca por palavra-chave só casa com o começo
   do texto do anúncio).
4. **Filtre** por plataforma (Instagram, Facebook...), idioma, tipo
   de mídia (imagem/vídeo), status ativo e data de impressão.
5. **Abra cada anúncio** ("See ad details") e anote: texto, criativo
   (imagem/vídeo), data de início, Library ID (link permanente do
   anúncio) e faixa de impressões, quando mostrada. A transparência
   da Página mostra ainda data de criação da Página, países de
   administração e histórico de nomes.

Regras de cobertura — diga-as no relatório:

- Anúncios comerciais comuns só aparecem **enquanto estão ativos**;
  ao pausar, somem da vista pública. A lista é uma foto do momento,
  não um arquivo.
- A biblioteca **não mostra** segmentação, gasto nem performance
  de anúncios comerciais comuns — só que o anúncio existe, o
  criativo, o texto e a data de início (e, desde 2026, uma faixa de
  impressões para todos os anúncios).
- Se a marca não aparecer, pode ser que ela não anuncie naquele
  país, que o nome da Página seja diferente do nome da marca, ou
  que os anúncios estejam pausados — não afirme que ela "não
  anuncia".

## Alternativa que funciona: teardown manual com material fornecido

### Passo 1 — a pessoa fornece o material (um dos caminhos)

- Link da Biblioteca de Anúncios da Meta / Google / LinkedIn, ou
- prints/texto dos anúncios copiados, ou
- links dos anúncios individuais.

> Para Google e LinkedIn não há fluxo via navegador documentado
> nesta skill: o teardown desses é só com o material informado.
> Para a Meta, prefira o fluxo do navegador acima e use o material
> fornecido só quando a biblioteca não carregar.

### Passo 2 — contexto orgânico (opcional, via conta conectada)

```sh
/opt/hatch/bin/instagram-cli profile --account-id <user_own_fbid> --username <username do anunciante>
/opt/hatch/bin/instagram-cli posts --account-id <user_own_fbid> --username <username do anunciante> --limit 50
```

Isso mostra o posicionamento orgânico — não os anúncios.

### Passo 3 — teardown do material informado

Com o texto dos anúncios em mãos (da biblioteca, via navegador, ou
do material fornecido), agrupe por:

- dor
- persona
- oferta
- prova / prova social
- recurso / benefício
- objeção tratada
- comparação / ângulo alternativo
- urgência / desconto

Extraia: ganchos, títulos, padrões de texto principal, CTAs,
afirmações, ofertas, conceitos criativos. Sugira testes a partir
dos padrões repetidos e das brechas — não ideias aleatórias.

## Formato de saída

```markdown
# Teardown de Anúncios: {marca}

## Resumo
- Anúncios analisados: {quantidade} (Biblioteca de Anúncios da Meta,
  via navegador, em {data} — foto do momento / material fornecido
  pela pessoa)
- Plataformas: Meta / Google / LinkedIn
- Fonte: Biblioteca de Anúncios da Meta (navegador) ou links/textos
  informados — sem busca automática via conector
- Posicionamento principal:
- Oferta repetida mais forte:

## Ângulos de mensagem
| Ângulo | Evidência | Exemplos |
|---|---|---|

## Arquivo de ganchos e títulos
- "..."

## Ofertas e CTAs
| Oferta | CTA | Plataforma | Exemplo |
|---|---|---|---|

## Notas de vídeo (só se houver transcrição fornecida)
- [Anúncio](url): resumo, gancho, melhor citação

## O que parecem estar testando
1. ...

## Testes recomendados para nós
1. ...
2. ...

## Fontes
- [Anúncio](url)
```

## O que NÃO prometer

- Não afirme que um anúncio está "vencendo" só porque está ativo.
  Diga que está ativo ou repetido; performance não é pública.
- Não invente gasto, taxa de conversão ou segmentação — a
  biblioteca pública não mostra isso para anúncios comerciais.
- Não afirme ter listado "todos os anúncios" de uma marca: anúncios
  pausados somem da vista pública e a busca por palavra-chave é
  limitada. Diga a data, o país e o filtro usados.
- Não prometa teardown de Google ou LinkedIn pela biblioteca: nesta
  versão, esses dois são só com material fornecido pela pessoa.
- Não ignore anúncios repetidos: repetição costuma ser sinal.
