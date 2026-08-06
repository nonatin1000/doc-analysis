from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.core.exceptions import DocumentValidationError, MultimodalGenerationError
from app.graph.factory import build_document_qa_bundle
from app.routers import chat as chat_router

logger = logging.getLogger(__name__)


def _configure_logging() -> None:
    if logging.getLogger().handlers:
        return
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )


def create_app() -> FastAPI:
    _configure_logging()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        bundle = build_document_qa_bundle()
        app.state.chat_service = bundle["chat_service"]
        logger.info("Document QA services initialized")
        yield

    app = FastAPI(title="Document Q&A Pipeline", lifespan=lifespan)
    app.include_router(chat_router.router)

    @app.exception_handler(DocumentValidationError)
    async def document_validation_handler(
        _request: Request,
        exc: DocumentValidationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": exc.message},
        )

    @app.exception_handler(MultimodalGenerationError)
    async def multimodal_generation_handler(
        _request: Request,
        exc: MultimodalGenerationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_502_BAD_GATEWAY,
            content={"detail": exc.message},
        )

    return app
