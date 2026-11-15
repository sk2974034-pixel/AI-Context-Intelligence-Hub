# Production Architecture

                 USER
                   |
                   v
              Next.js
              Frontend
                   |
                   v
              FastAPI
               Backend
                   |
        +----------+----------+
        |          |          |
        v          v          v
   PostgreSQL    Qdrant     Groq AI
        |          |          |
        +----------+----------+
                   |
                   v
             RAG / Context
             Intelligence

### Next.js Frontend
- Served from optimized static output using Next.js `standalone` mode in a lightweight Node Alpine Docker image.
- Uses `NEXT_PUBLIC_API_URL` to point to the backend container or load balancer.

### FastAPI Backend
- Deployed via `uvicorn` listening on port `8000` (without `--reload`).
- Maintains state and acts as the orchestrator for PostgreSQL and Qdrant operations.

### PostgreSQL
- State database, stores Auth context, Chat history, and Workspaces.
- Uses a Docker Volume for state persistence.

### Qdrant
- High performance vector store.
- Listens on ports 6333 (HTTP) and 6334 (gRPC).
- Uses a Docker Volume for state persistence.

### Groq AI
- Remote service (via `openai/gpt-oss-120b`).
- Used exclusively for semantic query formulation and context-grounded response generation.
