---
name: arcane
description: Use a API do Arcane deste repositório para consultar agentes, contêineres e projetos Docker Compose ou executar operações de gerenciamento solicitadas.
---

# Arcane

Use a base `https://arcane.lab.wilgnne.dev/api` e acrescente o caminho da operação conforme a especificação. Consulte a definição da instância para verificar o método, os parâmetros, o formato do corpo e a resposta esperada. [Referência interativa](https://arcane.lab.wilgnne.dev/api/docs) · [OpenAPI JSON](https://arcane.lab.wilgnne.dev/api/openapi.json)

## Autenticação

`ARCANE_API_TOKEN` deve conter uma chave de API criada em **System → API Keys → Create API Key**, com as permissões necessárias para a tarefa. Envie o valor no cabeçalho `X-API-Key`. [Documentação de autenticação](https://getarcane.app/docs/reference/api#generating-an-api-key)

Configure `ARCANE_API_TOKEN` como segredo no ambiente que inicia o agente. Para iniciar o Codex a partir de um terminal Bash, leia a chave sem exibi-la e exporte a variável na mesma sessão:

```bash
read -rsp 'Chave de API do Arcane: ' ARCANE_API_TOKEN && export ARCANE_API_TOKEN
printf '\n'
```

Se a variável estiver vazia, informe ao usuário que a sessão precisa receber o segredo no ambiente. Mantenha o valor fora do chat, dos arquivos versionados e dos logs. Use os exemplos com o rastreamento do shell desativado. Envie a chave apenas à instância indicada acima.

## Chamadas à API

Use `curl` no Bash. Defina a função a seguir na mesma execução do shell que fará a chamada. O cabeçalho é passado pela entrada padrão do `curl` para manter a chave fora dos argumentos do processo.

```bash
arcane_api() {
  local method="$1" path="$2"
  shift 2
  : "${ARCANE_API_TOKEN:?Configure ARCANE_API_TOKEN no ambiente do agente}"

  curl --silent --show-error --fail-with-body --connect-timeout 10 \
    --request "$method" --header @- "$@" \
    "https://arcane.lab.wilgnne.dev/api${path}" \
    <<< "X-API-Key: ${ARCANE_API_TOKEN}"
}

arcane_api GET /agents --max-time 30
```

- Use `GET /agents` para identificar o agente pelo nome e obter seu `id`. Use esse ID em `GET /agents/{id}/containers` ou `GET /agents/{id}/projects`. Para percorrer listas paginadas, consulte os parâmetros `start` e `limit` no OpenAPI.
- Para uma operação que recebe JSON, monte o corpo conforme o schema e acrescente `--json @payload.json` à chamada. Passe o método e o caminho definidos no OpenAPI.
- Execute alterações solicitadas após identificar o agente e o recurso de destino. Se uma alteração perder a conexão ou expirar, consulte o estado do recurso ou da atividade antes de reenviar a chamada. Para operações que retornam NDJSON, use `--no-buffer` e acompanhe o evento de conclusão ou erro descrito na documentação.
- Em caso de erro, preserve a mensagem da API ao explicar a falha. Em `401`, verifique se a chave está disponível e válida. Em `403`, confira as permissões da chave para a operação. Em `404`, confira a rota e os IDs do agente e do recurso.
