from __future__ import annotations


class DocumentValidationError(Exception):
    """Upload inválido (tipo, tamanho ou conteúdo vazio)."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class MultimodalGenerationError(Exception):
    """Falha ao chamar o modelo multimodal (OpenRouter/LLM)."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)
