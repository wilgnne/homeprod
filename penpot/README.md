# Penpot no Arcane

O projeto usa a rede Docker externa `proxy` do Traefik e o DNS wildcard do
homelab. O frontend atende em **https://penpot.lab.wilgnne.dev** e encaminha
o MCP por HTTP e WebSocket. PostgreSQL e arquivos de design usam volumes
persistentes.

## Projeto no homelab

O projeto `penpot` está cadastrado diretamente no Arcane, no ambiente
`b760i`. Para atualizar esse projeto, aplique as alterações de
`compose.yaml` no editor do Arcane e preserve as variáveis existentes.

## Implantação a partir do Git

1. No Arcane, crie um **Git Sync** para este repositório no ambiente que executa
   o Traefik. Selecione a referência que contém o projeto e informe
   `penpot/compose.yaml` como caminho do Compose. [Git Sync do Arcane](https://getarcane.app/docs/docker/git-sync)
2. Nas variáveis do projeto, defina `PENPOT_SECRET_KEY` com a saída de
   `openssl rand -base64 64 | tr -d '\n'` e `PENPOT_DATABASE_PASSWORD` com a saída
   de `openssl rand -hex 32`. Guarde os dois valores para os próximos deploys.
3. Faça o deploy.

## Primeira conta

No terminal do serviço `penpot-backend` no Arcane, execute o comando abaixo e
informe os dados da conta. O cadastro público fica desativado. [Administração do Penpot via CLI](https://help.penpot.app/technical-guide/getting-started/docker/)

```bash
python3 manage.py create-profile
```

Abra **https://penpot.lab.wilgnne.dev** e entre com a conta criada.

## MCP

Use o endpoint Streamable HTTP **https://penpot.lab.wilgnne.dev/mcp/stream**.
No Codex, por exemplo:

```bash
codex mcp add penpot --url https://penpot.lab.wilgnne.dev/mcp/stream
codex mcp login penpot
```

Autorize o cliente no navegador, abra um arquivo e selecione **MCP → Connect**
na barra de ferramentas. Mantenha a aba aberta e peça ao cliente para listar
as sessões ou ler a página atual. O cliente MCP precisa conseguir acessar o
domínio pela rede do homelab. [Documentação do MCP do Penpot](https://help.penpot.app/mcp/)

## MCP REST/RPC privado

O serviço adicional `penpot-rest-mcp` usa o [Dockerfile de zcube v1.0.0](https://github.com/zcube/penpot-mcp-server/tree/d5056a562c23514c34606b5a696319d83f5b85e3)
por SHA completo. O pull anônimo do GHCR foi negado. O build requer acesso
a GitHub, Docker Hub e npm. A imagem foi testada em linux/amd64.
No projeto existente, acrescente somente esse serviço em `services` no Arcane,
preservando as variáveis e demais definições. Confira o build e a saúde.
O healthcheck verifica a sintaxe do servidor. O processo ocioso mantém o
contêiner disponível para uma sessão stdio independente por execução.

Para agentes que já têm acesso administrativo ao Docker de b760i, configure
o comando MCP abaixo, herdando `PENPOT_ACCESS_TOKEN` do ambiente seguro do
cliente. Não conceda acesso ao socket Docker para viabilizar este uso.

```sh
docker exec -i -e PENPOT_ACCESS_TOKEN penpot-penpot-rest-mcp-1 node dist/index.js
```

O PAT pertence ao usuário da sessão e pode permitir escrita. Não o grave no
Compose. O modo HTTP upstream compartilha o PAT e não autentica o cliente.
Não publique portas. O servidor usa `http://penpot-frontend:8080/api/rpc`
na rede interna. O MCP oficial e sua rota OAuth continuam independentes.

Para validar, execute `node penpot/check-mcp.mjs` com a mesma variável.
A verificação consulta apenas equipes e omite o conteúdo. Sem PAT, o
Penpot 2.20.0 respondeu 401. Com RPC simulado, a imagem respondeu a
initialize, tools/list (81 ferramentas) e list_teams. A validação com PAT
real depende de credencial autorizada e suporte a access tokens na instância.

### Validação no Arcane em 2026-12-25

Em b760i, os oito serviços ficaram em execução e os sete contêineres
anteriores foram preservados. O contêiner `penpot-penpot-rest-mcp-1`
ficou healthy sem portas publicadas. Pelo comando acima, `initialize` e
`tools/list` passaram com 81 ferramentas. Esse teste usou um valor fictício
apenas para iniciar o servidor, sem chamadas ao Penpot. A chamada real
`list_teams` continua pendente por falta de PAT autorizado.
