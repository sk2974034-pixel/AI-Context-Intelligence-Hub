import re
import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy import asc, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging import AILogger
from app.exceptions.conversation import ConversationAccessDeniedError, ConversationNotFoundError
from app.models.conversation import Conversation
from app.models.conversation_message import ConversationMessage
from app.models.enums import ConversationRole
from app.models.workspace import WorkspaceMember, WorkspaceRole
from app.repositories.conversation_repository import ConversationRepository
from app.services.chat_history_service import ChatHistoryService
from app.services.context_answer_service import ContextAnswerService
from app.services.ai.base import AIProvider
from app.services.ai.factory import get_ai_provider
from app.services.query_rewrite_service import QueryRewriteService


class ConversationService:
    """Orchestrates Phase 6 conversational memory, RAG context retrieval, and LLM answer generation."""

    def __init__(
        self,
        db: Session,
        repo: Optional[ConversationRepository] = None,
        history_service: Optional[ChatHistoryService] = None,
        rewrite_service: Optional[QueryRewriteService] = None,
        context_service: Optional[ContextAnswerService] = None,
        ai_provider: Optional[AIProvider] = None,
    ):
        self.db = db
        self.repo = repo or ConversationRepository(db)
        self.history_service = history_service or ChatHistoryService()
        self._ai_provider = ai_provider
        self._rewrite_service = rewrite_service
        self.context_service = context_service or ContextAnswerService(db)

    @property
    def ai_provider(self) -> AIProvider:
        if self._ai_provider is None:
            self._ai_provider = get_ai_provider(settings)
        return self._ai_provider

    @property
    def rewrite_service(self) -> QueryRewriteService:
        if self._rewrite_service is None:
            self._rewrite_service = QueryRewriteService(ai_provider=self._ai_provider)
        return self._rewrite_service

    def _get_accessible_conversation(
        self,
        workspace_id: uuid.UUID,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> Conversation:
        conv = self.repo.get_workspace_conversation(workspace_id=workspace_id, conversation_id=conversation_id)
        if conv is None:
            raise ConversationNotFoundError("Conversation not found in this workspace.")

        if conv.created_by != user_id:
            # Workspace admins may optionally read/access all conversations in the workspace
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

        return conv

    def create_conversation(
        self,
        workspace_id: uuid.UUID,
        user_id: uuid.UUID,
        title: Optional[str] = None,
    ) -> Conversation:
        return self.repo.create_conversation(
            workspace_id=workspace_id,
            created_by=user_id,
            title=title,
            commit=True,
        )

    def list_conversations(
        self,
        workspace_id: uuid.UUID,
        user_id: uuid.UUID,
        limit: int = 50,
        offset: int = 0,
        all_for_admin: bool = False,
    ) -> List[Conversation]:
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

        return self.repo.list_conversations(
            workspace_id=workspace_id,
            created_by=created_by_filter,
            limit=limit,
            offset=offset,
        )

    def count_conversations(
        self,
        workspace_id: uuid.UUID,
        user_id: uuid.UUID,
        all_for_admin: bool = False,
    ) -> int:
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
        return self.repo.count_conversations(workspace_id=workspace_id, created_by=created_by_filter)

    def get_conversation(
        self,
        workspace_id: uuid.UUID,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> Conversation:
        return self._get_accessible_conversation(workspace_id, conversation_id, user_id)

    def rename_conversation(
        self,
        workspace_id: uuid.UUID,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID,
        title: str,
    ) -> Conversation:
        conv = self._get_accessible_conversation(workspace_id, conversation_id, user_id)
        return self.repo.update_title(conv, title, commit=True)

    def delete_conversation(
        self,
        workspace_id: uuid.UUID,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> None:
        conv = self._get_accessible_conversation(workspace_id, conversation_id, user_id)
        self.repo.delete_conversation(conv, commit=True)

    @classmethod
    def generate_title(cls, message: str) -> str:
        try:
            text = message.strip()
            text = re.sub(r"[\*\_#\`\"\'\~]", "", text).strip()
            
            # Check for starting phrases to format appropriately
            lower_text = text.lower()
            is_compare = lower_text.startswith("compare")
            is_what = lower_text.startswith("what is") or lower_text.startswith("what are")
            
            text = re.sub(
                r"^(what is|what are|what about|why is|why are|how do|how does|how to|can you|could you|please|tell me about|explain|compare|summarise|summarize|give an example of|give me)\s+",
                "",
                text,
                flags=re.IGNORECASE,
            ).strip()
            text = text.rstrip("?.!,;:")
            if not text:
                text = "Conversation Discussion"
            title = text.title()
            
            if is_compare and "comparison" not in title.lower():
                title = f"{title} Comparison"
            elif is_what and "basics" not in title.lower():
                title = f"{title} Basics"
                
            max_len = getattr(settings, "chat_title_max_length", 80)
            if len(title) > max_len:
                title = title[:max_len].rsplit(" ", 1)[0]
            return title.strip() or "New Conversation"
        except Exception as exc:
            AILogger.log_error("Title generation failed; using fallback", exc)
            return "New Conversation"

    def _maybe_auto_title(self, conv: Conversation, message: str) -> None:
        try:
            if getattr(settings, "chat_auto_title", True) and (not conv.title or conv.title == "New Conversation"):
                new_title = self.generate_title(message)
                self.repo.update_title(conv, new_title, commit=True)
        except Exception as exc:
            AILogger.log_error("Auto title update failed; continuing without blocking", exc)

    def send_message(
        self,
        workspace_id: uuid.UUID,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID,
        message: str,
        top_k: int = 5,
        score_threshold: float = 0.2,
        client_message_id: Optional[uuid.UUID] = None,
        replaces_message_id: Optional[uuid.UUID] = None,
    ) -> Dict[str, Any]:
        conv = self._get_accessible_conversation(workspace_id, conversation_id, user_id)

        if replaces_message_id is not None:
            old_asst_msg = self.db.get(ConversationMessage, replaces_message_id)
            if old_asst_msg and old_asst_msg.role == ConversationRole.ASSISTANT:
                old_asst_msg.error_code = "REPLACED"
                self.db.commit()

        # Idempotency check: prevent duplicate messages on retried requests
        if client_message_id is not None:
            existing_user_msg = self.repo.get_message_by_client_id(conversation_id, client_message_id)
            if existing_user_msg is not None:
                # Find if an assistant answer was already generated for this message
                stmt = (
                    select(ConversationMessage)
                    .where(
                        ConversationMessage.conversation_id == conversation_id,
                        ConversationMessage.created_at >= existing_user_msg.created_at,
                        ConversationMessage.role == ConversationRole.ASSISTANT,
                    )
                    .order_by(asc(ConversationMessage.created_at))
                    .limit(1)
                )
                existing_asst_msg = self.db.scalar(stmt)
                if existing_asst_msg is not None:
                    return {
                        "conversation_id": conversation_id,
                        "user_message_id": existing_user_msg.id,
                        "assistant_message_id": existing_asst_msg.id,
                        "question": existing_user_msg.content,
                        "answer": existing_asst_msg.content,
                        "context_used": existing_asst_msg.context_used,
                        "model": existing_asst_msg.model,
                        "source_count": len(existing_asst_msg.sources or []),
                        "sources": existing_asst_msg.sources or [],
                        "generation_time_ms": existing_asst_msg.generation_time_ms or 0.0,
                        "created_at": existing_asst_msg.created_at,
                    }
                user_msg = existing_user_msg
            else:
                user_msg = self.repo.create_message(
                    conversation_id=conversation_id,
                    role=ConversationRole.USER,
                    content=message,
                    client_message_id=client_message_id,
                    commit=True,
                )
        else:
            user_msg = self.repo.create_message(
                conversation_id=conversation_id,
                role=ConversationRole.USER,
                content=message,
                client_message_id=None,
                commit=True,
            )

        # Load recent messages excluding the newly saved message
        max_msgs = getattr(settings, "chat_history_max_messages", 12)
        max_chars = getattr(settings, "chat_history_max_characters", 12000)
        recent_msgs = self.repo.get_recent_messages(
            conversation_id=conversation_id,
            max_messages=max_msgs,
            exclude_message_id=user_msg.id,
        )
        from app.services.conversation_summary_service import ConversationSummaryService
        
        # summary_service returns coroutine so it should be awaited, but this is a sync method!
        # Assuming we need to run asyncio.run
        import asyncio
        summary_service = ConversationSummaryService(self.db, self.ai_provider)
        history = asyncio.run(summary_service.get_history_with_summary(
            conversation_id,
            recent_msgs,
        ))

        # Resolve follow-up question when needed
        retrieval_query = self.rewrite_service.rewrite_query(question=message, history=history)

        # Retrieve document context from Qdrant using workspace filter
        retrieval_result = self.context_service.retrieve_context(
            workspace_id=workspace_id,
            query=retrieval_query,
            top_k=top_k,
            score_threshold=score_threshold,
        )
        context_text = retrieval_result.get("context", "")
        sources = retrieval_result.get("sources", [])

        # If no context is found, return safe refusal without calling AI provider
        if not sources or not context_text.strip():
            ans_content = "I could not find enough information in the uploaded workspace documents to answer this question."
            asst_msg = self.repo.create_message(
                conversation_id=conversation_id,
                role=ConversationRole.ASSISTANT,
                content=ans_content,
                sources=[],
                model=None,
                context_used=False,
                generation_time_ms=0.0,
                replaces_message_id=replaces_message_id,
                commit=True,
            )
            self.repo.touch_conversation(conv, last_message_at=asst_msg.created_at, commit=True)
            self._maybe_auto_title(conv, message)
            return {
                "conversation_id": conversation_id,
                "user_message_id": user_msg.id,
                "assistant_message_id": asst_msg.id,
                "question": message,
                "answer": ans_content,
                "context_used": False,
                "model": None,
                "source_count": 0,
                "sources": [],
                "generation_time_ms": 0.0,
                "created_at": asst_msg.created_at,
            }

        # Generate conversational grounded answer
        try:
            # Build messages
            messages = [{"role": "system", "content": "You are a helpful assistant. Use context to answer."}]
            for msg in history:
                messages.append({
                    "role": msg["role"] if msg["role"] in ("system", "user", "assistant") else "user",
                    "content": msg["content"]
                })
            messages.append({"role": "user", "content": f"Context:\n{context_text}\n\nQuestion:\n{message}"})
            
            gen_result = asyncio.run(self.ai_provider.generate(
                messages=messages,
            ))
            
            # Map gen_result attributes
            gen_result_dict = {
                "answer": gen_result.content,
                "model": gen_result.model,
                "generation_time_ms": 0.0
            }
        except Exception as exc:
            if getattr(settings, "chat_save_failed_messages", False):
                self.repo.create_message(
                    conversation_id=conversation_id,
                    role=ConversationRole.ASSISTANT,
                    content=f"[FAILED GENERATION]: {exc}",
                    error_code=exc.__class__.__name__,
                    commit=True,
                )
            raise

        asst_msg = self.repo.create_message(
            conversation_id=conversation_id,
            role=ConversationRole.ASSISTANT,
            content=gen_result_dict["answer"],
            sources=sources,
            model=gen_result_dict.get("model"),
            context_used=True,
            generation_time_ms=gen_result_dict.get("generation_time_ms", 0.0),
            replaces_message_id=replaces_message_id,
            commit=True,
        )

        self.repo.touch_conversation(conv, last_message_at=asst_msg.created_at, commit=True)
        self._maybe_auto_title(conv, message)

        return {
            "conversation_id": conversation_id,
            "user_message_id": user_msg.id,
            "assistant_message_id": asst_msg.id,
            "question": message,
            "answer": asst_msg.content,
            "context_used": True,
            "model": asst_msg.model,
            "source_count": len(sources),
            "sources": sources,
            "generation_time_ms": asst_msg.generation_time_ms or 0.0,
            "created_at": asst_msg.created_at,
        }
