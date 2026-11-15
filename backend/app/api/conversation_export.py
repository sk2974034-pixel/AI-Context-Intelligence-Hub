from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.core.logging import AILogger
from app.dependencies.auth import CurrentUser, DbSession
from app.dependencies.workspace_permissions import require_workspace_member
from app.exceptions import ConversationAccessDeniedError, ConversationNotFoundError
from app.schemas.conversation_export import ConversationExportFormat
from app.services.conversation_export_service import ConversationExportService

router = APIRouter(
    prefix="/workspaces/{workspace_id}/conversations/{conversation_id}",
    tags=["Conversations"],
)


@router.get(
    "/export",
    status_code=status.HTTP_200_OK,
    summary="Export a conversation in Markdown, TXT, or JSON format",
)
def export_conversation_endpoint(
    workspace_id: UUID,
    conversation_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
    format: ConversationExportFormat = Query(default=ConversationExportFormat.MARKDOWN, description="Export format"),
    _member=Depends(require_workspace_member),
):
    service = ConversationExportService(db)
    try:
        content, media_type, filename = service.export_conversation(
            workspace_id=workspace_id,
            conversation_id=conversation_id,
            user_id=current_user.id,
            format_type=format,
        )
        return Response(
            content=content,
            media_type=media_type,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except ConversationNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ConversationAccessDeniedError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except Exception as exc:
        AILogger.log_error("Error exporting conversation", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not export conversation.") from exc
