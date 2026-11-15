from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, select

from app.core.logging import AILogger
from app.dependencies.auth import CurrentUser, DbSession
from app.dependencies.workspace_permissions import require_workspace_member
from app.exceptions import (
    ConversationAccessDeniedError,
    ConversationNotFoundError,
    ConversationValidationError,
    AIConfigurationError,
    AIEmptyResponseError,
    AIProviderError,
    AIGenerationError,
    AIRateLimitError,
    AITimeoutError,
)
from app.schemas.conversation import (
    ConversationCreateRequest,
    ConversationDetailResponse,
    ConversationListResponse,
    ConversationMessageRequest,
    ConversationMessageResponse,
    ConversationMessageResult,
    ConversationRegenerateRequest,
    ConversationSummaryResponse,
    ConversationUpdateRequest,
)
from app.models.conversation_message import ConversationMessage
from app.models.enums import ConversationRole
from app.services.conversation_service import ConversationService

router = APIRouter(
    prefix="/workspaces/{workspace_id}/conversations",
    tags=["Conversations"],
)


@router.post(
    "",
    response_model=ConversationSummaryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new conversation",
)
def create_conversation(
    workspace_id: UUID,
    request: ConversationCreateRequest,
    current_user: CurrentUser,
    db: DbSession,
    _member=Depends(require_workspace_member),
):
    service = ConversationService(db)
    try:
        return service.create_conversation(
            workspace_id=workspace_id,
            user_id=current_user.id,
            title=request.title,
        )
    except ConversationValidationError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except Exception as exc:
        AILogger.log_error("Error creating conversation", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not create conversation.") from exc


@router.get(
    "",
    response_model=ConversationListResponse,
    status_code=status.HTTP_200_OK,
    summary="List conversations in a workspace",
)
def list_conversations(
    workspace_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    all_conversations: bool = Query(default=False, alias="all", description="List all conversations if workspace admin"),
    _member=Depends(require_workspace_member),
):
    service = ConversationService(db)
    try:
        items = service.list_conversations(
            workspace_id=workspace_id,
            user_id=current_user.id,
            limit=limit,
            offset=offset,
            all_for_admin=all_conversations,
        )
        total = service.count_conversations(
            workspace_id=workspace_id,
            user_id=current_user.id,
            all_for_admin=all_conversations,
        )
        return ConversationListResponse(items=items, total=total, limit=limit, offset=offset)
    except Exception as exc:
        AILogger.log_error("Error listing conversations", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not list conversations.") from exc


@router.get(
    "/{conversation_id}",
    response_model=ConversationDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a conversation with its message history",
)
def get_conversation(
    workspace_id: UUID,
    conversation_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
    _member=Depends(require_workspace_member),
):
    service = ConversationService(db)
    try:
        return service.get_conversation(
            workspace_id=workspace_id,
            conversation_id=conversation_id,
            user_id=current_user.id,
        )
    except ConversationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ConversationAccessDeniedError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except Exception as exc:
        AILogger.log_error("Error fetching conversation detail", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not fetch conversation detail.") from exc


@router.patch(
    "/{conversation_id}",
    response_model=ConversationSummaryResponse,
    status_code=status.HTTP_200_OK,
    summary="Rename a conversation",
)
def rename_conversation(
    workspace_id: UUID,
    conversation_id: UUID,
    request: ConversationUpdateRequest,
    current_user: CurrentUser,
    db: DbSession,
    _member=Depends(require_workspace_member),
):
    service = ConversationService(db)
    try:
        return service.rename_conversation(
            workspace_id=workspace_id,
            conversation_id=conversation_id,
            user_id=current_user.id,
            title=request.title,
        )
    except ConversationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ConversationAccessDeniedError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except ConversationValidationError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except Exception as exc:
        AILogger.log_error("Error renaming conversation", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not rename conversation.") from exc


@router.delete(
    "/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a conversation and its messages",
)
def delete_conversation(
    workspace_id: UUID,
    conversation_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
    _member=Depends(require_workspace_member),
):
    service = ConversationService(db)
    try:
        service.delete_conversation(
            workspace_id=workspace_id,
            conversation_id=conversation_id,
            user_id=current_user.id,
        )
        return None
    except ConversationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ConversationAccessDeniedError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except Exception as exc:
        AILogger.log_error("Error deleting conversation", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not delete conversation.") from exc


@router.post(
    "/{conversation_id}/messages",
    response_model=ConversationMessageResult,
    status_code=status.HTTP_201_CREATED,
    summary="Send a message in a conversation",
)
def send_message(
    workspace_id: UUID,
    conversation_id: UUID,
    request: ConversationMessageRequest,
    current_user: CurrentUser,
    db: DbSession,
    _member=Depends(require_workspace_member),
):
    service = ConversationService(db)
    try:
        return service.send_message(
            workspace_id=workspace_id,
            conversation_id=conversation_id,
            user_id=current_user.id,
            message=request.message,
            top_k=request.top_k,
            score_threshold=request.score_threshold,
            client_message_id=request.client_message_id,
        )
    except ConversationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ConversationAccessDeniedError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except ConversationValidationError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    except AIConfigurationError as exc:
        AILogger.log_error("AI configuration error during chat message", exc)
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="AI generation service is temporarily unavailable (configuration error).") from exc
    except AIRateLimitError as exc:
        AILogger.log_error("AI rate limit exceeded during chat message", exc)
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="AI generation rate limit exceeded or quota exhausted. Please try again later.") from exc
    except AITimeoutError as exc:
        AILogger.log_error("AI request timed out during chat message", exc)
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail="AI generation request timed out. Please try again.") from exc
    except (AIEmptyResponseError, AIGenerationError, AIProviderError) as exc:
        AILogger.log_error("AI generation error during chat message", exc)
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="AI generation failed to produce a valid response.") from exc
    except HTTPException:
        raise
    except Exception as exc:
        AILogger.log_error("Unexpected error sending chat message", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="An unexpected error occurred while processing the chat message.") from exc


@router.post(
    "/{conversation_id}/messages/{message_id}/regenerate",
    response_model=ConversationMessageResult,
    status_code=status.HTTP_201_CREATED,
    summary="Regenerate an assistant response replacing an existing message",
)
def regenerate_message(
    workspace_id: UUID,
    conversation_id: UUID,
    message_id: UUID,
    request: ConversationRegenerateRequest,
    current_user: CurrentUser,
    db: DbSession,
    _member=Depends(require_workspace_member),
):
    service = ConversationService(db)
    try:
        old_msg = db.get(ConversationMessage, message_id)
        if old_msg is None or old_msg.conversation_id != conversation_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message to replace not found.")

        user_question = request.message
        if not user_question:
            stmt = (
                select(ConversationMessage.content)
                .where(
                    ConversationMessage.conversation_id == conversation_id,
                    ConversationMessage.role == ConversationRole.USER,
                    ConversationMessage.created_at <= old_msg.created_at,
                )
                .order_by(desc(ConversationMessage.created_at))
                .limit(1)
            )
            user_question = db.scalar(stmt)
            if not user_question:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot regenerate without a preceding user prompt.")

        return service.send_message(
            workspace_id=workspace_id,
            conversation_id=conversation_id,
            user_id=current_user.id,
            message=user_question,
            top_k=request.top_k,
            score_threshold=request.score_threshold,
            client_message_id=None,
            replaces_message_id=message_id,
        )
    except ConversationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ConversationAccessDeniedError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except AIRateLimitError as exc:
        AILogger.log_error("AI rate limit / quota error during message regeneration", exc)
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="AI service rate limit or quota exceeded. Please wait and try again.") from exc
    except AITimeoutError as exc:
        AILogger.log_error("AI timeout during message regeneration", exc)
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail="AI generation request timed out. Please try again.") from exc
    except (AIEmptyResponseError, AIGenerationError, AIProviderError) as exc:
        AILogger.log_error("AI generation error during message regeneration", exc)
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="AI generation failed to produce a valid response.") from exc
    except HTTPException:
        raise
    except Exception as exc:
        AILogger.log_error("Unexpected error regenerating chat message", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="An unexpected error occurred while regenerating the chat message.") from exc


@router.get(
    "/{conversation_id}/messages",
    response_model=List[ConversationMessageResponse],
    status_code=status.HTTP_200_OK,
    summary="Get paginated message history for a conversation",
)
def list_messages(
    workspace_id: UUID,
    conversation_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    _member=Depends(require_workspace_member),
):
    service = ConversationService(db)
    try:
        conv = service.get_conversation(
            workspace_id=workspace_id,
            conversation_id=conversation_id,
            user_id=current_user.id,
        )
        return service.repo.list_messages(conversation_id=conv.id, limit=limit, offset=offset)
    except ConversationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ConversationAccessDeniedError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except Exception as exc:
        AILogger.log_error("Error listing conversation messages", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not list conversation messages.") from exc
