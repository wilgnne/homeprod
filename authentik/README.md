# Authentik no b760i

Projeto Compose gerenciado pelo Arcane em modo deploy. A rede externa proxy conecta o servidor ao Traefik. O worker usa o usuário da imagem sem acesso ao socket Docker. Atualize as tags e os digests juntos.

No Arcane, manter PG_PASS e AUTHENTIK_SECRET_KEY aleatórios e independentes. Inicializar com AK_PUBLISH=false e AK_INITIAL_PASSWORD temporária. Verificar a conta akadmin antes de remover AK_INITIAL_PASSWORD e definir AK_PUBLISH=true. Nunca publicar uma base vazia. Em recuperação, manter a rota fechada até restaurar a base e validar o acesso.

Persistir data (UID 1000) e postgresql em /tank/docker/volumes/authentik. Para recuperação preservar dump do PostgreSQL, arquivos de data e segredos do Arcane em local independente e cifrado. Não versionar credenciais ou backups.
