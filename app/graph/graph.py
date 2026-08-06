from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from app.graph.message_extractor import MessageExtractor
from app.graph.nodes.answer_generation_node import AnswerGenerationNode
from app.graph.state import GraphState
from app.services.open_router_service import OpenRouterService


class DocumentQAGraphBuilder:
    """Monta e compila o grafo de Document Q&A."""

    def __init__(
        self,
        llm_client: OpenRouterService,
        message_extractor: MessageExtractor | None = None,
    ) -> None:
        self._llm_client = llm_client
        self._message_extractor = message_extractor or MessageExtractor()

    def compile(self):
        workflow = StateGraph(GraphState)
        workflow.add_node(
            "answer_generation",
            AnswerGenerationNode(
                self._llm_client,
                self._message_extractor,
            ),
        )
        workflow.add_edge(START, "answer_generation")
        workflow.add_edge("answer_generation", END)
        return workflow.compile()
