from uuid import UUID
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.dependencies.auth import CurrentUser, DbSession
from app.dependencies.workspace_permissions import require_workspace_member
from app.schemas.conversation_stream import StreamMessageRequest
from app.services.streaming_chat_service import StreamingChatService

router = APIRouter(
    prefix="/workspaces/{workspace_id}/conversations/{conversation_id}",
    tags=["Conversations"],
)


@router.post(
    "/messages/stream",
    summary="Stream an assistant response token-by-token using SSE",
)
async def stream_message_endpoint(
    workspace_id: UUID,
    conversation_id: UUID,
    request: StreamMessageRequest,
    current_user: CurrentUser,
    db: DbSession,
    _member=Depends(require_workspace_member),
):
    service = StreamingChatService(db)
    generator = service.stream_message(
        workspace_id=workspace_id,
        conversation_id=conversation_id,
        user_id=current_user.id,
        message=request.message,
        top_k=request.top_k,
        score_threshold=request.score_threshold,
        client_message_id=request.client_message_id,
        memory_ids=request.memory_ids,
    )
    return StreamingResponse(
        generator,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
