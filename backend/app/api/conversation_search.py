from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import asc, desc, or_, select

from app.core.config import settings
from app.core.logging import AILogger
from app.dependencies.auth import CurrentUser, DbSession
from app.dependencies.workspace_permissions import require_workspace_member
from app.models.conversation import Conversation
from app.models.conversation_message import ConversationMessage
from app.models.workspace import WorkspaceMember, WorkspaceRole
from app.schemas.conversation_search import ConversationSearchItem, ConversationSearchResponse

router = APIRouter(
    prefix="/workspaces/{workspace_id}/conversations",
    tags=["Conversations"],
)


@router.get(
    "/search",
    response_model=ConversationSearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Search conversations and message contents within a workspace",
)
def search_conversations(
    workspace_id: UUID,
    current_user: CurrentUser,
    db: DbSession,
    q: str = Query(..., min_length=1, max_length=200, description="Search query string"),
    limit: int = Query(default=20, ge=1, le=100),
    _member=Depends(require_workspace_member),
):
    try:
        is_admin = (
            db.scalar(
                select(WorkspaceMember.role).where(
                    WorkspaceMember.workspace_id == workspace_id,
                    WorkspaceMember.user_id == current_user.id,
                )
            )
            == WorkspaceRole.ADMIN
        )

        conv_filter = [Conversation.workspace_id == workspace_id]
        if not is_admin:
            conv_filter.append(Conversation.created_by == current_user.id)

        # Find matching messages joined with accessible conversations
        stmt = (
            select(ConversationMessage, Conversation)
            .join(Conversation, ConversationMessage.conversation_id == Conversation.id)
            .where(*conv_filter)
            .where(
                or_(
                    Conversation.title.ilike(f"%{q}%"),
                    ConversationMessage.content.ilike(f"%{q}%"),
                )
            )
            .order_by(desc(ConversationMessage.created_at))
            .limit(limit * 2)
        )

        rows = db.execute(stmt).all()
        seen_convs = set()
        items: list[ConversationSearchItem] = []

        for msg, conv in rows:
            if conv.id in seen_convs:
                continue
            seen_convs.add(conv.id)

            # Highlight or preview snippet
            content = msg.content or ""
            preview = content
            idx = content.lower().find(q.lower())
            if idx >= 0:
                start = max(0, idx - 40)
                end = min(len(content), idx + len(q) + 60)
                preview = ("..." if start > 0 else "") + content[start:end].strip() + ("..." if end < len(content) else "")
            elif len(preview) > 120:
                preview = preview[:120] + "..."

            role_str = msg.role.value if hasattr(msg.role, "value") else str(msg.role)
            items.append(
                ConversationSearchItem(
                    conversation_id=conv.id,
                    title=conv.title,
                    matching_message_preview=preview,
                    matched_role=role_str,
                    updated_at=conv.updated_at,
                    rank=1.0 if idx >= 0 else 0.5,
                )
            )
            if len(items) >= limit:
                break

        return ConversationSearchResponse(items=items, total=len(items), query=q)
    except Exception as exc:
        AILogger.log_error("Error searching conversations", exc)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not search conversations.") from exc
