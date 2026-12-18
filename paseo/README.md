# Paseo no laboratório

O Traefik recebe HTTPS e WebSocket em https://paseo.lab.wilgnne.dev e encaminha para a porta interna 6767. Use a rede privada do laboratório com o DNS do CoreDNS. O relay externo está desativado. A rede Docker externa proxy e o certificado do domínio devem estar disponíveis.

## Implantação

Execute nesta pasta na VPS. O comando gera uma senha apenas se o arquivo .env ainda não existir. Para implantação via painel, defina PASEO_PASSWORD nos segredos do serviço.

```bash
docker network inspect proxy >/dev/null
(umask 077; test -e .env || printf 'PASEO_PASSWORD=%s\n' "$(openssl rand -hex 32)" > .env)
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
curl -fsS https://paseo.lab.wilgnne.dev/api/health
```

No navegador abra https://paseo.lab.wilgnne.dev. No Mac e celular adicione uma conexão direta segura ao mesmo domínio na porta 443 e informe a senha do .env. Guarde a senha em local privado. A senha permite controlar terminais e agentes.

## Agentes e projetos

```bash
docker compose exec --user paseo paseo-server bash
codex login --device-auth
coder login https://coder.lab.wilgnne.dev
cd /workspace
```

O login do Coder é opcional. A CLI por si só não agrega workspaces remotos na interface do Paseo. Para testar a continuidade entre clientes, abra um projeto no Mac, inicie uma tarefa e acompanhe a mesma sessão no celular.

Os volumes paseo-home e paseo-workspace preservam credenciais, estado e projetos. Não execute docker compose down -v se quiser mantê-los. O usuário paseo e os agentes podem usar sudo sem senha dentro do container. Use apenas com projetos confiáveis. Pacotes instalados manualmente via apt se perdem ao recriar o container.

A imagem herda o entrypoint e o healthcheck do [Paseo oficial](https://paseo.sh/docs/docker). Para atualizar, revise a versão e o digest no Dockerfile. O build instala Coder estável e Codex latest por padrão. Defina CODEX_VERSION para fixar a versão do Codex.
