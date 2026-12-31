# Central dos hosts

O painel host-health mantém b760i e x570 lado a lado. O seletor altera os detalhes recolhidos por host. NVIDIA e ZFS têm destino fixo. A atualização é de 30 segundos. A coleta exige amostras de até 90 segundos e sucesso dos cinco alvos do b760i ou quatro do x570. Uma interrupção do próprio Mimir pode impedir a avaliação desse indicador.

O inventário SMART espera cinco discos no b760i e dois no x570. Atualize os totais se trocar o inventário. O ZFS espera tank e scratch online e sem erros de dados. Os destaques de capacidade começam em 80% e 90%. Temperaturas são referências visuais, com 75/90 °C para CPU e 80/90 °C para GPU. Ajustar após observar os picos de carga. A ocupação do sistema cobre / no b760i e /var no x570.

## Próximas medições em ordem de prioridade

1. Disponibilidade real. Executar sondas HTTP com blackbox_exporter fora dos hosts testados para Grafana, LiteLLM e Basalt. Conferir códigos esperados e duração de resposta. Cruzar com o estado Ready e a disponibilidade Active de cada nó, publicados por um serviço no manager com acesso somente de leitura aos endpoints de nós, serviços e tarefas do Docker via proxy restrito. Simular perda de uma sonda sem parar o host e validar que o painel distingue falha da aplicação de perda de coleta.
2. Saturação. Ativar loadavg e pressure no Node Exporter após verificar /proc/pressure nos dois sistemas. Comparar carga de 5 minutos por CPU lógica e tempo de espera por CPU, memória e I/O com os arquivos do host durante carga. Mostrar pressão sustentada junto dos gráficos de uso.
3. Rede física. Identificar a interface de saída de cada host. Ler os contadores no namespace de rede do host com um coletor local, por exemplo via textfile do Node Exporter com escrita atômica. Validar bytes, erros e descartes com ip -s link. Excluir veth, bridges e overlays para evitar duplicação. Mostrar taxas por direção em cinco minutos.
