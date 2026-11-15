from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select

from app.core.logging import AILogger
from app.dependencies.auth import CurrentUser, DbSession
from app.dependencies.workspace_permissions import require_workspace_member
from app.exceptions import ConversationAccessDeniedError, ConversationNotFoundError
from app.models.conversation_message import ConversationMessage
from app.models.message_feedback import MessageFeedback
from app.schemas.message_feedback import FeedbackRequest, FeedbackResponse
from app.services.conversation_service import ConversationService

router = APIRouter(
    prefix="/workspaces/{workspace_id}/conversations/{conversation_id}/messages",
    tags=["Conversations"],
)


@router.post(
    "/{message_id}/feedback",
    response_model=FeedbackResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit or update helpful/not-helpful feedback for a message",
)
def submit_feedback(
    workspace_id: UUID,
    conversation_id: UUID,
    message_id: UUID,
    request: FeedbackRequest,
    current_user: CurrentUser,
    db: DbSession,
    _member=Depends(require_workspace_member),
):
    service = ConversationService(db)
    try:
        # Verify access to conversation
        service.get_conversation(workspace_id=workspace_id, conversation_id=conversation_id, user_id=current_user.id)
    except ConversationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ConversationAccessDeniedError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc

    msg = db.get(ConversationMessage, message_id)
    if msg is None or msg.conversation_id != conversation_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found in this conversation.")

    try:
        stmt = select(MessageFeedback).where(
            MessageFeedback.message_id == message_id,
            MessageFeedback.user_id == current_user.id,
        )
        fb = db.scalar(stmt)
        if fb is None:
            fb = MessageFeedback(
                message_id=message_id,
                user_id=current_user.id,
                value=request.value,
                comment=request.comment,
            )
            db.add(fb)
        else:
            fb.value = request.value
            fb.comment = request.comment

        db.commit()
        db.refresh(fb)
        return fb
    except Exception as exc:
        AILogger.log_error("Error saving message feedback", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not save message feedback.") from exc
