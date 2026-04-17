# Workshop: Azure OpenAI — Testing Models

Mini aplicação didática para demonstrar Chat, Embeddings e RAG local em workshop.

## O que a App Faz

| Aba | Funcionalidade |
|-----|---------------|
| **Chat** | Conversa com 3 modelos (GPT-5.2, Grok-3, Llama-4) com system prompt editável |
| **Embeddings** | Compara similaridade semântica entre 2-5 textos com matriz visual colorida |
| **RAG Local** | Indexa documentos em JSON, busca por similaridade e gera resposta com contexto visível |

## Quick Start

```bash
cd "01-testing models"
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux/Mac
pip install -r requirements.txt
copy .env.example .env         # Edite com suas credenciais
python app.py
```

Acesse: **http://localhost:5000**

## Configuração

Copie `.env.example` para `.env` e preencha:

### Azure OpenAI (GPT-5.2)

| Variável | Descrição |
|----------|-----------|
| `AZURE_OPENAI_ENDPOINT` | `https://seu-recurso.openai.azure.com/` |
| `AZURE_OPENAI_API_KEY` | Chave de acesso |
| `AZURE_OPENAI_CHAT_DEPLOYMENT` | Nome do deployment (ex: `gpt-5.2-chat`) |

### Azure AI Services (Grok-3)

| Variável | Descrição |
|----------|-----------|
| `AZURE_GROK_ENDPOINT` | `https://seu-recurso.services.ai.azure.com/openai/v1/` |
| `AZURE_GROK_API_KEY` | Chave de acesso |
| `AZURE_GROK_DEPLOYMENT` | `grok-3` |

### Azure AI Services (Llama-4)

| Variável | Descrição |
|----------|-----------|
| `AZURE_LLAMA_ENDPOINT` | `https://seu-recurso.services.ai.azure.com/openai/v1/` |
| `AZURE_LLAMA_API_KEY` | Chave de acesso |
| `AZURE_LLAMA_DEPLOYMENT` | `Llama-4-Maverick-17B-128E-Instruct-FP8` |

### Embeddings

| Variável | Descrição |
|----------|-----------|
| `AZURE_OPENAI_EMBEDDING_DEPLOYMENT` | `text-embedding-3-large` |

## Modelos Suportados

| Modelo | Provedor | Tipo de Endpoint |
|--------|----------|-----------------|
| GPT-5.2 | Azure OpenAI (nativo) | `AzureOpenAI` |
| Grok-3 | Azure AI Services | `OpenAI` (compatible) |
| Llama-4 Maverick | Azure AI Services | `OpenAI` (compatible) |

Cada modelo tem parâmetros específicos (`extra_params` no `MODEL_REGISTRY`):
- **GPT-5.2**: `max_completion_tokens`, `temperature: 1`
- **Grok-3 / Llama-4**: `max_tokens`, `temperature: 0.7`

Para adicionar novos modelos, edite o `MODEL_REGISTRY` em `app.py`.

## Funcionalidades

### Chat
- Seletor de modelo (3 opções)
- System prompt editável
- Metadados: modelo usado, tokens consumidos
- Atalho `Ctrl+Enter`

### Embeddings
- 2 a 5 textos para comparar
- Exemplos pré-carregados (1 clique)
- Matriz de similaridade cosseno com cores
- Cards com preview do vetor (8 primeiras dimensões)

### RAG Local
- Base de 6 documentos editáveis sobre IA
- Botão para indexar (gera `embeddings_store.json`)
- Visualização do fluxo em 3 passos:
  1. **Documentos encontrados** — top 3 com score
  2. **Prompt montado** — system prompt + contexto real
  3. **Resposta gerada** — pelo modelo selecionado

## Estrutura

```
01-testing models/
├── app.py                  # Tudo em 1 arquivo (Flask + HTML + JS + CSS)
├── .env.example            # Template de credenciais
├── .env                    # Suas credenciais (não versionado)
├── requirements.txt        # flask, openai, python-dotenv
├── embeddings_store.json   # Vetores salvos pelo RAG (gerado em runtime)
├── README.md               # Este arquivo
└── CHANGELOG.md            # Histórico de mudanças
```

## Limitações

- Aplicação didática, **não é para produção**
- Sem autenticação ou histórico de conversa
- Sem streaming de resposta
- Dependente de conectividade com Azure

## Próximos Passos

- [ ] Histórico de conversa na sessão
- [ ] Streaming de resposta
- [ ] Mais modelos no seletor

## Validação Local

1. Execute `python app.py`
2. Abra http://localhost:5000
3. **Chat**: selecione GPT-5.2, digite uma pergunta, verifique resposta + tokens
4. **Embeddings**: clique em "Carregar exemplo", gere embeddings, veja a matriz de similaridade
5. **RAG**: clique em "Indexar Documentos", faça uma pergunta como "O que é RAG?", veja os 3 passos
