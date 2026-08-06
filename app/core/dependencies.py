from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Request

from app.services.chat_service import ChatService


def get_chat_service(request: Request) -> ChatService:
    service = getattr(request.app.state, "chat_service", None)
    if service is None:
        raise RuntimeError("ChatService not initialized — check app lifespan")
    return service


ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]
