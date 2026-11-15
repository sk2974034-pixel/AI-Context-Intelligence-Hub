from typing import Any, Dict, List, Union

from app.models.conversation_message import ConversationMessage
from app.models.enums import ConversationRole


class ChatHistoryService:
    """Service for building bounded, formatted conversation history for LLM context."""

    @classmethod
    def normalise_role(cls, role: Union[str, ConversationRole]) -> str:
        """Convert role to standard string ('user' or 'assistant')."""
        val = role.value if isinstance(role, ConversationRole) else str(role).lower()
        if val in ("model", "ai", "assistant"):
            return "assistant"
        if val in ("human", "user"):
            return "user"
        return val

    @classmethod
    def calculate_history_size(cls, history: List[Dict[str, str]]) -> int:
        """Calculate total character count across all messages in the history list."""
        return sum(len(msg.get("content", "")) for msg in history)

    @classmethod
    def trim_history(
        cls,
        history: List[Dict[str, str]],
        max_messages: int,
        max_characters: int,
    ) -> List[Dict[str, str]]:
        """
        Trim history list from the oldest messages to fit within message count and character limits,
        while maintaining complete user-assistant pairs when practical.
        """
        if not history:
            return []

        # Enforce max_messages from the end (prefer recent messages)
        trimmed = history[-max_messages:] if len(history) > max_messages else list(history)

        # Enforce max_characters from the end
        while trimmed and cls.calculate_history_size(trimmed) > max_characters:
            trimmed.pop(0)

        # If after trimming, the first message is an assistant response (orphaned answer),
        # drop it so the conversation history starts cleanly with a user prompt.
        if trimmed and trimmed[0].get("role") == "assistant":
            trimmed.pop(0)

        # If a single remaining user message still exceeds max_characters, truncate it safely
        # without cutting multi-byte characters (Python str slicing operates on Unicode code points).
        if trimmed and cls.calculate_history_size(trimmed) > max_characters:
            for i in range(len(trimmed)):
                content = trimmed[i].get("content", "")
                if len(content) > max_characters:
                    trimmed[i]["content"] = content[:max_characters].rsplit(" ", 1)[0] + " ... [TRUNCATED]"

        return trimmed

    @classmethod
    def build_history(
        cls,
        messages: List[Union[ConversationMessage, Dict[str, Any]]],
        max_messages: int = 12,
        max_characters: int = 12000,
        include_system: bool = False,
    ) -> List[Dict[str, str]]:
        """
        Build a clean, bounded history list of dicts with 'role' and 'content',
        ready for LLM prompt generation or query rewriting.
        """
        raw_history: List[Dict[str, str]] = []

        for msg in messages:
            if isinstance(msg, ConversationMessage):
                role_val = cls.normalise_role(msg.role)
                content_val = msg.content or ""
            elif isinstance(msg, dict):
                role_val = cls.normalise_role(msg.get("role", "user"))
                content_val = str(msg.get("content", ""))
            else:
                continue

            if not include_system and role_val == "system":
                continue

            if content_val.strip():
                raw_history.append({"role": role_val, "content": content_val.strip()})

        return cls.trim_history(raw_history, max_messages=max_messages, max_characters=max_characters)
