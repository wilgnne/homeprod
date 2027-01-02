# Basalt no Arcane

O Basalt mantém a API ativa com o modelo descarregado, carrega na primeira geração e descarrega depois de 600 segundos de inatividade. O cache KV é INT8. A janela total é de 475.136 tokens, incluindo histórico, ferramentas e resposta. O serviço admite até duas gerações simultâneas e limita a leitura do NVMe a 300 MB/s.

## Modelos e armazenamento

O worker `model-download` baixa os arquivos de `models.json` do Hugging Face para o volume `weights`, criado pelo Compose. O Basalt monta esse volume como somente leitura e inicia depois que o worker conclui. Os downloads reutilizam os arquivos no volume. Reserve cerca de 89 GB para os três packs. O volume anterior `qwen4-bench-weights` pode continuar sendo usado pelos benchmarks.

Para adicionar um pack, registre o repositório, arquivo e revisão em `models.json` e adicione o caminho em `basalt.json`. Configure `HF_TOKEN` no ambiente do projeto se algum repositório exigir autenticação.

A variante [Abliterated NVFP4](https://huggingface.co/Shockem/Qwen4-35B-A3B-Abliterated-NVFP4-Basalt) usa o ID `qwen4-35b-a3b-abliterated` no Basalt e `basalt/qwen4-35b-a3b-abliterated` no LiteLLM.

O Inkling está disponível pelo ID `inkling-2-mini`, com contexto total de 475.136 tokens e até duas gerações simultâneas. O pack NVFP4-MX8 suporta texto e imagens.

## Configuração do harness

| Campo | Valor |
| --- | --- |
| API | OpenAI-compatible Chat Completions |
| Base URL | `https://basalt.lab.wilgnne.dev/v1` |
| Modelo | `qwen4-35b-a3b` |
| Chave | `BASALT_API_KEY` do projeto Arcane |
| Janela total | 475.136 tokens |
| Reserva inicial de saída | 4.096 tokens |

Para OpenCode 1.19.6, adicione ao campo `provider` do seu `opencode.json`:

```json
{
  "basalt": {
    "npm": "@ai-sdk/openai-compatible",
    "name": "Basalt",
    "options": {
      "baseURL": "https://basalt.lab.wilgnne.dev/v1",
      "apiKey": "{env:BASALT_API_KEY}",
      "timeout": 900000
    },
    "models": {
      "qwen4-35b-a3b": {
        "name": "Qwen4 35B A3B",
        "limit": { "context": 475136, "output": 4096 },
        "tool_call": true
      }
    }
  }
}
```

Selecione `basalt/qwen4-35b-a3b`. No Pi, use o adaptador `openai-completions` com a mesma URL, chave, ID e limites. A primeira geração depois de um período ocioso pode levar minutos por causa da leitura dos pesos. Conte a saída e as definições das ferramentas no orçamento de contexto.

O Basalt aceita imagens no conteúdo de mensagens via Chat Completions. O codificador de visão dinâmico usa a GPU quando recebe uma imagem.
