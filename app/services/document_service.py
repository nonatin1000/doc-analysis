from __future__ import annotations

import base64

from fastapi import UploadFile

from app.core.constants import MAX_UPLOAD_BYTES, PDF_CONTENT_TYPE
from app.core.exceptions import DocumentValidationError


class DocumentService:
    """Validação e preparação de uploads PDF."""

    def __init__(
        self,
        *,
        max_upload_bytes: int = MAX_UPLOAD_BYTES,
        allowed_content_type: str = PDF_CONTENT_TYPE,
    ) -> None:
        self._max_upload_bytes = max_upload_bytes
        self._allowed_content_type = allowed_content_type

    async def read_pdf(self, file: UploadFile) -> tuple[str, bytes]:
        if file.content_type != self._allowed_content_type:
            raise DocumentValidationError("Only PDF files are supported")

        content = await file.read()
        if not content:
            raise DocumentValidationError("No file uploaded")
        if len(content) > self._max_upload_bytes:
            raise DocumentValidationError("File exceeds 10MB limit")

        filename = file.filename or "document.pdf"
        return filename, content

    def encode_base64(self, content: bytes) -> str:
        return base64.b64encode(content).decode("ascii")
