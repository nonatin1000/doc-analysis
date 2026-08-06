from __future__ import annotations

import logging
from typing import Any

from fastapi import UploadFile
from langchain_core.messages import HumanMessage

from app.core.exceptions import MultimodalGenerationError
from app.graph.message_extractor import MessageExtractor
from app.schemas.chat import ChatResponse
from app.services.document_service import DocumentService

logger = logging.getLogger(__name__)


class ChatService:
    """Orquestra upload PDF + pergunta + invocação do grafo."""

    def __init__(
        self,
        graph: Any,
        document_service: DocumentService | None = None,
        message_extractor: MessageExtractor | None = None,
    ) -> None:
        self._graph = graph
        self._documents = document_service or DocumentService()
        self._messages = message_extractor or MessageExtractor()

    async def answer_from_upload(
        self,
        file: UploadFile,
        question: str,
    ) -> ChatResponse:
        filename, content = await self._documents.read_pdf(file)
        document_base64 = self._documents.encode_base64(content)

        logger.info("Document Q&A request file=%s", filename)

        try:
            response = await self._graph.ainvoke(
                {
                    "messages": [HumanMessage(content=question)],
                    "document_base64": document_base64,
                    "document_filename": filename,
                }
            )
        except MultimodalGenerationError:
            raise
        except Exception as error:
            logger.exception("Unexpected graph failure")
            raise MultimodalGenerationError(str(error)) from error

        return ChatResponse(
            filename=filename,
            question=question,
            answer=self._messages.last_answer(response.get("messages")),
            error=response.get("error"),
        )
