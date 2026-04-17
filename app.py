"""
Workshop: Fundamentos de IA com Azure OpenAI
=============================================
Mini aplicação didática para demonstrar Chat, Embeddings e RAG local.

Fase 1: Chat com Azure OpenAI (atual)
Fase 2: Embeddings (em breve)
Fase 3: RAG Local (em breve)

Uso:
  1. Copie .env.example para .env e configure suas credenciais
  2. pip install -r requirements.txt
  3. python app.py
  4. Acesse http://localhost:5000
"""

import os
import json
import math
from flask import Flask, request, jsonify
from openai import AzureOpenAI, OpenAI
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

app = Flask(__name__)


# ============================================================
# CONFIGURAÇÃO
# ============================================================

AZURE_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")
EMBEDDING_DEPLOYMENT = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-large")
APP_PORT = int(os.getenv("APP_PORT", "5000"))

# Caminho do arquivo JSON de embeddings (RAG local)
EMBEDDINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "embeddings_store.json")

# Documentos de exemplo para RAG (base de conhecimento didatica)
DEFAULT_DOCUMENTS = [
    "Azure OpenAI Service permite que desenvolvedores integrem modelos de IA da OpenAI em suas aplicacoes usando a infraestrutura segura do Azure. Ele oferece acesso a modelos como GPT-4, GPT-3.5 e DALL-E.",
    "Embeddings sao representacoes numericas de textos em formato de vetor. Textos com significados semelhantes produzem vetores proximos no espaco vetorial. Sao usados para busca semantica, recomendacao e classificacao.",
    "RAG (Retrieval-Augmented Generation) e uma tecnica que combina busca de informacoes relevantes com geracao de texto por IA. Primeiro, documentos relevantes sao recuperados por similaridade. Depois, sao usados como contexto para o modelo gerar uma resposta mais precisa.",
    "Python e uma linguagem de programacao de alto nivel, muito utilizada em ciencia de dados, automacao e desenvolvimento web. Possui bibliotecas como Flask, FastAPI, pandas e scikit-learn.",
    "O modelo text-embedding-3-large da OpenAI gera vetores de alta dimensionalidade para representar textos. Ele e otimizado para tarefas de busca semantica e pode ser usado via Azure OpenAI Service.",
    "Temperatura e um parametro que controla a aleatoriedade das respostas do modelo. Temperatura 0 gera respostas mais deterministicas. Temperatura 1 gera respostas mais criativas e variadas.",
]

# ============================================================
# REGISTRO DE MODELOS
# Cada modelo tem: endpoint, chave, deployment e tipo de cliente.
# "azure" = AzureOpenAI (endpoint nativo .openai.azure.com)
# "openai_compat" = OpenAI (endpoint compativel .services.ai.azure.com)
# ============================================================

MODEL_REGISTRY = {
    "gpt-5.2": {
        "name": "GPT-5.2 (Azure OpenAI)",
        "client_type": "azure",
        "endpoint": os.getenv("AZURE_OPENAI_ENDPOINT", ""),
        "api_key": os.getenv("AZURE_OPENAI_API_KEY", ""),
        "deployment": os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-5.2-chat"),
        # Params especificos deste modelo (mesclados na chamada)
        "extra_params": {"max_completion_tokens": 500, "temperature": 1},
    },
    "grok-3": {
        "name": "Grok-3 (Azure AI Services)",
        "client_type": "openai_compat",
        "endpoint": os.getenv("AZURE_GROK_ENDPOINT", ""),
        "api_key": os.getenv("AZURE_GROK_API_KEY", ""),
        "deployment": os.getenv("AZURE_GROK_DEPLOYMENT", "grok-3"),
        "extra_params": {"max_tokens": 500, "temperature": 0.7},
    },
    "llama-4": {
        "name": "Llama-4 Maverick (Azure AI Services)",
        "client_type": "openai_compat",
        "endpoint": os.getenv("AZURE_LLAMA_ENDPOINT", ""),
        "api_key": os.getenv("AZURE_LLAMA_API_KEY", ""),
        "deployment": os.getenv("AZURE_LLAMA_DEPLOYMENT", "Llama-4-Maverick-17B-128E-Instruct-FP8"),
        "extra_params": {"max_tokens": 500, "temperature": 0.7},
    },
}

# Lista para a interface (gerada a partir do registro)
MODELS = [
    {"id": mid, "name": cfg["name"], "type": "chat"}
    for mid, cfg in MODEL_REGISTRY.items()
]


def get_client(model_id):
    """
    Cria o cliente correto para cada modelo.
    - azure: usa AzureOpenAI (endpoint nativo)
    - openai_compat: usa OpenAI (endpoint compativel)
    """
    cfg = MODEL_REGISTRY.get(model_id)
    if not cfg:
        raise ValueError(f"Modelo '{model_id}' nao encontrado no registro.")

    if not cfg["endpoint"] or not cfg["api_key"]:
        raise ValueError(
            f"Configure endpoint e api_key para '{model_id}' no .env"
        )

    if cfg["client_type"] == "azure":
        return AzureOpenAI(
            azure_endpoint=cfg["endpoint"],
            api_key=cfg["api_key"],
            api_version=AZURE_API_VERSION,
        )
    else:
        # OpenAI-compatible endpoint (Azure AI Services)
        return OpenAI(
            base_url=cfg["endpoint"],
            api_key=cfg["api_key"],
        )


