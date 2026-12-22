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
