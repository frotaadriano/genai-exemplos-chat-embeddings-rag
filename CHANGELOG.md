# Changelog

Todas as mudanças relevantes desta pasta são documentadas aqui.
Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).

## [0.4.0] - 2026-04-16

### ✨ Adicionado

- ✅ **Fase 3: RAG Local — Busca Semântica + Geração com Contexto**
  - Base de conhecimento editável com 6 documentos de exemplo (IA, embeddings, RAG, Python, temperatura)
  - Botão "Indexar Documentos" — gera embeddings e salva em `embeddings_store.json`
  - Botão "Restaurar exemplos" — recarrega documentos padrão
  - Seletor de modelo para a resposta RAG (funciona com GPT-5.2, Grok-3, Llama-4)
  - Status visual: base indexada (verde) / não indexada (amarelo)
  - **Visualização didática em 3 passos**:
    - Passo 1: Top 3 documentos encontrados com score de similaridade
    - Passo 2: Prompt completo enviado ao modelo (system + contexto + pergunta)
    - Passo 3: Resposta gerada pelo modelo
  - Endpoint `GET /api/rag/defaults` — retorna documentos de exemplo
  - Endpoint `GET /api/rag/status` — verifica se base está indexada
  - Endpoint `POST /api/rag/index` — gera embeddings e salva em JSON
  - Endpoint `POST /api/rag/query` — fluxo RAG completo (embed query → busca → gera resposta)
  - CSS: estilos para status, steps, hits, prompt box
  - JS: funções `loadRagDefaults()`, `addRagDoc()`, `indexDocs()`, `ragQuery()`, `checkRagIndex()`, `escapeHtml()`
  - Constante `DEFAULT_DOCUMENTS` com textos didáticos
  - Constante `EMBEDDINGS_FILE` apontando para `embeddings_store.json`
  - Arquivo: `app.py`

## [0.3.0] - 2026-04-16

### ✨ Adicionado

- ✅ **Fase 2: Embeddings — Comparador de Similaridade Semântica**
  - Interface para digitar 2 a 5 textos e comparar embeddings
  - Botão "Carregar exemplo" com 4 frases pré-definidas (IA, gato, Python)
  - Endpoint `POST /api/embeddings` — gera embeddings via `text-embedding-3-large`
  - Cálculo de **similaridade cosseno** entre todos os pares (sem dependência externa)
  - **Matriz de similaridade NxN** com cores indicando proximidade semântica
  - **Cards de detalhes** mostrando as primeiras 8 dimensões de cada vetor
  - Metadados: modelo usado, total de tokens consumidos
  - Função utilitária `cosine_similarity()` implementada com `math.sqrt`
  - Função `get_embedding_client()` separada (usa endpoint nativo Azure OpenAI)
  - CSS: estilos para matriz, cards, botões secundários, inputs de texto
  - JS: funções `addEmbRow()`, `removeEmbRow()`, `loadEmbExample()`, `sendEmbeddings()`, `simColor()`
  - Arquivo: `app.py`

## [0.2.2] - 2026-04-16

### 🐛 Corrigido

- ✅ **temperature não suportada no GPT-5.2**: Erro 400 `unsupported_value`
  - GPT-5.2 só aceita `temperature=1` (default)
  - Movido `temperature` de param fixo para `extra_params` por modelo
  - GPT-5.2: `temperature: 1` | Grok-3 e Llama-4: `temperature: 0.7`
  - Nenhum parâmetro de API fica mais hardcoded no base — tudo vem do registro
  - Arquivo: `app.py`

## [0.2.1] - 2026-04-16

### 🐛 Corrigido

- ✅ **max_tokens → max_completion_tokens (GPT-5.2)**: Erro 400 `unsupported_parameter`
  - GPT-5.2 usa `max_completion_tokens`, não `max_tokens`
  - Introduzido campo `extra_params` no `MODEL_REGISTRY`
  - Cada modelo define seus parâmetros específicos de API
  - Params são mesclados dinamicamente via `dict.update()` antes da chamada
  - Extensível: para novos modelos com params diferentes, basta adicionar no `extra_params`
  - Arquivo: `app.py`

## [0.2.0] - 2026-04-16

### 🔧 Modificado

- ✅ **Suporte a múltiplos provedores/modelos**: Reestruturado sistema de clientes
  - `MODEL_REGISTRY` mapeia cada modelo ao seu endpoint, chave e deployment
  - Suporte a 2 tipos de cliente: `AzureOpenAI` (nativo) e `OpenAI` (compatível)
  - GPT-5.2 via endpoint nativo Azure OpenAI (`.openai.azure.com`)
  - Grok-3 via Azure AI Services (`.services.ai.azure.com/openai/v1/`)
  - Llama-4 Maverick via Azure AI Services
  - Seletor de modelo na UI agora mostra os 3 modelos reais
  - `get_client(model_id)` cria o cliente correto para cada provedor
  - Log de inicialização mostra status de config de cada modelo
  - Arquivo: `app.py`

- ✅ **.env.example**: Atualizado com variáveis dos 3 provedores
  - `AZURE_OPENAI_*` para GPT-5.2
  - `AZURE_GROK_*` para Grok-3
  - `AZURE_LLAMA_*` para Llama-4
  - Arquivo: `.env.example`

### 🐛 Corrigido

- ✅ **DeploymentNotFound (404)**: Erro ocorria porque o app usava um único endpoint
  para todos os modelos. Agora cada modelo tem seu próprio endpoint e cliente.
  - Causa raiz: `model-router` não existia como deployment no recurso
  - Correção: substituído por `MODEL_REGISTRY` com configs individuais

## [0.1.0] - 2026-04-15

### ✨ Adicionado

- ✅ **app.py**: Aplicação Flask com HTML embutido e endpoint de chat
  - Servidor local com porta customizável via `APP_PORT`
  - HTML/CSS/JS embutido no backend (sem arquivos estáticos separados)
  - Interface com abas: Chat, Embeddings (Fase 2), RAG (Fase 3)
  - Seletor de modelo na interface (extensível)
  - System prompt editável pelo usuário
  - Endpoint `GET /api/models` — lista modelos disponíveis
  - Endpoint `POST /api/chat` — chat completion com Azure OpenAI
  - Exibição de metadados: modelo usado, tokens consumidos
  - Atalho Ctrl+Enter para enviar mensagem
  - Validação de variáveis de ambiente antes da chamada
  - Tratamento de erros com feedback visual
  - Arquivo: `app.py`

- ✅ **.env.example**: Template de variáveis de ambiente
  - `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`
  - `AZURE_OPENAI_API_VERSION`, `AZURE_OPENAI_CHAT_DEPLOYMENT`
  - `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`, `APP_PORT`
  - Arquivo: `.env.example`

- ✅ **requirements.txt**: Dependências mínimas
  - `flask>=3.0`, `openai>=1.0`, `python-dotenv>=1.0`
  - Arquivo: `requirements.txt`

- ✅ **README.md**: Documentação completa da pasta
  - Visão geral, objetivo, estrutura, configuração, execução
  - Exemplos de uso, limitações, próximos passos
  - Arquivo: `README.md`

- ✅ **CHANGELOG.md**: Este arquivo de histórico
  - Arquivo: `CHANGELOG.md`
