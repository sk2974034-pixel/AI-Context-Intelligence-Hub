from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.logging import AILogger
from app.dependencies.auth import DbSession
from app.dependencies.workspace_permissions import require_workspace_member
from app.exceptions.ai import (
    AIConfigurationError,
    AIEmptyResponseError,
    AIProviderError,
    AIGenerationError,
    AIRateLimitError,
    AITimeoutError,
)
from app.schemas.context import (
    ContextQuestionRequest,
    ContextQuestionResponse,
)
from app.services.context_answer_service import ContextAnswerService


router = APIRouter(
    prefix="/workspaces/{workspace_id}/context",
    tags=["Context Intelligence"],
)


@router.post(
    "/ask",
    response_model=ContextQuestionResponse,
    summary="Ask an AI question grounded in workspace context",
)
def ask_context_question(
    workspace_id: UUID,
    request: ContextQuestionRequest,
    db: DbSession,
    _member=Depends(require_workspace_member),
):
    """
    Retrieve semantically similar context from Qdrant and generate a grounded
    answer using the configured AI provider.
    """
    service = ContextAnswerService(db)

    try:
        return service.answer_question(
            workspace_id=workspace_id,
            question=request.question,
            top_k=request.top_k,
            score_threshold=request.score_threshold,
        )
    except AIConfigurationError as exc:
        AILogger.log_error("AI configuration error during question answering", exc)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI generation service is temporarily unavailable (configuration error).",
        ) from exc
    except AIRateLimitError as exc:
        AILogger.log_error("AI rate limit exceeded during question answering", exc)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="AI generation rate limit exceeded or quota exhausted. Please try again later.",
        ) from exc
    except AITimeoutError as exc:
        AILogger.log_error("AI request timed out during question answering", exc)
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="AI generation request timed out. Please try again.",
        ) from exc
    except (AIEmptyResponseError, AIGenerationError, AIProviderError) as exc:
        AILogger.log_error("AI generation error during question answering", exc)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI generation failed to produce a valid response.",
        ) from exc
    except HTTPException:
        raise
    except Exception as exc:
        AILogger.log_error("Unexpected error in ask_context_question endpoint", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while processing the question.",
        ) from exc
