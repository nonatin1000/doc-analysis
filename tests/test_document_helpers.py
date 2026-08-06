from __future__ import annotations

import asyncio

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from app.core.exceptions import DocumentValidationError
from app.graph.message_extractor import MessageExtractor
from app.services.document_service import DocumentService


def test_document_service_encode_base64():
    service = DocumentService()
    assert service.encode_base64(b"abc") == "YWJj"


def test_message_extractor_text_from_string():
    extractor = MessageExtractor()
    assert extractor.text_from_message(HumanMessage(content="hello")) == "hello"


def test_message_extractor_multimodal_parts():
    extractor = MessageExtractor()
    message = HumanMessage(
        content=[
            {"type": "text", "text": "part-a"},
            {"type": "text", "text": "part-b"},
        ]
    )
    assert extractor.text_from_message(message) == "part-apart-b"


def test_message_extractor_last_user_text_empty():
    extractor = MessageExtractor()
    assert extractor.last_user_text([]) == ""
    assert extractor.last_user_text(None) == ""


def test_message_extractor_last_answer():
    extractor = MessageExtractor()
    assert extractor.last_answer([AIMessage(content="answer")]) == "answer"
    assert extractor.last_answer([]) == "No answer generated"


class FakeUpload:
    def __init__(
        self,
        content: bytes,
        *,
        content_type: str = "application/pdf",
        filename: str | None = "doc.pdf",
    ) -> None:
        self.content_type = content_type
        self.filename = filename
        self._content = content

    async def read(self) -> bytes:
        return self._content


def test_document_service_read_pdf_success():
    service = DocumentService()
    payload = b"%PDF-1.4 fake"

    filename, content = asyncio.run(
        service.read_pdf(FakeUpload(payload))  # type: ignore[arg-type]
    )

    assert filename == "doc.pdf"
    assert content == payload


def test_document_service_read_pdf_default_filename():
    service = DocumentService()

    filename, content = asyncio.run(
        service.read_pdf(
            FakeUpload(b"%PDF", filename=None)  # type: ignore[arg-type]
        )
    )

    assert filename == "document.pdf"
    assert content == b"%PDF"


def test_document_service_read_pdf_rejects_empty():
    service = DocumentService()

    with pytest.raises(DocumentValidationError, match="No file uploaded"):
        asyncio.run(service.read_pdf(FakeUpload(b"")))  # type: ignore[arg-type]


def test_document_service_read_pdf_rejects_oversized():
    service = DocumentService(max_upload_bytes=4)

    with pytest.raises(DocumentValidationError, match="10MB"):
        asyncio.run(
            service.read_pdf(FakeUpload(b"12345"))  # type: ignore[arg-type]
        )


def test_document_service_rejects_non_pdf():
    service = DocumentService()

    with pytest.raises(DocumentValidationError, match="Only PDF"):
        asyncio.run(
            service.read_pdf(
                FakeUpload(b"hello", content_type="text/plain", filename="notes.txt")
            )  # type: ignore[arg-type]
        )


def test_openrouter_builds_file_content_part_for_pdf():
    from app.core.constants import PDF_CONTENT_TYPE
    from app.services.open_router_service import OpenRouterService

    service = OpenRouterService.__new__(OpenRouterService)
    message = service._build_multimodal_message(
        "What is this?",
        "abc123",
        filename="comprovante.pdf",
    )

    assert isinstance(message.content, list)
    assert message.content[0] == {"type": "text", "text": "What is this?"}
    assert message.content[1]["type"] == "file"
    assert message.content[1]["file"]["filename"] == "comprovante.pdf"
    assert message.content[1]["file"]["file_data"] == (
        f"data:{PDF_CONTENT_TYPE};base64,abc123"
    )
    assert "image_url" not in message.content[1]

