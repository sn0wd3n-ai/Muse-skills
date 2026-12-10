# Skills de Pesquisa em Mídias Sociais para o Muse (Instagram)

Este repositório contém skills de pesquisa no Instagram adaptadas para
o Muse, **sem nenhuma API externa**. Funciona com a conta conectada de
cada usuário, sem API externa: a fonte de dados é sempre a própria
conta de Instagram conectada de quem estiver usando, via
`/opt/hatch/bin/instagram-cli`.

## Regra permanente

- A fonte de dados é sempre a conta conectada de quem está usando.
  Nunca hardcode um handle ou `user_fbid` de exemplo nas skills.
- O primeiro passo de toda skill é resolver a conta:
  `instagram-cli accounts` e usar o `user_fbid` retornado como
  `--account-id <user_own_fbid>`.
- Não existe chave de API aqui. Não referencie nenhuma variável de
  ambiente de API externa, nenhum endpoint externo e nenhum serviço
  de scraping.

## Diretrizes de autoria

- Skills ficam em `skills/<nome-da-skill>/SKILL.md`.
- Mantenha as skills com fluxo primeiro. Evite transformar cada skill
  num despejo de comandos — os comandos ficam em `muse-instagram-api`.
- Use `muse-instagram-api` como camada de dados.
- Redija em pt-BR, com linguagem simples e direta.
- Prefira exemplos que produzam um artefato concreto: relatório,
  tabela, CSV, arquivo de referências, teardown ou briefing.
- Não prometa dado privado ou de outra plataforma. O escopo é
  Instagram, conta conectada.
- Cada skill declara seu status no topo (VIÁVEL / PARCIAL / INVIÁVEL
  na forma original) e uma seção "O que NÃO prometer".
- Ao adaptar uma skill nova, atualize a tabela de viabilidade em
  `VIABILIDADE.md` e a lista de skills no `README.md`.

## Validação

Para mudanças só de documentação, verificação leve basta:

```bash
git diff --check
python3 scripts/validate-skills.py
```

O validador confere o frontmatter das skills e garante que nenhum
arquivo referencie API externa (nomes de serviços de scraping, chaves
de API e domínios de API externa são rejeitados).

Não rode builds pesados, a menos que o comportamento ou o empacotamento
mude.
