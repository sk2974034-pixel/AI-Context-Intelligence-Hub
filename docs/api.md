# API Documentation

The backend exposes a REST API via FastAPI, prefixed with `/api/v1`. Full OpenAPI documentation is available at `/docs` when running the backend.

## Authentication
- `POST /api/v1/auth/register` - Register a new user
  - Body: `{ "email": "...", "password": "...", "full_name": "..." }`
- `POST /api/v1/auth/login` - Authenticate a user and set JWT cookie
  - Body: `{ "email": "...", "password": "..." }`
- `POST /api/v1/auth/logout` - Clear JWT cookie
- `GET /api/v1/auth/me` - Get current user info (Requires Auth)

## Workspaces
- `GET /api/v1/workspaces/` - List workspaces (Requires Auth)
- `POST /api/v1/workspaces/` - Create a workspace (Requires Auth)
  - Body: `{ "name": "...", "description": "..." }`

## Memory / Context (Qdrant)
- `POST /api/v1/memories/{workspace_id}/upload` - Upload document memory (Requires Auth)
- `GET /api/v1/memories/{workspace_id}` - List memories in workspace (Requires Auth)

## Semantic Search
- `POST /api/v1/workspaces/{workspace_id}/context/semantic-search` - Semantic search in Qdrant (Requires Auth)
  - Body: `{ "query": "..." }`

## RAG Ask (Non-streaming)
- `POST /api/v1/workspaces/{workspace_id}/context/ask` - Ask a question using RAG (Requires Auth)
  - Body: `{ "question": "..." }`

## Conversations
- `GET /api/v1/conversations/{workspace_id}/conversations` - List conversations (Requires Auth)
- `POST /api/v1/conversations/{workspace_id}/conversations` - Create a conversation (Requires Auth)
  - Body: `{ "title": "..." }`
- `GET /api/v1/conversations/{workspace_id}/conversations/{conversation_id}` - Get a conversation (Requires Auth)
- `GET /api/v1/conversations/{workspace_id}/conversations/{conversation_id}/messages` - List messages (Requires Auth)

## Streaming (RAG Chat)
- `POST /api/v1/conversations/{workspace_id}/conversations/{conversation_id}/messages/stream` - Stream SSE response for RAG chat (Requires Auth)
  - Body: `{ "message": "..." }`
