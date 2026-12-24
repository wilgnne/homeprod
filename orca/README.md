# Orca com Coder CLI

## Escolher a imagem

Configure o arquivo `.env` a partir de `.env.example` e selecione uma variante.

| ORCA_VARIANT | Uso |
| --- | --- |
| orcad | Padrão. Servidor headless sem cadastro nativo de hosts SSH. |
| electron | AppImage em modo servidor com Xvfb para gestão de hosts SSH pelo Desktop. |

As duas imagens incluem Coder CLI, GitHub CLI e o instalador do Codex. A rede externa `proxy` precisa existir. Para aplicar a escolha, execute nesta pasta

```bash
docker compose build orca-server
docker compose up -d --no-build orca-server
docker compose exec --user orca orca-server sudo -n id -u
```

O último comando deve imprimir 0. Trocar de variante recria o container e interrompe processos ativos. Use somente uma variante por vez com os volumes compartilhados.

## Desenvolvimento

Abra um terminal com `docker compose exec --user orca orca-server bash`. O Orca Server executa como `orca`, que pode instalar dependências com `sudo` sem senha nas duas variantes.

```bash
sudo apt-get update
sudo apt-get install -y ffmpeg
```

O usuário orca e qualquer agente que execute como ele têm sudo sem senha em todo o container, inclusive acesso às credenciais compartilhadas. Use somente com projetos confiáveis. As worktrees locais compartilham as instalações. Pacotes instalados com apt sobrevivem ao restart, mas se perdem na recriação. Inclua dependências permanentes no estágio common do Dockerfile ou instale ferramentas locais em ~/.local.

## Runtime e APIs SSH


O Compose fixa a [versão 1.4.321](https://github.com/stablyai/orca/releases/tag/v1.4.321) nas duas variantes. A variante orcad usa o pacote oficial server-only com orcad, Node e orca-ide. Essa variante dispensa Electron e Xvfb. Use o aplicativo desktop ou mobile. O pacote não inclui cliente web pareado, painéis de navegador ou ditado.
O argumento de build `ORCA_VERSION` seleciona a tag. Antes da extração,
`verify-download` confere o SHA-256 do arquivo da arquitetura escolhida em
`orca-server-sha256sums.txt` (orcad) ou no campo `digest` da API de releases
do GitHub (AppImage). Se a consulta falhar ou o hash faltar, aparecer mais
de uma vez, for inválido ou divergir, o build para.

O Traefik recebe HTTPS em `orca.lab.wilgnne.dev` e encaminha para a porta interna 6768 pela rede externa `proxy`. Confira o DNS e o certificado TLS. Se já existir um `.env`, mantenha `ORCA_PAIRING_ADDRESS=https://orca.lab.wilgnne.dev`. Um valor definido ali substitui o padrão.

Para novos pareamentos, use o link no Mac em Settings → Remote Orca Servers → Add Server e o QR no Orca Mobile. Mantenha os códigos privados.

```bash
docker compose exec --user orca orca-server orca-ide pair --address https://orca.lab.wilgnne.dev
docker compose exec --user orca orca-server orca-ide pair --mobile --address https://orca.lab.wilgnne.dev
```

Antes de migrar, faça backup dos três volumes. Após a troca, confira os pareamentos e o acesso aos projetos.

## Login manual e SSH

Abra um bash como o usuário da aplicação para gravar a sessão no local correto:

```bash
docker compose exec --user orca orca-server bash
coder login https://coder.lab.wilgnne.dev
coder config-ssh --yes
```

Siga as instruções interativas do login. Para ferramentas que precisam descobrir
os workspaces lendo entradas individuais em `~/.ssh/config`, use
`coder config-ssh --yes --no-wildcard` após o login e repita quando os workspaces
mudarem.

`config-ssh` precisa do login: no CLI v2.39.0, a execução com um diretório de
configuração vazio retorna `You are not logged in`. A inicialização do container
não tenta autenticar nem configurar SSH automaticamente.

## Registrar workspaces do Coder no Orca Server

1. Aplique a imagem e a configuração atualizadas com `docker compose up -d --build orca-server`.
2. No bash do container, como `orca`, prepare e teste o acesso:

   ```bash
   docker compose exec --user orca orca-server bash
   coder login https://coder.lab.wilgnne.dev
   coder config-ssh --yes --no-wildcard
   coder list
   awk '/^Host / {print}' ~/.ssh/config
   ```

   Escolha o alias exato gerado para o workspace e teste, substituindo `ALIAS`:

   ```bash
   ssh -G ALIAS
   ssh ALIAS 'id; pwd'
   ```

   O teste deve funcionar a partir do container, usando a sessão persistida.
   O Coder configura o ProxyCommand; não use o domínio do painel Coder como
   endereço SSH do workspace. Ao alterar os workspaces, gere o config novamente.

3. Para cadastrar hosts no Mac, use electron e selecione o servidor pareado em Add project → SSH host. O teste acima verifica apenas o acesso via CLI.

## Navegador no servidor

Na variante `orcad`, use `orca tab create --headless --url https://example.org`
em um terminal do worktree para abrir uma aba sem o Desktop. O processo roda
como `orca` e depende do suporte do host a namespaces de usuário.

Ao atualizar o navegador ou o driver, atualize as URLs e os hashes em
`browser.checksums`. Confira os dois SHA-256 dos arquivos Linux do
[Chrome for Testing estável](https://googlechromelabs.github.io/chrome-for-testing/).
Para atualizar o Orca, confira a versão e os SHA-512 de
`@agent-browser/cli-linux-{x64,arm64}-gnu` no
[pnpm-lock.yaml da versão](https://github.com/stablyai/orca/blob/v1.4.321/pnpm-lock.yaml).
O servidor procura o executável ao lado de `orcad-server.js`.
O build recalcula o identificador do artefato com o preflight do orcad, pois
o hash inclui o driver. O lançador em `/opt/chrome/chrome` remove a opção
`--no-sandbox` adicionada automaticamente pelo driver no Docker.

## Persistência

O Compose mantém os seguintes volumes nomeados:

| Volume | Montagem | Conteúdo |
| --- | --- | --- |
| `orca-home` | `/home/orca` | Dados e configurações do Orca |
| `coder-config` | `/home/orca/.config/coderv2` | Configuração e sessão do Coder (`CODER_CONFIG_DIR`) |
| `coder-ssh` | `/home/orca/.ssh` | Configuração SSH, chaves e hosts conhecidos |

O entrypoint prepara os diretórios do Coder e SSH com proprietário `orca` e modo
`700`. As montagens preservam o login e a configuração SSH ao recriar o container.
`docker compose down -v` remove os volumes, incluindo a sessão salva.

Referências: [instalador oficial](https://coder.com/install.sh),
[acesso aos workspaces](https://coder.com/docs/user-guides/workspace-access) e
[config-ssh](https://coder.com/docs/reference/cli/config-ssh).
