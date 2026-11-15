import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import asc, select
from sqlalchemy.orm import Session

from app.exceptions import ConversationAccessDeniedError, ConversationNotFoundError
from app.models.conversation import Conversation
from app.models.conversation_message import ConversationMessage
from app.models.workspace import Workspace, WorkspaceMember, WorkspaceRole
from app.repositories.conversation_repository import ConversationRepository
from app.schemas.conversation_export import ConversationExportData, ConversationExportFormat, ExportMessageItem


class ConversationExportService:
    """Handles Phase 7 conversation exporting in Markdown, TXT, and JSON formats."""

    def __init__(self, db: Session, repo: Optional[ConversationRepository] = None):
        self.db = db
        self.repo = repo or ConversationRepository(db)

    def _get_accessible_conversation(
        self, workspace_id: uuid.UUID, conversation_id: uuid.UUID, user_id: uuid.UUID
    ) -> Tuple[Conversation, Workspace]:
        conv = self.repo.get_workspace_conversation(workspace_id=workspace_id, conversation_id=conversation_id)
        if conv is None:
            raise ConversationNotFoundError("Conversation not found in this workspace.")

        if conv.created_by != user_id:
            is_admin = (
                self.db.scalar(
                    select(WorkspaceMember.role).where(
                        WorkspaceMember.workspace_id == workspace_id,
                        WorkspaceMember.user_id == user_id,
                    )
                )
                == WorkspaceRole.ADMIN
            )
            if not is_admin:
                raise ConversationAccessDeniedError("You do not have permission to access this private conversation.")

        workspace = self.db.get(Workspace, workspace_id)
        if workspace is None:
            raise ConversationNotFoundError("Workspace not found.")

        return conv, workspace

    def export_conversation(
        self,
        workspace_id: uuid.UUID,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID,
        format_type: ConversationExportFormat,
    ) -> Tuple[str, str, str]:
        """
        Export a conversation.
        Returns: (content_string, media_type, filename)
        """
        conv, workspace = self._get_accessible_conversation(workspace_id, conversation_id, user_id)

        stmt = (
            select(ConversationMessage)
            .where(ConversationMessage.conversation_id == conversation_id)
            .order_by(asc(ConversationMessage.created_at))
        )
        msgs = list(self.db.scalars(stmt))

        exported_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        safe_title = "".join(c if c.isalnum() or c in (" ", "-", "_") else "_" for c in conv.title).strip()
        if not safe_title:
            safe_title = "conversation"

        export_items: List[ExportMessageItem] = []
        for m in msgs:
            # Exclude internal system summaries or prompt instructions if any somehow leaked as roles
            role_str = m.role.value if hasattr(m.role, "value") else str(m.role)
            if role_str not in ("user", "assistant"):
                continue

            cleaned_sources = []
            if m.sources and isinstance(m.sources, list):
                for s in m.sources:
                    if isinstance(s, dict):
                        cleaned_sources.append({
                            "title": s.get("title") or "Untitled Document",
                            "score": round(float(s.get("score", 0.0)), 4),
                            "content_preview": str(s.get("content", ""))[:200],
                        })

            export_items.append(
                ExportMessageItem(
                    role=role_str,
                    content=m.content,
                    created_at=m.created_at.strftime("%Y-%m-%d %H:%M:%S UTC") if m.created_at else "",
                    sources=cleaned_sources if cleaned_sources else None,
                    model=m.model,
                    generation_time_ms=m.generation_time_ms,
                )
            )

        if format_type == ConversationExportFormat.JSON:
            data = ConversationExportData(
                conversation_id=conv.id,
                title=conv.title,
                workspace_name=workspace.name,
                exported_at=exported_at,
                messages=export_items,
            )
            content = data.model_dump_json(indent=2)
            return content, "application/json", f"{safe_title}.json"

        elif format_type == ConversationExportFormat.MARKDOWN:
            lines = [
                f"# {conv.title}",
                f"**Workspace:** {workspace.name} | **Exported At:** {exported_at}",
                "",
                "---",
                "",
            ]
            for item in export_items:
                role_label = item.role.title()
                lines.append(f"### {role_label} ({item.created_at})")
                lines.append(item.content)
                lines.append("")
                if item.sources:
                    lines.append("**Cited Sources:**")
                    for idx, s in enumerate(item.sources, start=1):
                        lines.append(f"{idx}. **{s['title']}** (Similarity: {s['score']})")
                        if s.get("content_preview"):
                            preview = s['content_preview'].replace('\n', ' ')
                            lines.append(f"   > {preview}...")
                    lines.append("")
                lines.append("---")
                lines.append("")
            content = "\n".join(lines)
            return content, "text/markdown", f"{safe_title}.md"

        else:  # TXT
            lines = [
                "=" * 60,
                f"CONVERSATION: {conv.title}",
                f"Workspace: {workspace.name} | Exported At: {exported_at}",
                "=" * 60,
                "",
            ]
            for item in export_items:
                role_label = item.role.upper()
                lines.append(f"[{role_label} - {item.created_at}]")
                lines.append(item.content)
                if item.sources:
                    lines.append("\nCited Sources:")
                    for idx, s in enumerate(item.sources, start=1):
                        lines.append(f"  * {s['title']} (Score: {s['score']})")
                lines.append("\n" + "-" * 60 + "\n")
            content = "\n".join(lines)
            return content, "text/plain", f"{safe_title}.txt"