# ============================================================
# HTML EMBUTIDO
# ============================================================

HTML_PAGE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Workshop - Azure OpenAI</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #f0f2f5;
            color: #1a1a1a;
            min-height: 100vh;
        }

        /* Header */
        header {
            background: linear-gradient(135deg, #0078D4, #00BCF2);
            color: white;
            padding: 28px 24px;
            text-align: center;
        }
        header h1 { font-size: 1.5rem; font-weight: 600; }
        header p { font-size: 0.9rem; opacity: 0.85; margin-top: 6px; }

        /* Layout */
        main {
            max-width: 820px;
            margin: 24px auto;
            padding: 0 16px;
        }

        /* Tabs */
        .tabs {
            display: flex;
            gap: 4px;
        }
        .tab {
            padding: 10px 20px;
            border: none;
            background: #dde1e6;
            cursor: pointer;
            border-radius: 8px 8px 0 0;
            font-size: 0.9rem;
            font-family: inherit;
            transition: background 0.2s;
        }
        .tab:hover { background: #c6cbd1; }
        .tab.active {
            background: white;
            font-weight: 600;
            cursor: default;
        }

        /* Tab content */
        .tab-content {
            display: none;
            background: white;
            padding: 24px;
            border-radius: 0 8px 8px 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }
        .tab-content.active { display: block; }

        /* Config row */
        .config-row {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 16px;
            flex-wrap: wrap;
        }
        .config-row label {
            font-weight: 600;
            font-size: 0.85rem;
            color: #555;
        }
        .config-row select {
            padding: 8px 12px;
            border: 1px solid #d0d0d0;
            border-radius: 6px;
            font-size: 0.9rem;
            font-family: inherit;
            background: white;
        }

        /* System prompt */
        .system-prompt-section {
            margin-bottom: 16px;
        }
        .system-prompt-section summary {
            cursor: pointer;
            font-size: 0.85rem;
            color: #555;
            font-weight: 600;
            margin-bottom: 6px;
        }

        /* Text inputs */
        textarea {
            width: 100%;
            min-height: 80px;
            padding: 12px;
            border: 1px solid #d0d0d0;
            border-radius: 8px;
            font-family: inherit;
            font-size: 0.9rem;
            resize: vertical;
            line-height: 1.5;
        }
        textarea:focus {
            outline: none;
            border-color: #0078D4;
            box-shadow: 0 0 0 2px rgba(0,120,212,0.15);
        }
        textarea.system-textarea {
            min-height: 50px;
            font-size: 0.85rem;
            background: #fafafa;
        }

        /* Buttons */
        .btn-row {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-top: 12px;
        }
        .btn-primary {
            background: #0078D4;
            color: white;
            border: none;
            padding: 10px 28px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.9rem;
            font-family: inherit;
            font-weight: 600;
            transition: background 0.2s;
        }
        .btn-primary:hover { background: #106EBE; }
        .btn-primary:disabled { background: #b0b0b0; cursor: not-allowed; }
        .hint { font-size: 0.8rem; color: #888; }

        /* Response */
        .response-area {
            margin-top: 20px;
            padding: 16px;
            background: #f8f9fa;
            border-radius: 8px;
            border: 1px solid #e0e0e0;
            white-space: pre-wrap;
            font-size: 0.9rem;
            line-height: 1.7;
            display: none;
            word-wrap: break-word;
        }
        .response-area.visible { display: block; }
        .response-area .meta {
            margin-top: 12px;
            padding-top: 10px;
            border-top: 1px solid #e0e0e0;
            font-size: 0.8rem;
            color: #666;
        }
        .loading { color: #0078D4; font-style: italic; }
        .error { color: #D83B01; }

        /* Coming soon */
        .coming-soon {
            text-align: center;
            padding: 48px 24px;
            color: #aaa;
        }
        .coming-soon .icon { font-size: 2rem; margin-bottom: 12px; }
        .coming-soon .title { font-size: 1.1rem; font-weight: 600; margin-bottom: 4px; }
        .coming-soon .desc { font-size: 0.9rem; }

        /* ---- Embeddings ---- */
        .emb-texts {
            display: flex;
            flex-direction: column;
            gap: 8px;
            margin-bottom: 12px;
        }
        .emb-row {
            display: flex;
            gap: 8px;
            align-items: center;
        }
        .emb-row input {
            flex: 1;
            padding: 8px 12px;
            border: 1px solid #d0d0d0;
            border-radius: 6px;
            font-family: inherit;
            font-size: 0.9rem;
        }
        .emb-row input:focus {
            outline: none;
            border-color: #0078D4;
            box-shadow: 0 0 0 2px rgba(0,120,212,0.15);
        }
        .emb-row .remove-btn {
            background: none;
            border: none;
            color: #D83B01;
            cursor: pointer;
            font-size: 1.2rem;
            padding: 4px 8px;
            border-radius: 4px;
        }
        .emb-row .remove-btn:hover { background: #fde7e1; }
        .btn-secondary {
            background: none;
            border: 1px solid #0078D4;
            color: #0078D4;
            padding: 6px 16px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.85rem;
            font-family: inherit;
            transition: background 0.2s;
        }
        .btn-secondary:hover { background: #e8f4fd; }
        .btn-link {
            background: none;
            border: none;
            color: #0078D4;
            cursor: pointer;
            font-size: 0.85rem;
            text-decoration: underline;
            font-family: inherit;
            padding: 0;
        }
        .emb-actions {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 16px;
            flex-wrap: wrap;
        }

        /* Similarity matrix */
        .sim-matrix {
            overflow-x: auto;
            margin-top: 16px;
        }
        .sim-matrix table {
            border-collapse: collapse;
            width: 100%;
            font-size: 0.85rem;
        }
        .sim-matrix th, .sim-matrix td {
            border: 1px solid #e0e0e0;
            padding: 8px 10px;
            text-align: center;
        }
        .sim-matrix th {
            background: #f0f2f5;
            font-weight: 600;
            max-width: 140px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }

        /* Embedding detail cards */
        .emb-cards {
            display: flex;
            flex-direction: column;
            gap: 10px;
            margin-top: 16px;
        }
        .emb-card {
            background: #f8f9fa;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 12px;
        }
        .emb-card .card-title {
            font-weight: 600;
            font-size: 0.85rem;
            color: #333;
            margin-bottom: 4px;
        }
        .emb-card .card-vector {
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 0.75rem;
            color: #666;
            word-break: break-all;
            line-height: 1.4;
        }
        .emb-card .card-meta {
            font-size: 0.78rem;
            color: #888;
            margin-top: 4px;
        }

        /* ---- RAG Local ---- */
        .rag-section {
            margin-bottom: 18px;
        }
        .rag-section h4 {
            font-size: 0.95rem;
            margin-bottom: 8px;
            color: #333;
        }
        .rag-docs {
            display: flex;
            flex-direction: column;
            gap: 6px;
            margin-bottom: 12px;
        }
        .rag-doc {
            display: flex;
            gap: 8px;
            align-items: flex-start;
        }
        .rag-doc textarea {
            flex: 1;
            min-height: 44px;
            font-size: 0.85rem;
            padding: 8px 10px;
        }
        .rag-doc .remove-btn {
            margin-top: 8px;
        }
        .rag-status {
            padding: 8px 14px;
            border-radius: 6px;
            font-size: 0.85rem;
            margin-bottom: 12px;
        }
        .rag-status.indexed {
            background: #e6f4ea;
            color: #1e7e34;
            border: 1px solid #c3e6cb;
        }
        .rag-status.not-indexed {
            background: #fff3cd;
            color: #856404;
            border: 1px solid #ffeeba;
        }
        .rag-step {
            background: #f8f9fa;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 12px;
            margin-bottom: 10px;
        }
        .rag-step .step-title {
            font-weight: 600;
            font-size: 0.85rem;
            color: #0078D4;
            margin-bottom: 6px;
        }
        .rag-step .step-body {
            font-size: 0.85rem;
            line-height: 1.6;
        }
        .rag-hit {
            background: white;
            border: 1px solid #d0d0d0;
            border-radius: 6px;
            padding: 10px;
            margin-bottom: 6px;
        }
        .rag-hit .hit-score {
            font-weight: 600;
            color: #0078D4;
            font-size: 0.82rem;
        }
        .rag-hit .hit-text {
            font-size: 0.85rem;
            color: #444;
            margin-top: 4px;
        }
        .rag-prompt-box {
            background: #fafafa;
            border: 1px solid #e0e0e0;
            border-radius: 6px;
            padding: 10px;
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 0.78rem;
            white-space: pre-wrap;
            max-height: 180px;
            overflow-y: auto;
            color: #555;
        }

        /* Footer */
        footer {
            text-align: center;
            padding: 24px;
            font-size: 0.8rem;
            color: #999;
        }
    </style>
</head>
<body>
    <header>
        <h1>Workshop: Azure OpenAI</h1>
        <p>Demonstracao didatica &mdash; Chat, Embeddings e RAG local</p>
    </header>

    <main>
        <!-- Tabs -->
        <div class="tabs">
            <button class="tab active" onclick="switchTab('chat')">Chat</button>
            <button class="tab" onclick="switchTab('embeddings')">Embeddings</button>
            <button class="tab" onclick="switchTab('rag')">RAG Local</button>
        </div>

        <!-- ====== TAB: Chat ====== -->
        <div id="tab-chat" class="tab-content active">
            <div class="config-row">
                <label for="model-select">Modelo:</label>
                <select id="model-select"></select>
            </div>

            <details class="system-prompt-section">
                <summary>System Prompt (clique para editar)</summary>
                <textarea id="system-prompt" class="system-textarea">Voce e um assistente util e objetivo.</textarea>
            </details>

            <textarea id="chat-input" placeholder="Digite sua pergunta aqui..."></textarea>

            <div class="btn-row">
                <button class="btn-primary" id="btn-chat" onclick="sendChat()">Enviar</button>
                <span class="hint">Ctrl+Enter para enviar</span>
            </div>

            <div id="chat-response" class="response-area"></div>
        </div>

        <!-- ====== TAB: Embeddings (Fase 2) ====== -->
        <div id="tab-embeddings" class="tab-content">
            <p style="font-size:0.85rem;color:#555;margin-bottom:14px;">
                Digite 2 a 5 textos e compare a <strong>similaridade semantica</strong> entre eles.
                Embeddings sao vetores numericos que representam o significado do texto.
            </p>

            <div class="emb-texts" id="emb-texts">
                <div class="emb-row">
                    <input type="text" placeholder="Texto 1" value="">
                    <button class="remove-btn" onclick="removeEmbRow(this)" title="Remover">&times;</button>
                </div>
                <div class="emb-row">
                    <input type="text" placeholder="Texto 2" value="">
                    <button class="remove-btn" onclick="removeEmbRow(this)" title="Remover">&times;</button>
                </div>
            </div>

            <div class="emb-actions">
                <button class="btn-secondary" onclick="addEmbRow()">+ Adicionar texto</button>
                <button class="btn-link" onclick="loadEmbExample()">Carregar exemplo</button>
            </div>

            <div class="btn-row">
                <button class="btn-primary" id="btn-emb" onclick="sendEmbeddings()">Gerar Embeddings</button>
                <span class="hint">Compara similaridade entre os textos</span>
            </div>

            <div id="emb-response" class="response-area"></div>
        </div>

        <!-- ====== TAB: RAG Local (Fase 3) ====== -->
        <div id="tab-rag" class="tab-content">
            <p style="font-size:0.85rem;color:#555;margin-bottom:14px;">
                <strong>RAG</strong> (Retrieval-Augmented Generation): busca documentos relevantes por similaridade
                semantica e usa como contexto para o modelo gerar uma resposta.
            </p>

            <!-- Status da indexacao -->
            <div id="rag-status" class="rag-status not-indexed">
                Base nao indexada. Clique em "Indexar Documentos" para comecar.
            </div>

            <!-- Documentos da base -->
            <div class="rag-section">
                <h4>Base de Conhecimento</h4>
                <div class="rag-docs" id="rag-docs"></div>
                <div class="emb-actions">
                    <button class="btn-secondary" onclick="addRagDoc()">+ Adicionar documento</button>
                    <button class="btn-link" onclick="loadRagDefaults()">Restaurar exemplos</button>
                </div>
                <div class="btn-row" style="margin-bottom:18px">
                    <button class="btn-primary" id="btn-index" onclick="indexDocs()">Indexar Documentos</button>
                    <span class="hint">Gera embeddings e salva em JSON local</span>
                </div>
            </div>

            <!-- Pergunta RAG -->
            <div class="rag-section">
                <h4>Pergunta</h4>
                <div class="config-row">
                    <label for="rag-model-select">Modelo para resposta:</label>
                    <select id="rag-model-select"></select>
                </div>
                <textarea id="rag-question" placeholder="Digite sua pergunta sobre os documentos acima..."
                    style="min-height:60px"></textarea>
                <div class="btn-row">
                    <button class="btn-primary" id="btn-rag" onclick="ragQuery()">Buscar e Responder</button>
                    <span class="hint">Busca semantica + geracao de resposta</span>
                </div>
            </div>

            <div id="rag-response" class="response-area"></div>
        </div>
    </main>

    <footer>
        Workshop Fundamentos de IA &mdash; Azure OpenAI
    </footer>

    <script>
        // ---- Carrega modelos disponiveis ----
        async function loadModels() {
            try {
                const res = await fetch('/api/models');
                const models = await res.json();
                const select = document.getElementById('model-select');
                models.forEach(m => {
                    const opt = document.createElement('option');
                    opt.value = m.id;
                    opt.textContent = m.name;
                    select.appendChild(opt);
                });
            } catch (e) {
                console.error('Erro ao carregar modelos:', e);
            }
        }

        // ---- Troca de abas ----
        function switchTab(tabName) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
            // Ativa a aba clicada
            const tabs = document.querySelectorAll('.tab');
            const tabMap = {'chat': 0, 'embeddings': 1, 'rag': 2};
            tabs[tabMap[tabName]].classList.add('active');
            document.getElementById('tab-' + tabName).classList.add('active');
        }

        // ---- Enviar mensagem para o chat ----
        async function sendChat() {
            const input = document.getElementById('chat-input');
            const systemPrompt = document.getElementById('system-prompt');
            const responseArea = document.getElementById('chat-response');
            const btn = document.getElementById('btn-chat');
            const model = document.getElementById('model-select').value;
            const message = input.value.trim();

            if (!message) return;

            // Estado de loading
            btn.disabled = true;
            responseArea.className = 'response-area visible loading';
            responseArea.innerHTML = 'Enviando para Azure OpenAI...';

            try {
                const res = await fetch('/api/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        message: message,
                        model: model,
                        system_prompt: systemPrompt.value.trim()
                    })
                });
                const data = await res.json();

                if (data.error) {
                    responseArea.className = 'response-area visible error';
                    responseArea.textContent = 'Erro: ' + data.error;
                } else {
                    responseArea.className = 'response-area visible';
                    responseArea.textContent = data.response;
                    // Metadata
                    const meta = document.createElement('div');
                    meta.className = 'meta';
                    meta.textContent = 'Modelo: ' + data.model_used
                        + ' | Tokens: ' + data.usage.total_tokens
                        + ' (prompt: ' + data.usage.prompt_tokens
                        + ', resposta: ' + data.usage.completion_tokens + ')';
                    responseArea.appendChild(meta);
                }
            } catch (e) {
                responseArea.className = 'response-area visible error';
                responseArea.textContent = 'Erro de conexao: ' + e.message;
            } finally {
                btn.disabled = false;
            }
        }

        // ---- Atalho Ctrl+Enter ----
        document.getElementById('chat-input').addEventListener('keydown', function(e) {
            if (e.ctrlKey && e.key === 'Enter') {
                e.preventDefault();
                sendChat();
            }
        });

        // ---- Init ----
        loadModels();
        loadRagModels();
        loadRagDefaults();
        checkRagIndex();

        // ============ EMBEDDINGS (Fase 2) ============

        function addEmbRow() {
            const container = document.getElementById('emb-texts');
            if (container.children.length >= 5) return;
            const idx = container.children.length + 1;
            const row = document.createElement('div');
            row.className = 'emb-row';
            row.innerHTML = '<input type="text" placeholder="Texto ' + idx + '">' +
                '<button class="remove-btn" onclick="removeEmbRow(this)" title="Remover">&times;</button>';
            container.appendChild(row);
        }

        function removeEmbRow(btn) {
            const container = document.getElementById('emb-texts');
            if (container.children.length <= 2) return; // minimo 2
            btn.parentElement.remove();
        }

        function loadEmbExample() {
            const examples = [
                'Inteligencia artificial melhora a produtividade das empresas',
                'Machine learning aumenta a eficiencia nos negocios',
                'O gato dormiu no sofa a tarde inteira',
                'Python e uma linguagem de programacao popular',
            ];
            const container = document.getElementById('emb-texts');
            container.innerHTML = '';
            examples.forEach((txt, i) => {
                const row = document.createElement('div');
                row.className = 'emb-row';
                row.innerHTML = '<input type="text" placeholder="Texto ' + (i+1) + '" value="' + txt + '">' +
                    '<button class="remove-btn" onclick="removeEmbRow(this)" title="Remover">&times;</button>';
                container.appendChild(row);
            });
        }

        // Cor de fundo baseada no score de similaridade
        function simColor(score) {
            if (score >= 0.99) return '#e6f4ea';   // verde claro (identico)
            const r = Math.round(255 - score * 120);
            const g = Math.round(255 - score * 40);
            const b = 255;
            return 'rgb(' + r + ',' + g + ',' + b + ')';
        }

        async function sendEmbeddings() {
            const inputs = document.querySelectorAll('#emb-texts input');
            const texts = Array.from(inputs).map(i => i.value.trim()).filter(t => t);
            const responseArea = document.getElementById('emb-response');
            const btn = document.getElementById('btn-emb');

            if (texts.length < 2) {
                responseArea.className = 'response-area visible error';
                responseArea.textContent = 'Digite pelo menos 2 textos para comparar.';
                return;
            }

            btn.disabled = true;
            responseArea.className = 'response-area visible loading';
            responseArea.textContent = 'Gerando embeddings...';

            try {
                const res = await fetch('/api/embeddings', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ texts: texts })
                });
                const data = await res.json();

                if (data.error) {
                    responseArea.className = 'response-area visible error';
                    responseArea.textContent = 'Erro: ' + data.error;
                    return;
                }

                // Monta HTML de resultado
                let html = '';

                // 1) Matriz de similaridade
                const sim = data.similarity_matrix;
                const labels = texts.map((t, i) => t.length > 25 ? t.substring(0,22) + '...' : t);
                html += '<h4 style="margin:0 0 8px">Matriz de Similaridade (cosseno)</h4>';
                html += '<div class="sim-matrix"><table>';
                html += '<tr><th></th>' + labels.map(l => '<th title="' + l + '">' + l + '</th>').join('') + '</tr>';
                for (let i = 0; i < sim.length; i++) {
                    html += '<tr><th title="' + labels[i] + '">' + labels[i] + '</th>';
                    for (let j = 0; j < sim[i].length; j++) {
                        const val = sim[i][j].toFixed(4);
                        html += '<td style="background:' + simColor(sim[i][j]) + '">' + val + '</td>';
                    }
                    html += '</tr>';
                }
                html += '</table></div>';

                // 2) Cards com detalhes de cada embedding
                html += '<h4 style="margin:16px 0 8px">Detalhes dos Vetores</h4>';
                html += '<div class="emb-cards">';
                data.embeddings.forEach((emb, i) => {
                    const preview = emb.vector_preview.map(v => v.toFixed(6)).join(', ');
                    html += '<div class="emb-card">';
                    html += '<div class="card-title">"' + texts[i] + '"</div>';
                    html += '<div class="card-vector">[' + preview + ', ...]</div>';
                    html += '<div class="card-meta">Dimensoes: ' + emb.dimensions + '</div>';
                    html += '</div>';
                });
                html += '</div>';

                // 3) Metadata
                html += '<div class="meta">Modelo: ' + data.model_used
                    + ' | Tokens: ' + data.usage.total_tokens + '</div>';

                responseArea.className = 'response-area visible';
                responseArea.innerHTML = html;
            } catch (e) {
                responseArea.className = 'response-area visible error';
                responseArea.textContent = 'Erro de conexao: ' + e.message;
            } finally {
                btn.disabled = false;
            }
        }

        // ============ RAG LOCAL (Fase 3) ============

        async function loadRagModels() {
            try {
                const res = await fetch('/api/models');
                const models = await res.json();
                const select = document.getElementById('rag-model-select');
                models.forEach(m => {
                    const opt = document.createElement('option');
                    opt.value = m.id;
                    opt.textContent = m.name;
                    select.appendChild(opt);
                });
            } catch (e) { console.error(e); }
        }

        function loadRagDefaults() {
            fetch('/api/rag/defaults').then(r => r.json()).then(docs => {
                const container = document.getElementById('rag-docs');
                container.innerHTML = '';
                docs.forEach((txt, i) => addRagDocWithText(txt));
            });
        }

        function addRagDoc() {
            addRagDocWithText('');
        }

        function addRagDocWithText(text) {
            const container = document.getElementById('rag-docs');
            const row = document.createElement('div');
            row.className = 'rag-doc';
            const ta = document.createElement('textarea');
            ta.value = text;
            ta.placeholder = 'Documento ' + (container.children.length + 1);
            const btn = document.createElement('button');
            btn.className = 'remove-btn';
            btn.innerHTML = '&times;';
            btn.title = 'Remover';
            btn.onclick = function() {
                if (container.children.length <= 1) return;
                row.remove();
            };
            row.appendChild(ta);
            row.appendChild(btn);
            container.appendChild(row);
        }

        function removeRagDoc(btn) {
            const container = document.getElementById('rag-docs');
            if (container.children.length <= 1) return;
            btn.parentElement.remove();
        }

        async function checkRagIndex() {
            try {
                const res = await fetch('/api/rag/status');
                const data = await res.json();
                const el = document.getElementById('rag-status');
                if (data.indexed) {
                    el.className = 'rag-status indexed';
                    el.textContent = 'Base indexada: ' + data.doc_count + ' documentos (' + data.dimensions + ' dimensoes por vetor)';
                } else {
                    el.className = 'rag-status not-indexed';
                    el.textContent = 'Base nao indexada. Clique em "Indexar Documentos" para comecar.';
                }
            } catch (e) { console.error(e); }
        }

        async function indexDocs() {
            const textareas = document.querySelectorAll('#rag-docs textarea');
            const docs = Array.from(textareas).map(t => t.value.trim()).filter(t => t);
            const btn = document.getElementById('btn-index');
            const status = document.getElementById('rag-status');

            if (docs.length === 0) {
                status.className = 'rag-status not-indexed';
                status.textContent = 'Adicione pelo menos 1 documento.';
                return;
            }

            btn.disabled = true;
            status.className = 'rag-status not-indexed';
            status.textContent = 'Indexando ' + docs.length + ' documentos...';

            try {
                const res = await fetch('/api/rag/index', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ documents: docs })
                });
                const data = await res.json();
                if (data.error) {
                    status.className = 'rag-status not-indexed';
                    status.textContent = 'Erro: ' + data.error;
                } else {
                    status.className = 'rag-status indexed';
                    status.textContent = 'Indexado! ' + data.doc_count + ' documentos (' + data.dimensions + ' dimensoes). Arquivo: embeddings_store.json';
                }
            } catch (e) {
                status.className = 'rag-status not-indexed';
                status.textContent = 'Erro: ' + e.message;
            } finally {
                btn.disabled = false;
            }
        }

        async function ragQuery() {
            const question = document.getElementById('rag-question').value.trim();
            const model = document.getElementById('rag-model-select').value;
            const responseArea = document.getElementById('rag-response');
            const btn = document.getElementById('btn-rag');

            if (!question) return;

            btn.disabled = true;
            responseArea.className = 'response-area visible loading';
            responseArea.textContent = 'Buscando documentos relevantes e gerando resposta...';

            try {
                const res = await fetch('/api/rag/query', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ question: question, model: model })
                });
                const data = await res.json();

                if (data.error) {
                    responseArea.className = 'response-area visible error';
                    responseArea.textContent = 'Erro: ' + data.error;
                    return;
                }

                let html = '';

                // Passo 1: Documentos encontrados
                html += '<div class="rag-step">';
                html += '<div class="step-title">Passo 1 — Documentos Encontrados (top ' + data.retrieved_docs.length + ')</div>';
                html += '<div class="step-body">';
                data.retrieved_docs.forEach((doc, i) => {
                    html += '<div class="rag-hit">';
                    html += '<span class="hit-score">Similaridade: ' + doc.score.toFixed(4) + '</span>';
                    html += '<div class="hit-text">' + doc.text + '</div>';
                    html += '</div>';
                });
                html += '</div></div>';

                // Passo 2: Prompt montado
                html += '<div class="rag-step">';
                html += '<div class="step-title">Passo 2 — Prompt Enviado ao Modelo</div>';
                html += '<div class="rag-prompt-box">' + escapeHtml(data.prompt_sent) + '</div>';
                html += '</div>';

                // Passo 3: Resposta
                html += '<div class="rag-step">';
                html += '<div class="step-title">Passo 3 — Resposta do Modelo</div>';
                html += '<div class="step-body">' + escapeHtml(data.answer) + '</div>';
                html += '</div>';

                // Meta
                html += '<div class="meta">Modelo: ' + data.model_used + '</div>';

                responseArea.className = 'response-area visible';
                responseArea.innerHTML = html;
            } catch (e) {
                responseArea.className = 'response-area visible error';
                responseArea.textContent = 'Erro: ' + e.message;
            } finally {
                btn.disabled = false;
            }
        }

        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
    </script>
