# Central dos hosts

O painel host-health mantém b760i e x570 lado a lado. O seletor altera os detalhes recolhidos por host. NVIDIA e ZFS têm destino fixo. A atualização é de 30 segundos. A coleta exige amostras de até 90 segundos e sucesso dos seis alvos do b760i ou cinco do x570. Uma interrupção do próprio Mimir pode impedir a avaliação desse indicador.

O inventário SMART espera cinco discos no b760i e dois no x570. Atualize os totais se trocar o inventário. O ZFS espera tank e scratch online e sem erros de dados. Os destaques de capacidade começam em 80% e 90%. Temperaturas são referências visuais, com 75/90 °C para CPU e 80/90 °C para GPU. Ajustar após observar os picos de carga. A ocupação do sistema cobre / no b760i e /var no x570.

## Coleta complementar

- O serviço central no b760i faz GET HTTPS com validação TLS a cada 30 s em Grafana /api/health, LiteLLM /health/liveliness e Basalt /health. Exige 200. Mede alcance pelo Traefik a partir do manager, sem testar inferência ou acesso externo. O x570 usa DNS diferente e não participa das sondas. Para detectar perda do próprio manager, será necessária uma sonda independente com DNS interno.
- O HAProxy na rede privada permite somente GET /v1.47/nodes e /v1.47/services?status=true. Apenas o proxy monta o socket do Docker (grupo 984 no b760i). Os dados publicados são Ready, Active e totais de tarefas desejadas e em execução. O job central-swarm deve estar disponível. O painel sinaliza dados ausentes após 90 s.
- Node Exporter lê loadavg e pressure no Linux. PSI mostra a fração do tempo com alguma tarefa esperando CPU, memória ou I/O. A carga de cinco minutos é dividida pelo número de CPUs lógicas.
- O serviço global physical lê apenas enp3s0 no b760i e enp4s0 no x570 em /host/sys/class/net. Atualizar o mapa em configs/central.py se a interface mudar. Os gráficos usam médias em bytes por segundo e aumentos de erros e descartes em cinco minutos. Conferir com ip -s link.
