# AI Context Intelligence Hub

A centralized, production-ready AI context and conversational memory management platform that allows teams to ingest documents, extract knowledge, generate 384-dimensional dense vector embeddings, retrieve relevant context, and conduct grounded AI conversations with verifiable citations.

---

## 1. System Overview & Technology Stack

- **Frontend:** Next.js 16 (App Router), React 19, Tailwind CSS v4, TypeScript
- **Backend:** Python 3.11, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic
- **Relational Database:** PostgreSQL 15 (Docker service on port 5432)
- **Vector Database:** Qdrant (Docker service on ports 6333 / 6334)
- **Embedding Model:** SentenceTransformers `all-MiniLM-L6-v2` (384 dimensions, cosine distance)
- **AI Provider:** Groq Engine (`openai/gpt-oss-120b`)
- **Container Orchestration:** Docker Compose

---

## 2. Core Features & Capabilities

- **Workspaces:** Isolated environments for different teams, projects, or contexts.
- **Role-Based Access Control (RBAC):**
  - **Admin:** Full workspace control, member management, role assignment, knowledge curation, and workspace deletion.
  - **Editor:** Ingest documents, add text snippets, inspect chunks, delete documents, and chat.
  - **Viewer:** Read-only access to knowledge documents, search, and AI chat. Prevented from mutating or deleting documents/chunks.
- **Knowledge Document Ingestion:**
  - Multi-format text extraction: PDF (PyMuPDF), DOCX (python-docx), TXT, Markdown, CSV, images.
  - Automated recursive and sliding-window chunking (default 500 characters, 50 overlap).
  - Dense vector embedding calculation (384-dim) persisted in Qdrant with payload metadata.
  - Asynchronous background task processing using dedicated database sessions.
  - Accurate authoritative status tracking: `Ready` (`completed`), `Processing` (`processing`/`pending`), `Failed` (`failed` with error details), and `Queued`.
- **Retrieval-Augmented Generation (RAG):**
  - Dense vector similarity search filtered by `workspace_id`.
  - Chunk deduplication and cross-document diversity enforcement.
  - Grounded context synthesis with source citations (`[SOURCE 1]`, `[SOURCE 2]`).
  - Strict anti-hallucination rules: explicitly acknowledges when workspace evidence is insufficient.
- **Conversational Memory:**
  - Persistent conversation threads per workspace.
  - Real-time token-by-token streaming via Server-Sent Events (SSE).
  - Message regeneration and user feedback tracking.
  - Full-text conversation search and Markdown/JSON export.
- **Analytics & Metrics:**
  - Real-time dashboard with document count, chunk count, conversation count, and member count.
  - Chat analytics, latency monitoring, and token usage metrics.

---

## 3. Local Development & Setup

### Prerequisites
- Docker Engine & Docker Compose
- Node.js v20+ and npm
- Python 3.11 (if running without Docker)

### Environment Configuration
Copy `.env.example` in the project root to `.env`:

```bash
# Windows CMD / PowerShell / Bash
cp .env.example .env
```

Ensure the following placeholders are configured with your real values:
- `POSTGRES_PASSWORD`: Your local database password.
- `JWT_SECRET_KEY`: A secure random string for JWT signing.
- `GROQ_API_KEY`: Your valid Groq API key.
- `GROQ_MODEL`: `openai/gpt-oss-120b` (or preferred model).

### Running with Docker Compose (Recommended)

1. **Start all services:**
   ```bash
   docker compose up -d
   ```

2. **Verify container health:**
   ```bash
   docker compose ps
   ```
   All 4 containers (`frontend`, `backend`, `postgres`, `qdrant`) should report `Up` and `healthy`.

3. **Run database migrations:**
   ```bash
   docker compose exec backend alembic upgrade head
   ```

4. **Access the application:**
   - **Frontend UI:** [http://localhost:3000](http://localhost:3000)
   - **Backend API:** [http://localhost:8000](http://localhost:8000)
   - **Swagger / OpenAPI Documentation:** [http://localhost:8000/docs](http://localhost:8000/docs)
   - **System Health:** [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health)
   - **AI Health:** [http://localhost:8000/api/v1/health/ai](http://localhost:8000/api/v1/health/ai)
   - **Qdrant Vector DB:** [http://localhost:6333](http://localhost:6333)

---

## 4. Running Backend & Frontend Directly (Windows / Native)

### Backend (Windows CMD / PowerShell):
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend:
```powershell
cd frontend
npm install
npm run dev
```

---

## 5. Automated Testing

### Backend Unit & Integration Tests (86 passing tests):
```bash
# Inside Docker container
docker compose exec backend pytest

# Or natively
cd backend
pytest -v
```

### Frontend Unit & Component Tests:
```bash
cd frontend
npm test
```

### Frontend Production Build Verification:
```bash
cd frontend
npm run build
```

---

## 6. Document Ingestion & RAG Lifecycle

```
[Document Upload] (PDF, DOCX, TXT, CSV, MD)
         │
         ▼
[DocumentParser.extract_text] (text cleaning & validation)
         │
         ▼
[Postgres: Memory Record Created] (status: "processing")
         │
         ▼ (Background Task with dedicated SessionLocal)
[ChunkingEngine] (recursive splitting with 50-token overlap)
         │
         ▼
[EmbeddingEngine] (all-MiniLM-L6-v2, 384 dimensions)
         │
         ▼
[Postgres: Chunks Saved] + [Qdrant: Vectors Upserted with workspace_id filter]
         │
         ▼
[Postgres: Memory Status Updated] (status: "completed")
         │
         ▼
[Frontend Polling Complete] -> Displays "Ready" badge
```

---

## 7. Troubleshooting Guide

| Issue | Root Cause | Resolution |
|---|---|---|
| Knowledge documents show red `Failed` | Frontend rendered `Failed` for null or unknown status, or background task crashed on closed session | Resolved: Frontend accurately checks `completed`/`ready` as `Ready`, `processing`/`pending` as `Processing...`, and only genuine failures as `Failed`. Background tasks now use independent `SessionLocal()`. |
| Chunks count displayed as `docCount * 12` | Dashboard previously estimated chunk count | Resolved: `WorkspaceOverviewPage` now queries actual chunk records from `listChunks`. |
| 401 Unauthorized on API calls with Bearer token | `get_current_user` previously only looked at cookies | Resolved: Accepts both session cookies and `Authorization: Bearer <token>` headers. |
| AI answers "I could not find enough information..." | Query has no relevant semantic match above similarity threshold | Intended behavior: The system strictly prevents hallucinations when evidence is missing. |
| Docker engine connection failure on Windows | Docker Desktop Linux engine service not started | Start Docker Desktop from the Start Menu or run `& "C:\Program Files\Docker\Docker\resources\com.docker.backend.exe"`. |

---

## 8. Security & Production Checklist

1. **Secrets:** Never commit `.env` or files containing API keys or cookies.
2. **CORS:** Ensure `FRONTEND_URL` in production matches the actual production domain.
3. **Cookies:** `COOKIE_SECURE=True` is required when deployed over HTTPS.
4. **JWT:** Use a cryptographically secure random secret of at least 64 characters.
5. **Database Backups:** Regularly back up PostgreSQL data and Qdrant storage snapshots.