</body>
</html>"""


# ============================================================
# ROTAS - API
# ============================================================

@app.route("/")
def index():
    """Serve a pagina principal com HTML embutido."""
    return HTML_PAGE


@app.route("/api/models")
def list_models():
    """Retorna lista de modelos disponiveis para a interface."""
    return jsonify(MODELS)


def cosine_similarity(a, b):
    """Calcula similaridade cosseno entre dois vetores."""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def get_embedding_client():
    """Cliente Azure OpenAI para embeddings (endpoint nativo)."""
    return AzureOpenAI(
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT", ""),
        api_key=os.getenv("AZURE_OPENAI_API_KEY", ""),
        api_version=AZURE_API_VERSION,
    )


@app.route("/api/embeddings", methods=["POST"])
def embeddings():
    """
    Gera embeddings para uma lista de textos e retorna
    a matriz de similaridade cosseno entre eles.

    Body JSON: { "texts": ["texto1", "texto2", ...] }
    """
    data = request.get_json()
    texts = data.get("texts", [])
    texts = [t.strip() for t in texts if t.strip()]

    if len(texts) < 2:
        return jsonify({"error": "Envie pelo menos 2 textos."}), 400
    if len(texts) > 5:
        return jsonify({"error": "Maximo de 5 textos."}), 400

    try:
        client = get_embedding_client()
        response = client.embeddings.create(
            model=EMBEDDING_DEPLOYMENT,
            input=texts,
        )

        vectors = [item.embedding for item in response.data]

        # Matriz de similaridade NxN
        n = len(vectors)
        sim_matrix = []
        for i in range(n):
            row = []
            for j in range(n):
                row.append(round(cosine_similarity(vectors[i], vectors[j]), 6))
            sim_matrix.append(row)

        # Preview: primeiras 8 dimensoes de cada vetor
        emb_details = [
            {
                "vector_preview": v[:8],
                "dimensions": len(v),
            }
            for v in vectors
        ]

        return jsonify({
            "embeddings": emb_details,
            "similarity_matrix": sim_matrix,
            "model_used": response.model or EMBEDDING_DEPLOYMENT,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "total_tokens": response.usage.total_tokens,
            },
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/chat", methods=["POST"])
def chat():
    """
    Endpoint de chat completion com Azure OpenAI.

    Body JSON esperado:
        message (str): Mensagem do usuario
        model (str): ID do modelo/deployment (default: model-router)
        system_prompt (str): Prompt de sistema (opcional)

    Retorna:
        response (str): Resposta do modelo
        model_used (str): Modelo efetivamente usado
        usage (dict): Contagem de tokens
    """
    data = request.get_json()
    message = data.get("message", "").strip()
    model_id = data.get("model", "gpt-5.2")
    system_prompt = data.get("system_prompt", "Voce e um assistente util e objetivo.")

    if not message:
        return jsonify({"error": "Mensagem nao pode ser vazia."}), 400

    cfg = MODEL_REGISTRY.get(model_id)
    if not cfg:
        return jsonify({"error": f"Modelo '{model_id}' nao encontrado."}), 400

    try:
        client = get_client(model_id)

        # Monta params base + params especificos do modelo
        params = {
            "model": cfg["deployment"],
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message},
            ],
        }
        params.update(cfg.get("extra_params", {}))

        response = client.chat.completions.create(**params)
        return jsonify({
            "response": response.choices[0].message.content,
            "model_used": response.model or cfg["deployment"],
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            },
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# ROTAS - RAG LOCAL (Fase 3)
# ============================================================

@app.route("/api/rag/defaults")
def rag_defaults():
    """Retorna documentos de exemplo para a base de conhecimento."""
    return jsonify(DEFAULT_DOCUMENTS)


@app.route("/api/rag/status")
def rag_status():
    """Verifica se o arquivo de embeddings existe e retorna info."""
    if os.path.exists(EMBEDDINGS_FILE):
        with open(EMBEDDINGS_FILE, "r", encoding="utf-8") as f:
            store = json.load(f)
        return jsonify({
            "indexed": True,
            "doc_count": len(store.get("documents", [])),
            "dimensions": len(store["embeddings"][0]) if store.get("embeddings") else 0,
        })
    return jsonify({"indexed": False})


@app.route("/api/rag/index", methods=["POST"])
def rag_index():
    """
    Gera embeddings para os documentos e salva em embeddings_store.json.

    Body JSON: { "documents": ["doc1", "doc2", ...] }
    """
    data = request.get_json()
    documents = data.get("documents", [])
    documents = [d.strip() for d in documents if d.strip()]

    if not documents:
        return jsonify({"error": "Envie pelo menos 1 documento."}), 400

    try:
        client = get_embedding_client()
        response = client.embeddings.create(
            model=EMBEDDING_DEPLOYMENT,
            input=documents,
        )

        vectors = [item.embedding for item in response.data]

        # Salva em JSON local
        store = {
            "documents": documents,
            "embeddings": vectors,
            "model": response.model or EMBEDDING_DEPLOYMENT,
        }
        with open(EMBEDDINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(store, f, ensure_ascii=False)

        return jsonify({
            "doc_count": len(documents),
            "dimensions": len(vectors[0]) if vectors else 0,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/rag/query", methods=["POST"])
def rag_query():
    """
    Fluxo RAG completo:
    1. Gera embedding da pergunta
    2. Busca os top-3 documentos mais similares
    3. Monta prompt com contexto
    4. Envia para o modelo de chat
    5. Retorna tudo (docs, prompt, resposta) para visualizacao didatica

    Body JSON: { "question": "...", "model": "gpt-5.2" }
    """
    data = request.get_json()
    question = data.get("question", "").strip()
    model_id = data.get("model", "gpt-5.2")

    if not question:
        return jsonify({"error": "Digite uma pergunta."}), 400

    if not os.path.exists(EMBEDDINGS_FILE):
        return jsonify({"error": "Base nao indexada. Indexe os documentos primeiro."}), 400

    # Carrega store
    with open(EMBEDDINGS_FILE, "r", encoding="utf-8") as f:
        store = json.load(f)

    documents = store["documents"]
    doc_vectors = store["embeddings"]

    cfg = MODEL_REGISTRY.get(model_id)
    if not cfg:
        return jsonify({"error": f"Modelo '{model_id}' nao encontrado."}), 400

    try:
        # 1. Embedding da pergunta
        emb_client = get_embedding_client()
        q_response = emb_client.embeddings.create(
            model=EMBEDDING_DEPLOYMENT,
            input=[question],
        )
        q_vector = q_response.data[0].embedding

        # 2. Calcula similaridade com todos os docs
        scored = []
        for i, dv in enumerate(doc_vectors):
            score = cosine_similarity(q_vector, dv)
            scored.append({"text": documents[i], "score": round(score, 6), "index": i})

        scored.sort(key=lambda x: x["score"], reverse=True)
        top_docs = scored[:3]  # top-3

        # 3. Monta prompt com contexto
        context_block = "\n\n".join(
            f"[Documento {i+1}] {doc['text']}" for i, doc in enumerate(top_docs)
        )
        system_prompt = (
            "Voce e um assistente que responde perguntas com base APENAS nos documentos fornecidos abaixo.\n"
            "Se a resposta nao estiver nos documentos, diga que nao encontrou informacao suficiente.\n\n"
            "=== DOCUMENTOS ===\n"
            f"{context_block}\n"
            "=== FIM DOS DOCUMENTOS ==="
        )

        # 4. Envia para o modelo de chat
        chat_client = get_client(model_id)
        params = {
            "model": cfg["deployment"],
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question},
            ],
        }
        params.update(cfg.get("extra_params", {}))

        chat_response = chat_client.chat.completions.create(**params)

        return jsonify({
            "retrieved_docs": [{"text": d["text"], "score": d["score"]} for d in top_docs],
            "prompt_sent": system_prompt,
            "answer": chat_response.choices[0].message.content,
            "model_used": chat_response.model or cfg["deployment"],
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# INICIALIZACAO
# ============================================================

if __name__ == "__main__":
    print(f"\n{'='*50}")
    print(f"  Workshop Azure OpenAI - Fase 1: Chat")
    print(f"  http://localhost:{APP_PORT}")
    print(f"  Modelos disponiveis:")
    for mid, cfg in MODEL_REGISTRY.items():
        status = "OK" if cfg["endpoint"] and cfg["api_key"] else "SEM CONFIG"
        print(f"    - {cfg['name']} [{status}]")
    print(f"{'='*50}\n")
    app.run(host="0.0.0.0", port=APP_PORT, debug=True)
