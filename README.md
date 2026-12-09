# Enterprise IT Support Agentic RAG Copilot

An intelligent, production-deployed **Agentic Retrieval-Augmented Generation (RAG) Copilot** built with **FastAPI**, **LangGraph**, **Pinecone**, **Groq**, and **Tavily**. Engineered for enterprise IT support and helpdesk teams, the system retrieves internal company knowledge base articles, evaluates retrieval relevance, refines unclear queries, falls back to live web search when internal documentation lacks coverage, and produces grounded answers with citations.

---

## Live Deployment

- **Live Website:** https://enterprise-it-support-agentic-rag-copilot-k339.onrender.com/
- **API Health Check:** https://enterprise-it-support-agentic-rag-copilot-k339.onrender.com/api/health
- **Interactive API Docs (Swagger UI):** https://enterprise-it-support-agentic-rag-copilot-k339.onrender.com/docs

> **Note:** Hosted on Render's free tier — if the service has been idle for 15 minutes, the first request may take ~50–60 seconds while the container wakes up.

---

## Problem Definition

Enterprise IT support teams handle high volumes of repetitive troubleshooting requests—ranging from VPN configuration, access permissions, and software errors to internal policy lookups and hardware issues. Traditional search or basic chatbots fall short in several ways:

1. **Fragmented Internal Documentation:** Runbooks, SOPs, and troubleshooting guides are often spread across multiple files and formats (`.pdf`, `.docx`, `.txt`, `.md`), making manual lookup slow.
2. **Static RAG Limitations:** Standard one-shot Retrieval-Augmented Generation blindly passes top-`k` retrieved chunks to an LLM even when those chunks are irrelevant or incomplete, leading to hallucinated steps or unhelpful responses.
3. **Lack of External Fallback for Emerging Issues:** New OS patches, vendor bugs, or newly released error codes may not yet exist in internal knowledge bases, requiring controlled access to up-to-date external web information.
4. **Memory & Resource Constraints in Cloud Hosting:** Deploying local embedding models (`torch`, `sentence-transformers`, `transformers`) on low-memory free-tier cloud instances (such as 512 MB RAM containers) easily causes build bloat, slow cold starts, or Out-of-Memory (`OOM`) crashes.

---

## Solution

**Enterprise IT Support Agentic RAG Copilot** solves these challenges through a modular, memory-lightweight agentic architecture:

- **Stateful Agentic Reasoning (`LangGraph`):** Instead of a single static prompt-and-retrieve chain, the copilot runs a graph-based workflow that retrieves internal IT knowledge, grades whether retrieved context actually answers the user's question, rewrites queries when needed, and triggers web search (`Tavily`) when internal results are insufficient.
- **Hosted Embeddings via Pinecone Inference (`llama-text-embed-v2`):** Offloads vector embedding generation (`1024` dimensions) to Pinecone's hosted API using `PineconeEmbeddings`, eliminating local PyTorch and CUDA dependencies so the FastAPI service runs comfortably within Render's 512 MB memory limit.
- **Low-Latency LLM Execution (`Groq`):** Uses Groq (`openai/gpt-oss-120b`) for fast relevance grading, query refinement, and structured technical responses grounded in retrieved evidence.
- **Knowledge Base Ingestion & Auditability:** Provides an ingestion pipeline (`ingest_sample_kb.py` and API routes) to chunk and index IT support documents into Pinecone namespaces while tracking operational events in SQLite (`audit.db`).

---

## Agentic RAG Workflow

The workflow executes as a controlled LangGraph state machine for each incoming support query:

1. **Request Intake (`POST /api/chat` or Web UI):** Receives the user's IT support question and initializes the agent state (query, retrieved documents, relevance decision, retry count, and final response).
2. **Vector Retrieval (`PineconeVectorStore`):** Embeds the query via `PineconeEmbeddings` (`llama-text-embed-v2`, `1024` dimensions) and retrieves the top-`k` matching chunks from the configured Pinecone index and namespace (`company-it-kb`).
3. **Relevance Grading:** Evaluates whether the retrieved IT documents are relevant and sufficient to resolve the user's issue.
   - **If Relevant:** Proceeds directly to answer generation using the retrieved internal context.
   - **If Not Relevant & Retries Remaining:** Rewrites/refines the search query to improve recall and retries retrieval up to `max_retries`.
4. **Web Search Fallback (`Tavily`):** If internal documentation still does not cover the issue after retrieval/rewriting, queries Tavily search for relevant external technical documentation or troubleshooting guidance.
5. **Grounded Response & Citation:** Synthesizes a clear, step-by-step IT support response grounded in the verified internal KB chunks and/or web search results, and logs the interaction for auditing.

