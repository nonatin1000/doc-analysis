from __future__ import annotations

from typing import Annotated, NotRequired

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class GraphState(TypedDict, total=False):
    # Input
    messages: Annotated[list[BaseMessage], add_messages]

    # Document processing (base64 para multimodal)
    document_base64: NotRequired[str]
    document_filename: NotRequired[str]

    # Error handling
    error: NotRequired[str]
