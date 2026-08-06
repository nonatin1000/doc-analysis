from __future__ import annotations

import logging
from dataclasses import dataclass

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.config import settings
from app.core.constants import PDF_CONTENT_TYPE
from app.core.exceptions import MultimodalGenerationError

logger = logging.getLogger(__name__)

OPENAI_BASE_URL = "https://openrouter.ai/api/v1"

PROVIDER_ROUTING = {
    "sort": {
        "by": "throughput",
        "partition": "none",
    },
}

# OpenRouter parseia PDF quando o provider não aceita file nativo.
# Evita o erro de image_url com MIME application/pdf.
PDF_FILE_PARSER_PLUGIN = {
    "id": "file-parser",
    "pdf": {
        "engine": "pdf-text",
    },
}


@dataclass(frozen=True, slots=True)
class LLMResponse:
    model: str
    content: str


class OpenRouterService:
    """Cliente OpenRouter para geração multimodal (PDF + texto)."""

    def __init__(self) -> None:
        self._llm_client = ChatOpenAI(
            api_key=settings.openrouter_api_key,
            model=settings.models[0],
            temperature=settings.temperature,
            base_url=OPENAI_BASE_URL,
            default_headers={
                "HTTP-Referer": settings.openrouter_http_referer,
                "X-Title": settings.openrouter_x_title,
            },
            extra_body={
                "models": settings.models,
                "provider": PROVIDER_ROUTING,
                "plugins": [PDF_FILE_PARSER_PLUGIN],
            },
        )

    def generate_with_document(
        self,
        system_prompt: str,
        user_prompt: str,
        document_base64: str,
        filename: str = "document.pdf",
    ) -> LLMResponse:
        try:
            response = self._llm_client.invoke(
                [
                    SystemMessage(content=system_prompt),
                    self._build_multimodal_message(
                        user_prompt,
                        document_base64,
                        filename=filename,
                    ),
                ]
            )
            return LLMResponse(
                model=self._resolve_model_name(response.response_metadata),
                content=str(response.content),
            )
        except Exception as error:
            logger.exception("Multimodal generation failed")
            raise MultimodalGenerationError(str(error)) from error

    def _build_multimodal_message(
        self,
        user_prompt: str,
        document_base64: str,
        filename: str = "document.pdf",
    ) -> HumanMessage:
        # OpenRouter: PDF usa type "file" (não image_url — só MIME de imagem).
        return HumanMessage(
            content=[
                {"type": "text", "text": user_prompt},
                {
                    "type": "file",
                    "file": {
                        "filename": filename or "document.pdf",
                        "file_data": (
                            f"data:{PDF_CONTENT_TYPE};base64,{document_base64}"
                        ),
                    },
                },
            ]
        )

    def _resolve_model_name(self, metadata: dict | None) -> str:
        metadata = metadata or {}
        return str(
            metadata.get("model_name") or metadata.get("model") or settings.models[0]
        )
