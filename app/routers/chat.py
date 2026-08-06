from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, File, Form, UploadFile

from app.core.dependencies import ChatServiceDep
from app.schemas.chat import ChatResponse

router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(
    chat_service: ChatServiceDep,
    file: Annotated[UploadFile, File(description="PDF document")],
    question: Annotated[str, Form(min_length=3, description="User question")],
) -> ChatResponse:
    return await chat_service.answer_from_upload(file, question)
