# Observabilidade do host

O OpenTelemetry Collector coleta métricas a cada 30 segundos na rede `telemetry` e as envia ao Mimir. O Grafana provisiona o dashboard [Homelab / Saúde do host](https://grafana.lab.wilgnne.dev/d/host-health/saude-do-host) com a fonte de dados Mimir.

| Serviço | Coleta |
| --- | --- |
| `host-node` | CPU, RAM, swap, tempo ligado, ocupação do filesystem raiz, I/O por dispositivo e sensores de temperatura do Linux. |
| `cadvisor` (job `docker`) | CPU em núcleos e memória em uso (working set) por container Docker. |
| `host-zfs` | Capacidade total, alocada e livre de cada pool importado, percentual de ocupação e estado do pool. Os valores são os de `zpool`. |
| `host-zpool-health` | Estado e erros por vdev, erros de dados por pool e resultado do scrub ou resilver. Usa o JSON do OpenZFS 2.3 ou posterior. |
| `host-smart` | Estado SMART, registros de erros, temperatura, setores problemáticos em discos ATA e desgaste e erros de mídia em NVMe. |
| `host-gpu` | Utilização, VRAM total e usada, temperatura e potência das GPUs NVIDIA quando o driver expõe essas métricas. |

O dashboard abre com um resumo do host. A seção **Containers Docker** mostra os dez maiores consumidores de CPU e RAM. Use o filtro **Container** para comparar serviços específicos. A seção **GPU NVIDIA** acompanha utilização, VRAM, temperatura e potência. Abaixo de **Uso de disco**, expanda as seções de ZFS e SMART para investigar a saúde do armazenamento.

No cAdvisor v0.55.1, `--disable_metrics` mantém as exclusões padrão explícitas e acrescenta `disk`. Isso desativa as varreduras de uso do sistema de arquivos e de inodes dos containers, que chegaram a levar 55 segundos e causaram timeouts no scrape do OpenTelemetry Collector. O dashboard usa `container_cpu_usage_seconds_total` e `container_memory_working_set_bytes` para os containers, enquanto o `host-node` coleta o uso de disco do host. [Opções do cAdvisor v0.55.1](https://github.com/google/cadvisor/blob/v0.55.1/docs/runtime_options.md) · [Métricas do cAdvisor v0.55.1](https://github.com/google/cadvisor/blob/v0.55.1/docs/storage/prometheus.md)

## Implantação pelo Arcane

1. Atualize o projeto `observability` no host Linux que executa os demais serviços do homelab. Em um Git Sync que recebe arquivos do repositório, habilite **Sync Files** para incluir `configs/` e `dashboards/`. Em um projeto editado no Arcane, mantenha esses diretórios ao lado de `compose.yaml`. [Git Sync do Arcane](https://getarcane.app/docs/docker/git-sync)
2. Adicione `COMPOSE_PROFILES=zfs,nvidia,smart` ao `.env` do projeto. O perfil `zfs` precisa de `/dev/zfs` e dos utilitários `zpool` e `zfs` instalados no host, executáveis pelo usuário `nobody`. O perfil `nvidia` usa o driver e o NVIDIA Container Toolkit do host, como o Ollama da stack. O perfil `smart` coleta os dispositivos listados em `host-smart` no Compose. Se os nomes mudarem, atualize `devices` e os argumentos `--smartctl.device` juntos. O exportador usa `standby` para evitar acordar discos ATA durante a leitura periódica. [ZFS Exporter](https://github.com/pdf/zfs_exporter/tree/v2.5.2#container) · [NVIDIA GPU Exporter](https://github.com/utkuozdemir/nvidia_gpu_exporter/blob/v2.2.0/docs/INSTALL.md) · [SMART Exporter](https://github.com/prometheus-community/smartctl_exporter/tree/v0.15.0)
3. Faça o redeploy e abra **Homelab → Saúde do host** no Grafana. Aguarde algumas coletas para preencher os gráficos que calculam taxas. Os exportadores ficam na rede `telemetry`, sem portas publicadas.

Em um host sem um desses dispositivos, habilite apenas o perfil aplicável. O painel **Coleta** mostra o endpoint do perfil desabilitado como **Indisponível**.

Os exportadores de Linux e ZFS montam `/` em modo somente leitura com propagação `rslave`. Se o Docker indicar que `/` é uma montagem privada, confira a coluna `PROPAGATION` com `findmnt -no PROPAGATION /` no host do Docker. O exporter de ZFS usa essa propagação para acompanhar desmontagens de datasets. [ZFS Exporter](https://github.com/pdf/zfs_exporter/tree/v2.5.2#container)

## Verificação

No Grafana Explore, selecione **Mimir** e consulte `up{job=~"docker|host-(node|zfs|gpu|zpool-health|smart)"}`. O valor esperado é `1` para cada endpoint ativo. Se o cAdvisor estiver saudável e o job `docker` estiver ausente após uma atualização de `configs/collector.yaml`, reinicie o serviço `collector` para recarregar a configuração. Para confirmar a leitura dos discos e pools, consulte `smartctl_device_smart_status`, `homelab_zfs_vdev_state` e `zfs_scrape_collector_success{collector="pool"}`. Se faltarem dados, confira os logs do serviço no Arcane.
