from __future__ import annotations

from functools import lru_cache
from typing import Any, TypedDict

from app.graph.graph import DocumentQAGraphBuilder
from app.graph.message_extractor import MessageExtractor
from app.services.chat_service import ChatService
from app.services.document_service import DocumentService
from app.services.open_router_service import OpenRouterService


class DocumentQABundle(TypedDict):
    graph: Any
    llm_client: OpenRouterService
    chat_service: ChatService


@lru_cache(maxsize=1)
def build_document_qa_bundle() -> DocumentQABundle:
    llm_client = OpenRouterService()
    message_extractor = MessageExtractor()
    document_service = DocumentService()
    graph = DocumentQAGraphBuilder(
        llm_client,
        message_extractor,
    ).compile()
    chat_service = ChatService(
        graph=graph,
        document_service=document_service,
        message_extractor=message_extractor,
    )
    return {
        "graph": graph,
        "llm_client": llm_client,
        "chat_service": chat_service,
    }


def __getattr__(name: str) -> Any:
    if name == "graph":
        return build_document_qa_bundle()["graph"]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
