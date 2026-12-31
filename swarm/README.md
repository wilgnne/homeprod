# GitOps pelo Arcane

O ambiente b760i é o manager. Use o repositório homeprod, direção Deploy, alvo Stack e sincronização da pasta inteira para cada stack. Altere os arquivos pelo Git. Mantenha as sincronizações antigas dos projetos Compose basalt e observability desativadas. Nunca inicie duas cópias dos serviços que gravam nos mesmos datasets.

| Nome | Arquivo | Destino |
|---|---|---|
| basalt | swarm/basalt/stack.yaml | Qwen com dois slots, Inkling com um, volume basalt_weights no x570 |
| litellm | swarm/litellm/stack.yaml | Gateway e PostgreSQL no b760i |
| observability | swarm/observability/stack.yaml | Serviços com dados no b760i, Node Exporter e cAdvisor globais, NVIDIA em nós com gpu=nvidia |
| obs-b760i | swarm/obs-b760i/compose.yaml | Projeto Arcane no b760i para SMART e ZFS |
| obs-x570 | swarm/obs-x570/compose.yaml | Projeto Arcane no x570 para SMART |

Os projetos de hardware usam o mapeamento devices do Compose. Só expõem métricas na overlay obs-metrics. O exporter de GPU usa o runtime padrão NVIDIA no x570. Os arquivos CIL em selinux são pré-requisitos no host CoreOS, instalados com semodule -i. Verifique o domínio homelab_cadvisor.process no cAdvisor, homelab_smart.process no SMART e SELinux Enforcing. O Docker CLI ignora security_opt em stack deploy. Use o Arcane para aplicar a stack de observabilidade.

A overlay externa obs-ingress liga somente Grafana e a entrada OTLP ao Traefik. obs-metrics e obs-ingress são attachable. O serviço discovery consulta DNS interno e node_uname_info para identificar nós sem montar o socket do Docker. O dashboard usa host e coleta /var no CoreOS. Os datasets em /tank/docker/volumes/observability devem existir com permissões adequadas antes do primeiro deploy. Confira as montagens, a saúde do ZFS e o acesso ao armazenamento S3 antes de recuperar o ambiente.

As variáveis obrigatórias da observabilidade ficam no Arcane. As credenciais do Basalt e LiteLLM são secrets externos do Swarm. Não inclua arquivos de ambiente ou valores secretos no repositório. Preserve o volume litellm_pg e o volume local basalt_weights. As imagens locais do Basalt devem estar carregadas no worker antes da atualização.

Para validar, confira as tarefas no Arcane, as duas instâncias em up{job="docker"}, o filtro Host no dashboard e o acesso autenticado aos modelos. Ao reverter, interrompa primeiro os serviços com estado antes de voltar aos manifests antigos.
