from __future__ import annotations

from pydantic import BaseModel, Field


class ChatResponse(BaseModel):
    filename: str
    question: str = Field(min_length=3)
    answer: str
    error: str | None = None
