# Architecture

## Workflow
```mermaid
graph TD
    A[User] -->|Interacts with| B[Next.js Frontend]
    B -->|API Requests| C[FastAPI API]
    C -->|Validates| D[Authentication / Workspace Authorization]
    D -->|Manages chats| E[Conversation Service]
    E -->|Enhances queries| F[Context Intelligence / RAG]
    F -->|Generates vectors| G[Embedding Engine]
    G -->|Searches vectors| H[Qdrant]
    H -->|Returns context| F
    F -->|Sends prompt| I[Groq AI]
    I -->|Streams response| C
    E -->|Saves state| J[PostgreSQL persistence]
```

## Components

### 1. Next.js Frontend
The frontend provides a responsive, real-time chat interface. It manages state, renders Markdown, and handles SSE (Server-Sent Events) for token-by-token streaming of AI responses.

### 2. FastAPI API
The core backend server. It handles routing, middleware, and CORS. It acts as the orchestrator for all business logic.

### 3. Authentication / Workspace Authorization
Secures endpoints using JWT cookies. Ensures that users can only access conversations and memories within workspaces they are authorized to view.

### 4. Conversation Service
Manages the lifecycle of conversations (creation, message history, editing, deleting) and persists them in PostgreSQL.

### 5. Context Intelligence / RAG
The Retrieval-Augmented Generation pipeline. It formulates queries based on chat history and current user intent, querying the vector database for relevant memories.

### 6. Embedding Engine
Uses `sentence-transformers` (`all-MiniLM-L6-v2`) to convert text into high-dimensional vectors (dimension: 384).

### 7. Qdrant
The vector database used to store and quickly search semantic embeddings. The primary collection is `ai_context_memories`.

### 8. Groq AI
The external Large Language Model provider. It receives the enriched prompt (User Query + Context) and generates the grounded response.

### 9. PostgreSQL persistence
The relational database storing users, workspaces, chat metadata, and conversation histories. Managed via SQLAlchemy and Alembic.
