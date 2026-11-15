from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.logging import AILogger
from app.dependencies.auth import CurrentUser, DbSession
from app.dependencies.workspace_permissions import require_workspace_member
from app.schemas.chat_analytics import ChatAnalyticsResponse
from app.services.chat_analytics_service import ChatAnalyticsService

router = APIRouter(
    prefix="/workspaces/{workspace_id}/analytics",
    tags=["Chat Analytics"],
)


@router.get(
    "/chat",
    response_model=ChatAnalyticsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get chat analytics and document citation statistics for a workspace",
)
def get_chat_analytics(
    workspace_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
    all_conversations: bool = Query(default=False, alias="all", description="Aggregate all workspace conversations if admin"),
    _member=Depends(require_workspace_member),
):
    service = ChatAnalyticsService(db)
    try:
        return service.get_analytics(
            workspace_id=workspace_id,
            user_id=current_user.id,
            all_for_admin=all_conversations,
        )
    except Exception as exc:
        AILogger.log_error("Error calculating chat analytics", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not calculate chat analytics.") from exc