```text
User Query (Web UI / POST /api/chat)
        │
        ▼
┌───────────────────────────────┐
│  Pinecone Vector Retrieval      │
│  (llama-text-embed-v2, 1024d) │
└──────────────┬────────────────┘
               │
               ▼
┌───────────────────────────────┐     No (retry < max)     ┌──────────────────┐
│  Grade Retrieved Documents    │ ───────────────────────▶ │  Rewrite Query   │
└──────────────┬────────────────┘                          └────────┬─────────┘
               │ Yes                                                │
               │                                                    ▼
               │                                           ┌──────────────────┐
               │       (Still insufficient)                │  Tavily Search   │
               │ ◀──────────────────────────────────────── │  Fallback        │
               ▼                                           └──────────────────┘
┌───────────────────────────────┐
│  Generate Grounded IT Answer  │
│  & Return Response            │
└───────────────────────────────┘
```

---
### LangGraph Execution Graph
![LangGraph Agentic RAG Workflow](assets/langgraph-workflow.png)

### System Architecture Diagram
![Agentic RAG Architecture with Pinecone and Tavily](assets/agentic-rag-architecture.png)
## Key Features

- **Agentic RAG Orchestration (LangGraph):** Multi-step stateful workflow with relevance grading, query rewriting, retry caps, and web fallback.
- **Zero Local ML Weight (`PineconeEmbeddings`):** Uses Pinecone's hosted `llama-text-embed-v2` embeddings with no local PyTorch or CUDA wheels required at runtime.
- **Fast LLM Inference (`Groq`):** Powered by `openai/gpt-oss-120b` via `langchain-groq`.
- **External Search Fallback (`Tavily`):** Integrates `langchain-tavily` for live troubleshooting lookup when internal docs fall short.
- **Multi-Format KB Ingestion:** Supports ingesting `.pdf`, `.docx`, `.txt`, and `.md` files into Pinecone.
- **Interactive UI & OpenAPI Docs:** Includes a browser chat interface at `/` and Swagger/OpenAPI docs at `/docs`.

---

## Tech Stack

- **Backend & API:** FastAPI, Uvicorn, Pydantic Settings, Jinja2
- **Agent & RAG Framework:** LangGraph, LangChain Core, LangChain Community
- **Vector Store & Embeddings:** Pinecone Serverless (`pinecone`, `langchain-pinecone`, `llama-text-embed-v2`)
- **LLM & Search:** Groq (`langchain-groq`), Tavily (`langchain-tavily`)
- **Document Parsing & Persistence:** `pypdf`, `python-docx`, SQLite (`audit.db`)
- **Deployment:** Render Web Service (Python 3.11)

---

## Project Structure

```text
Enterprise-IT-Support-Agentic-RAG-Copilot/
├── app/
│   ├── api/
│   │   └── routes.py          # REST API endpoints (/api/health, /api/chat, KB routes)
│   ├── core/
│   │   └── config.py          # Pydantic environment & application configuration
│   ├── rag/
│   │   ├── vectorstore.py     # Pinecone index management & PineconeEmbeddings setup
│   │   └── workflow.py        # LangGraph agentic RAG nodes, edges, and state
│   └── main.py                # FastAPI application entrypoint & static/template setup
├── data/
│   └── sample_kb/             # Sample enterprise IT support documentation
├── ingest_sample_kb.py        # Script to index sample KB files into Pinecone
├── requirements.txt           # Production Python dependencies
└── .env                       # Local environment variables (gitignored)
```

---

## Local Setup & Installation

### 1. Clone the Repository
```bash
git clone [https://github.com/ritikmangawa/Enterprise-IT-Support-Agentic-RAG-Copilot.git](https://github.com/ritikmangawa/Enterprise-IT-Support-Agentic-RAG-Copilot.git)
cd Enterprise-IT-Support-Agentic-RAG-Copilot
```

### 2. Create and Activate a Virtual Environment
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the project root with your keys and settings:
```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
EMBEDDING_MODEL=llama-text-embed-v2
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=enterprise-it-support-rag
PINECONE_NAMESPACE=company-it-kb
TAVILY_API_KEY=your_tavily_api_key
ADMIN_API_KEY=your_admin_secret_key
```

### 5. Ingest the Sample Knowledge Base
```bash
python ingest_sample_kb.py
```

### 6. Run the Server Locally
```bash
uvicorn app.main:app --reload
```
Visit `http://127.0.0.1:8000` for the web UI or `http://127.0.0.1:8000/docs` for the interactive API documentation.

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Web chat interface for Enterprise IT Support |
| `GET` | `/api/health` | Service health and configuration check |
| `POST` | `/api/chat` | Run a query through the LangGraph Agentic RAG workflow |
| `GET` | `/docs` | Interactive Swagger / OpenAPI specification |

---

## Author

**Ritik Mangawa**  
GitHub: [@ritikmangawa](https://github.com/ritikmangawa)