from collections import Counter
import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.conversation_message import ConversationMessage
from app.models.enums import ConversationRole
from app.models.message_feedback import MessageFeedback, MessageFeedbackValue
from app.models.workspace import WorkspaceMember, WorkspaceRole
from app.schemas.chat_analytics import ChatAnalyticsResponse, TopDocumentStat


class ChatAnalyticsService:
    """Calculates Phase 7 chat analytics and document citation statistics for a workspace."""

    def __init__(self, db: Session):
        self.db = db

    def get_analytics(
        self, workspace_id: uuid.UUID, user_id: uuid.UUID, all_for_admin: bool = False
    ) -> ChatAnalyticsResponse:
        created_by_filter = user_id
        if all_for_admin:
            is_admin = (
                self.db.scalar(
                    select(WorkspaceMember.role).where(
                        WorkspaceMember.workspace_id == workspace_id,
                        WorkspaceMember.user_id == user_id,
                    )
                )
                == WorkspaceRole.ADMIN
            )
            if is_admin:
                created_by_filter = None

        # 1. Conversation count
        conv_query = select(func.count(Conversation.id)).where(Conversation.workspace_id == workspace_id)
        if created_by_filter:
            conv_query = conv_query.where(Conversation.created_by == created_by_filter)
        conversation_count = self.db.scalar(conv_query) or 0

        # 2. Message counts and stats
        msg_query = (
            select(ConversationMessage)
            .join(Conversation, ConversationMessage.conversation_id == Conversation.id)
            .where(Conversation.workspace_id == workspace_id)
        )
        if created_by_filter:
            msg_query = msg_query.where(Conversation.created_by == created_by_filter)

        messages = list(self.db.scalars(msg_query))
        message_count = len(messages)

        user_msg_count = sum(1 for m in messages if m.role == ConversationRole.USER)
        asst_msgs = [m for m in messages if m.role == ConversationRole.ASSISTANT]
        assistant_msg_count = len(asst_msgs)

        gen_times = [m.generation_time_ms for m in asst_msgs if m.generation_time_ms is not None and m.generation_time_ms > 0]
        avg_gen_time = round(sum(gen_times) / len(gen_times), 2) if gen_times else 0.0

        context_used_count = sum(1 for m in asst_msgs if m.context_used)
        context_used_rate = round(context_used_count / assistant_msg_count, 4) if assistant_msg_count > 0 else 0.0
        no_context_rate = round(1.0 - context_used_rate, 4) if assistant_msg_count > 0 else 0.0

        source_counts = [len(m.sources) for m in asst_msgs if m.sources and isinstance(m.sources, list)]
        avg_source_count = round(sum(source_counts) / assistant_msg_count, 2) if assistant_msg_count > 0 else 0.0

        # 3. Top cited documents
        doc_counter: Counter = Counter()
        doc_titles: Dict[str, str] = {}

        for m in asst_msgs:
            if m.sources and isinstance(m.sources, list):
                for s in m.sources:
                    if isinstance(s, dict):
                        mid = str(s.get("memory_id", "")).strip()
                        title = s.get("title") or "Untitled Document"
                        if mid:
                            doc_counter[mid] += 1
                            doc_titles[mid] = title

        top_docs: List[TopDocumentStat] = []
        for mid, count in doc_counter.most_common(10):
            try:
                top_docs.append(
                    TopDocumentStat(
                        memory_id=uuid.UUID(mid),
                        title=doc_titles.get(mid, "Untitled Document"),
                        citation_count=count,
                    )
                )
            except ValueError:
                continue

        # 4. Feedback stats
        fb_query = (
            select(MessageFeedback.value, func.count(MessageFeedback.id))
            .join(ConversationMessage, MessageFeedback.message_id == ConversationMessage.id)
            .join(Conversation, ConversationMessage.conversation_id == Conversation.id)
            .where(Conversation.workspace_id == workspace_id)
            .group_by(MessageFeedback.value)
        )
        if created_by_filter:
            fb_query = fb_query.where(Conversation.created_by == created_by_filter)

        fb_rows = self.db.execute(fb_query).all()
        helpful_count = 0
        not_helpful_count = 0
        for val, count in fb_rows:
            if val == MessageFeedbackValue.HELPFUL:
                helpful_count = count
            elif val == MessageFeedbackValue.NOT_HELPFUL:
                not_helpful_count = count

        return ChatAnalyticsResponse(
            conversation_count=conversation_count,
            message_count=message_count,
            user_message_count=user_msg_count,
            assistant_message_count=assistant_msg_count,
            average_generation_time_ms=avg_gen_time,
            context_used_rate=context_used_rate,
            no_context_rate=no_context_rate,
            average_source_count=avg_source_count,
            helpful_feedback_count=helpful_count,
            not_helpful_feedback_count=not_helpful_count,
            top_documents=top_docs,
        )
