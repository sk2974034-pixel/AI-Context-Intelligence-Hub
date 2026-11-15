from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.health import router as health_router
from app.api.workspaces import router as workspaces_router

# Phase 3
from app.api.memories import router as memories_router

# Phase 4 & 5
from app.api.context import router as context_router
from app.api.ai_memory import router as ai_memory_router
from app.api.context_answer import router as context_answer_router
from app.api.ai_health import router as ai_health_router

# Phase 6 - Conversational Memory
from app.api.conversations import router as conversations_router

# Phase 7 - Assistant Features
from app.api.conversation_stream import router as conversation_stream_router
from app.api.message_feedback import router as message_feedback_router
from app.api.conversation_search import router as conversation_search_router
from app.api.conversation_export import router as conversation_export_router
from app.api.chat_analytics import router as chat_analytics_router

from contextlib import asynccontextmanager

from app.core.config import settings
from app.engine.embeddings import EmbeddingEngine

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        EmbeddingEngine.warm_up()
    except Exception as e:
        print(f"Warning: Failed to warm up embedding model during startup: {e}")
    yield
    # Shutdown
    pass

app = FastAPI(
    title=settings.app_name,
    description="Backend API for AI Context Intelligence Hub",
    version="0.5.0",
    lifespan=lifespan,
)

# ----------------------------
# CORS
# ----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_url,
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------
# API Routers
# ----------------------------
app.include_router(health_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(workspaces_router, prefix="/api/v1")

# Phase 3 - AI Memory Storage
app.include_router(memories_router, prefix="/api/v1")

# Phase 4 & 5 - Context Intelligence Engine & AI Health
app.include_router(context_router, prefix="/api/v1")
app.include_router(ai_memory_router, prefix="/api/v1")
app.include_router(context_answer_router, prefix="/api/v1")
app.include_router(ai_health_router, prefix="/api/v1")

# Phase 7 - Assistant Features (must be registered before generic conversation ID routes)
app.include_router(conversation_search_router, prefix="/api/v1")
app.include_router(chat_analytics_router, prefix="/api/v1")
app.include_router(conversation_stream_router, prefix="/api/v1")
app.include_router(message_feedback_router, prefix="/api/v1")
app.include_router(conversation_export_router, prefix="/api/v1")

# Phase 6 - Conversational Memory
app.include_router(conversations_router, prefix="/api/v1")

# ----------------------------
# Root Endpoint
# ----------------------------
@app.get("/", tags=["Root"])
async def root():
    return {
        "message": f"{settings.app_name} backend is running",
        "version": "0.5.0",
        "docs": "/docs",
        "health": "/api/v1/health",
        "ai_health": "/api/v1/health/ai",
    }