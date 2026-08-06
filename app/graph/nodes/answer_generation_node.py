from __future__ import annotations

import logging

from langchain_core.messages import AIMessage

from app.core.constants import DOCUMENT_QA_SYSTEM_PROMPT
from app.core.exceptions import MultimodalGenerationError
from app.graph.message_extractor import MessageExtractor
from app.graph.state import GraphState
from app.services.open_router_service import OpenRouterService

logger = logging.getLogger(__name__)


class AnswerGenerationNode:
    """Node LangGraph: pergunta + PDF base64 → resposta multimodal."""

    def __init__(
        self,
        llm_client: OpenRouterService,
        message_extractor: MessageExtractor | None = None,
    ) -> None:
        self._llm_client = llm_client
        self._messages = message_extractor or MessageExtractor()

    def __call__(self, state: GraphState) -> dict:
        document_base64 = state.get("document_base64")
        if not document_base64:
            return {
                "messages": [AIMessage(content="No document found in state")],
            }

        try:
            logger.info("Sending document to multimodal model for analysis")
            user_prompt = self._messages.last_user_text(state.get("messages"))
            response = self._llm_client.generate_with_document(
                DOCUMENT_QA_SYSTEM_PROMPT,
                user_prompt,
                document_base64,
                filename=state.get("document_filename") or "document.pdf",
            )
            logger.info("Multimodal response from model=%s", response.model)
            return {"messages": [AIMessage(content=response.content)]}
        except MultimodalGenerationError:
            raise
        except Exception as error:
            logger.exception("AnswerGenerationNode failed")
            raise MultimodalGenerationError(str(error)) from error
