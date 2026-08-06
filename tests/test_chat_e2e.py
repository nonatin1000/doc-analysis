from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.server import create_app

DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"
PDF_PATH = DOCS_DIR / "a-comprehensive-overview-of-large-language-models.pdf"


@pytest.fixture(scope="module")
def client():
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client


@pytest.mark.skipif(not PDF_PATH.exists(), reason="Sample PDF not found in docs/")
def test_chat_with_sample_pdf(client: TestClient):
    with PDF_PATH.open("rb") as pdf:
        response = client.post(
            "/chat",
            files={"file": (PDF_PATH.name, pdf, "application/pdf")},
            data={"question": "describe what's on this document"},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["filename"] == PDF_PATH.name
    assert body["question"]
    assert body["answer"]
    assert len(body["answer"]) > 20


def test_chat_rejects_non_pdf(client: TestClient):
    response = client.post(
        "/chat",
        files={"file": ("notes.txt", b"hello", "text/plain")},
        data={"question": "What is this about?"},
    )
    assert response.status_code == 400


def test_chat_requires_question(client: TestClient):
    response = client.post(
        "/chat",
        files={"file": ("doc.pdf", b"%PDF-1.4", "application/pdf")},
        data={"question": "ab"},
    )
    assert response.status_code == 422
