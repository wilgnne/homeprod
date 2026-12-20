# Android no homeprod

Um Android 14 x86_64 com Google APIs, duas vCPUs KVM e renderização acelerada pela Intel UHD 770 via Mesa Zink. O ws-scrcpy-web e o Mobile MCP compartilham o dispositivo pelo ADB interno `emulator:5555`. Os volumes `data` e `scrcpy_data` persistem entre recriações.

| Serviço | Acesso | Proteção |
| --- | --- | --- |
| ws-scrcpy-web | https://android.lab.wilgnne.dev/ | HTTPS, WebSocket e Basic Auth |
| Mobile MCP | https://android.lab.wilgnne.dev/mcp | HTTPS e token Bearer |
| ADB | `android.lab.wilgnne.dev:5555` | Tailscale e lista de IPs de origem |

## Implantação

Use os dois projetos no mesmo Docker Engine Linux, com `/dev/kvm` e Docker Compose recente. O Traefik publica a porta TCP apenas em `100.104.156.97`, endereço usado no CoreDNS. Confirme que esse IPv4 pertence à interface Tailscale do host antes de recriar o Traefik. Se houver divergência, ajuste o IP no Compose do Traefik e no DNS. Não use um bind em todas as interfaces.

O ADB do emulador aceita conexões sem autorização por chave. Na política do Tailscale, restrinja a porta TCP 5555 do host aos clientes de teste. O Traefik também exige que a origem esteja em `100.64.0.0/10` e em `ANDROID_ADB_CLIENTS`. Não conecte serviços de terceiros à rede Docker `android-ingress`, que dá acesso direto ao dispositivo.

Na raiz do repositório, prepare a rede externa e a configuração local. Preserve as variáveis existentes do Traefik para Cloudflare, ACME e autenticação do dashboard.

```sh
docker network inspect android-ingress >/dev/null 2>&1 || docker network create android-ingress
(umask 077; cp -n android/.env.example android/.env)
htpasswd -nB android
openssl rand -hex 32
```

Preencha `android/.env` com os seguintes valores.

- `ANDROID_WEB_AUTH` recebe a linha inteira do htpasswd entre aspas simples, preservando os símbolos de dólar.
- `MOBILEMCP_AUTH` recebe o token aleatório do OpenSSL.
- `ANDROID_ADB_CLIENTS` recebe os IPv4 dos clientes autorizados, obtidos com `tailscale ip -4` em cada cliente, com sufixo `/32` e separados por vírgula.

O Compose do Android exige os três valores. A aplicação da mudança reinicia o Traefik e pode interromper brevemente as conexões existentes.

```sh
docker compose -f traefik/compose.yaml config -q
docker compose -f android/compose.yaml config -q
docker compose -f traefik/compose.yaml up -d traefik
docker compose -f android/compose.yaml up -d --build --wait
./android/check.sh
```

O teste verifica KVM, o renderizador, HTTP e ADB do scrcpy, descoberta do dispositivo, leitura da interface e captura pelo MCP. Use `./android/check.sh --control` para abrir as Configurações e voltar à tela inicial. Execute apenas um fluxo de controle por vez.

## Acesso e validação externa

Abra o painel no Chromium, autentique-se e clique em **connect**. O domínio é adicionado a `allowedHosts` no início sem apagar as demais opções. O Traefik preserva o Host e encaminha o WebSocket. O primeiro boot do painel baixa o ADB.

No cliente autorizado, valide o DNS e a conexão. Repita o teste de conexão em um cliente fora da lista e confirme que o aparelho não aparece como conectado.

```sh
getent hosts android.lab.wilgnne.dev
adb connect android.lab.wilgnne.dev:5555
adb -s android.lab.wilgnne.dev:5555 shell getprop ro.build.version.release
```

Para o Codex, defina `ANDROID_MCP_TOKEN` no ambiente do cliente com o valor de `MOBILEMCP_AUTH`. Adicione em `~/.codex/config.toml`:

```toml
[mcp_servers.android]
url = "https://android.lab.wilgnne.dev/mcp"
bearer_token_env_var = "ANDROID_MCP_TOKEN"
```

O [Mobile MCP](https://github.com/mobile-next/mobile-mcp) 1.0.23 roda com telemetria desativada. Consulte `mobile_list_available_devices`, selecione `emulator:5555` e teste `mobile_take_screenshot`. Para tocar, prefira as coordenadas de `mobile_list_elements_on_screen`, pois as capturas podem ser redimensionadas.

## GPU Intel UHD 770

O Mesa Zink traduz OpenGL para Vulkan. Antes de subir a stack em outro host, confira o dispositivo e o GID com `ls -ln /dev/dri`. O Compose usa `/dev/dri/renderD128` e o grupo `105`.

Para conferir o renderizador, execute `dumpsys SurfaceFlinger | grep '^GLES:'` no shell do ws-scrcpy. No homelab, a saída deve incluir `zink Vulkan` e `Intel(R) UHD Graphics 770`. Se aparecer `llvmpipe`, o OpenGL está usando a CPU, mesmo que o Vulkan detecte a GPU.

Mantenha uma única instância do emulador por volume. Na inicialização, o serviço renomeia o arquivo de bloqueio anterior do AVD para `hardware-qemu.ini.lock.previous`.
