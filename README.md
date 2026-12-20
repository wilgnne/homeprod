# homeprod

Servicos self-hosted mantidos neste repositorio:

- `plane/`: Plane
- `outline/`: Outline
- `freetoken/`: FreeToken com proxy Ollama para Open WebUI
- `9router/`: 9Router atrás do Traefik em `9router.lab.wilgnne.dev`
- [`herdr/`](herdr/README.md) — Herdr Core via SSH pelo Traefik
- [`observability/`](observability/README.md) — Grafana, Mimir, Loki, Tempo e métricas do host
- [Android](android/README.md) — dispositivo Android 14 com KVM, ADB, ws-scrcpy-web e MCP

## Orca com Coder Desktop

Selecione **Homeprod (Coder SSH)** para criar um worktree Git no workspace
Coder existente. Conecte o Coder Desktop e valide a chave SSH do host por
um canal confiável antes do primeiro acesso. Para usar outro endereço do
mesmo ambiente, defina `HOMEPROD_CODER_HOST` no processo do Orca.

O usuário `vscode` precisa ter acesso a `/workspaces/homeprod`, com Codex
e GitHub CLI autenticados e o Git configurado com `gh auth setup-git`
para HTTPS. O fetch inicial usa HTTPS sem alterar a URL do origin.
O setup verifica as ferramentas e o acesso ao Docker. Os worktrees
compartilham o daemon Docker, as portas e as contas do ambiente.
Excluir um worktree mantém o workspace Coder ativo.
