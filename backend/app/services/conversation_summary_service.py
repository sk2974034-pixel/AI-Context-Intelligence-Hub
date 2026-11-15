import uuid
from typing import Dict, List, Optional

from sqlalchemy import asc, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import AILogger
from app.models.conversation_message import ConversationMessage
from app.models.conversation_summary import ConversationSummary
from app.models.enums import ConversationRole
from app.services.ai.base import AIProvider
from app.services.ai.factory import get_ai_provider
from app.services.ai.schemas import AIMessage


class ConversationSummaryService:
    """Manages Phase 7 long-conversation summarisation to preserve token budgets."""

    def __init__(self, db: Session, ai_provider: Optional[AIProvider] = None):
        self.db = db
        self._ai_provider = ai_provider

    @property
    def ai_provider(self) -> AIProvider:
        if self._ai_provider is None:
            self._ai_provider = get_ai_provider(settings)
        return self._ai_provider

    def get_summary(self, conversation_id: uuid.UUID) -> Optional[ConversationSummary]:
        stmt = select(ConversationSummary).where(ConversationSummary.conversation_id == conversation_id)
        return self.db.scalar(stmt)

    async def maybe_summarize(self, conversation_id: uuid.UUID) -> Optional[ConversationSummary]:
        """
        Check if conversation exceeds trigger threshold and generate/update summary if needed.
        """
        if not getattr(settings, "chat_summary_enabled", True):
            return self.get_summary(conversation_id)

        try:
            trigger_count = getattr(settings, "chat_summary_trigger_messages", 30)
            keep_recent = getattr(settings, "chat_summary_keep_recent_messages", 12)

            stmt_all = (
                select(ConversationMessage)
                .where(ConversationMessage.conversation_id == conversation_id)
                .order_by(asc(ConversationMessage.created_at))
            )
            all_msgs = list(self.db.scalars(stmt_all))
            total_count = len(all_msgs)

            if total_count <= trigger_count:
                return self.get_summary(conversation_id)

            to_summarize_count = total_count - keep_recent
            if to_summarize_count <= 0:
                return self.get_summary(conversation_id)

            msgs_to_summarize = all_msgs[:to_summarize_count]
            covered_until_msg = msgs_to_summarize[-1]

            existing_summary = self.get_summary(conversation_id)
            if existing_summary and existing_summary.covered_until_message_id == covered_until_msg.id:
                return existing_summary

            # Build text for summarisation
            transcript = "\n".join(
                f"{m.role.value.upper()}: {m.content}" for m in msgs_to_summarize
            )
            max_chars = getattr(settings, "chat_summary_max_characters", 6000)
            if len(transcript) > max_chars:
                transcript = transcript[:max_chars] + " ... [TRUNCATED]"

            prompt = (
                "Please provide a concise, factual summary of the following conversation history. "
                "Highlight key user questions, decisions made, and technical context established. "
                "Do not include meta-commentary.\n\n"
                f"Transcript:\n{transcript}"
            )

            messages: List[AIMessage] = [{"role": "user", "content": prompt}]
            
            gen_result = await self.ai_provider.generate(
                messages=messages,
                temperature=0.2,
            )
            summary_text = gen_result.content.strip()

            if not existing_summary:
                existing_summary = ConversationSummary(
                    conversation_id=conversation_id,
                    summary=summary_text,
                    covered_until_message_id=covered_until_msg.id,
                    covered_message_count=to_summarize_count,
                    model=gen_result.model,
                )
                self.db.add(existing_summary)
            else:
                existing_summary.summary = summary_text
                existing_summary.covered_until_message_id = covered_until_msg.id
                existing_summary.covered_message_count = to_summarize_count
                existing_summary.model = gen_result.model

            self.db.commit()
            self.db.refresh(existing_summary)
            return existing_summary
        except Exception as exc:
            AILogger.log_error("Failed to generate conversation summary; continuing without blocking", exc)
            return self.get_summary(conversation_id)

    async def get_history_with_summary(
        self, conversation_id: uuid.UUID, recent_messages: List[ConversationMessage]
    ) -> List[Dict[str, str]]:
        """
        Combine stored conversation summary with recent messages for LLM prompt context.
        """
        summary = await self.maybe_summarize(conversation_id)
        history: List[Dict[str, str]] = []

        if summary and summary.summary:
            history.append({
                "role": "user",
                "content": f"[EARLIER CONVERSATION SUMMARY]:\n{summary.summary}"
            })
            history.append({
                "role": "assistant",
                "content": "I have reviewed the summary of our earlier conversation and have the context in mind."
            })

        for msg in recent_messages:
            history.append({
                "role": msg.role.value if hasattr(msg.role, "value") else str(msg.role),
                "content": msg.content,
            })

        return history
