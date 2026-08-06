from __future__ import annotations

import logging

import uvicorn

from app.server import create_app

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)

app = create_app()

BANNER = """
╔════════════════════════════════════════╗
║   Document Q&A Pipeline Server         ║
║   Running on http://0.0.0.0:4000       ║
╚════════════════════════════════════════╝

📚 Available endpoint:
  • POST /chat  - Upload PDF and ask a question

Example usage:
  curl -X POST \\
    -F "file=@docs/a-comprehensive-overview-of-large-language-models.pdf" \\
    -F "question=describe what's on this document" \\
    http://localhost:4000/chat
"""

if __name__ == "__main__":
    print(BANNER)
    uvicorn.run(app, host="0.0.0.0", port=4000)
