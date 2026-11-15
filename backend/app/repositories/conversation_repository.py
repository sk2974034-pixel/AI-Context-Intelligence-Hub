import uuid
from datetime import datetime, timezone
from typing import Any, List, Optional

from sqlalchemy import asc, desc, func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.exceptions.conversation import ConversationError
from app.models.conversation import Conversation
from app.models.conversation_message import ConversationMessage
from app.models.enums import ConversationRole


class ConversationRepository:
    """Repository for managing Conversation and ConversationMessage entities in PostgreSQL."""

    def __init__(self, db: Session):
        self.db = db

    def create_conversation(
        self,
        workspace_id: uuid.UUID,
        created_by: uuid.UUID,
        title: Optional[str] = None,
        commit: bool = True,
    ) -> Conversation:
        try:
            conv = Conversation(
                workspace_id=workspace_id,
                created_by=created_by,
                title=title or "New Conversation",
            )
            self.db.add(conv)
            if commit:
                self.db.commit()
                self.db.refresh(conv)
            else:
                self.db.flush()
            return conv
        except SQLAlchemyError as exc:
            if commit:
                self.db.rollback()
            raise ConversationError(f"Database error creating conversation: {exc}") from exc

    def get_conversation(self, conversation_id: uuid.UUID) -> Optional[Conversation]:
        try:
            return self.db.scalar(
                select(Conversation).where(Conversation.id == conversation_id)
            )
        except SQLAlchemyError as exc:
            raise ConversationError(f"Database error fetching conversation: {exc}") from exc

    def get_workspace_conversation(
        self,
        workspace_id: uuid.UUID,
        conversation_id: uuid.UUID,
    ) -> Optional[Conversation]:
        try:
            return self.db.scalar(
                select(Conversation).where(
                    Conversation.workspace_id == workspace_id,
                    Conversation.id == conversation_id,
                )
            )
        except SQLAlchemyError as exc:
            raise ConversationError(
                f"Database error fetching workspace conversation: {exc}"
            ) from exc

    def list_conversations(
        self,
        workspace_id: uuid.UUID,
        created_by: Optional[uuid.UUID] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Conversation]:
        try:
            stmt = select(Conversation).where(Conversation.workspace_id == workspace_id)
            if created_by is not None:
                stmt = stmt.where(Conversation.created_by == created_by)
            stmt = (
                stmt.order_by(
                    desc(Conversation.last_message_at).nulls_last(),
                    desc(Conversation.created_at),
                )
                .limit(limit)
                .offset(offset)
            )
            return list(self.db.scalars(stmt).all())
        except SQLAlchemyError as exc:
            raise ConversationError(f"Database error listing conversations: {exc}") from exc

    def count_conversations(
        self,
        workspace_id: uuid.UUID,
        created_by: Optional[uuid.UUID] = None,
    ) -> int:
        try:
            stmt = select(func.count(Conversation.id)).where(
                Conversation.workspace_id == workspace_id
            )
            if created_by is not None:
                stmt = stmt.where(Conversation.created_by == created_by)
            return self.db.scalar(stmt) or 0
        except SQLAlchemyError as exc:
            raise ConversationError(f"Database error counting conversations: {exc}") from exc

    def update_title(
        self,
        conversation: Conversation,
        title: str,
        commit: bool = True,
    ) -> Conversation:
        try:
            conversation.title = title
            conversation.updated_at = datetime.now(timezone.utc)
            if commit:
                self.db.commit()
                self.db.refresh(conversation)
            else:
                self.db.flush()
            return conversation
        except SQLAlchemyError as exc:
            if commit:
                self.db.rollback()
            raise ConversationError(f"Database error updating conversation title: {exc}") from exc

    def delete_conversation(self, conversation: Conversation, commit: bool = True) -> None:
        try:
            self.db.delete(conversation)
            if commit:
                self.db.commit()
            else:
                self.db.flush()
        except SQLAlchemyError as exc:
            if commit:
                self.db.rollback()
            raise ConversationError(f"Database error deleting conversation: {exc}") from exc

    def create_message(
        self,
        conversation_id: uuid.UUID,
        role: ConversationRole,
        content: str,
        sources: Optional[List[dict[str, Any]]] = None,
        model: Optional[str] = None,
        context_used: bool = False,
        generation_time_ms: Optional[float] = None,
        token_count: Optional[int] = None,
        error_code: Optional[str] = None,
        client_message_id: Optional[uuid.UUID] = None,
        replaces_message_id: Optional[uuid.UUID] = None,
        commit: bool = True,
    ) -> ConversationMessage:
        try:
            msg = ConversationMessage(
                conversation_id=conversation_id,
                role=role,
                content=content,
                sources=sources or [],
                model=model,
                context_used=context_used,
                generation_time_ms=generation_time_ms,
                token_count=token_count,
                error_code=error_code,
                client_message_id=client_message_id,
                replaces_message_id=replaces_message_id,
            )
            self.db.add(msg)
            if commit:
                self.db.commit()
                self.db.refresh(msg)
            else:
                self.db.flush()
            return msg
        except SQLAlchemyError as exc:
            if commit:
                self.db.rollback()
            raise ConversationError(f"Database error creating message: {exc}") from exc

    def get_message(self, message_id: uuid.UUID) -> Optional[ConversationMessage]:
        try:
            return self.db.scalar(
                select(ConversationMessage).where(ConversationMessage.id == message_id)
            )
        except SQLAlchemyError as exc:
            raise ConversationError(f"Database error fetching message: {exc}") from exc

    def get_message_by_client_id(
        self,
        conversation_id: uuid.UUID,
        client_message_id: uuid.UUID,
    ) -> Optional[ConversationMessage]:
        try:
            return self.db.scalar(
                select(ConversationMessage).where(
                    ConversationMessage.conversation_id == conversation_id,
                    ConversationMessage.client_message_id == client_message_id,
                )
            )
        except SQLAlchemyError as exc:
            raise ConversationError(
                f"Database error fetching message by client id: {exc}"
            ) from exc

    def list_messages(
        self,
        conversation_id: uuid.UUID,
        limit: int = 100,
        offset: int = 0,
    ) -> List[ConversationMessage]:
        try:
            stmt = (
                select(ConversationMessage)
                .where(ConversationMessage.conversation_id == conversation_id)
                .order_by(asc(ConversationMessage.created_at))
                .limit(limit)
                .offset(offset)
            )
            return list(self.db.scalars(stmt).all())
        except SQLAlchemyError as exc:
            raise ConversationError(f"Database error listing messages: {exc}") from exc

    def get_recent_messages(
        self,
        conversation_id: uuid.UUID,
        max_messages: int,
        exclude_message_id: Optional[uuid.UUID] = None,
    ) -> List[ConversationMessage]:
        try:
            stmt = select(ConversationMessage).where(
                ConversationMessage.conversation_id == conversation_id
            )
            if exclude_message_id is not None:
                stmt = stmt.where(ConversationMessage.id != exclude_message_id)
            stmt = stmt.order_by(desc(ConversationMessage.created_at)).limit(max_messages)
            recent_desc = list(self.db.scalars(stmt).all())
            recent_desc.reverse()
            return recent_desc
        except SQLAlchemyError as exc:
            raise ConversationError(f"Database error fetching recent messages: {exc}") from exc

    def count_messages(self, conversation_id: uuid.UUID) -> int:
        try:
            stmt = select(func.count(ConversationMessage.id)).where(
                ConversationMessage.conversation_id == conversation_id
            )
            return self.db.scalar(stmt) or 0
        except SQLAlchemyError as exc:
            raise ConversationError(f"Database error counting messages: {exc}") from exc

    def touch_conversation(
        self,
        conversation: Conversation,
        last_message_at: datetime,
        commit: bool = True,
    ) -> Conversation:
        try:
            conversation.last_message_at = last_message_at
            conversation.updated_at = datetime.now(timezone.utc)
            if commit:
                self.db.commit()
                self.db.refresh(conversation)
            else:
                self.db.flush()
            return conversation
        except SQLAlchemyError as exc:
            if commit:
                self.db.rollback()
            raise ConversationError(f"Database error touching conversation: {exc}") from exc
