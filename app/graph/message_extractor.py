from __future__ import annotations

from typing import Any

from langchain_core.messages import BaseMessage


class MessageExtractor:
    """Extrai texto útil de mensagens LangChain (string ou multimodal)."""

    def text_from_message(self, message: BaseMessage) -> str:
        content = message.content
        if isinstance(content, list):
            return "".join(
                part.get("text", "") if isinstance(part, dict) else str(part)
                for part in content
            )
        return str(content)

    def last_user_text(self, messages: list[BaseMessage] | None) -> str:
        if not messages:
            return ""
        return self.text_from_message(messages[-1])

    def last_answer(self, messages: list[Any] | None) -> str:
        if not messages:
            return "No answer generated"
        return self.text_from_message(messages[-1]) or "No answer generated"
