# Document Q&A Pipeline (Python)

Análise de PDF com modelo multimodal (OpenRouter) + LangGraph.

Convertido do projeto TypeScript `07-doc-analysis`.

## Estrutura

```
app/
├── main.py / server.py
├── config.py
├── core/              # constants, exceptions, DI
├── schemas/
├── routers/chat.py    # HTTP fino → ChatService
├── services/
│   ├── chat_service.py
│   ├── document_service.py
│   └── open_router_service.py
└── graph/
    ├── factory.py
    ├── graph.py                 # DocumentQAGraphBuilder
    ├── message_extractor.py
    └── nodes/answer_generation_node.py  # AnswerGenerationNode
```

- Receber um PDF + pergunta via `POST /chat`
- Enviar o documento em base64 para um LLM com vision
- Responder em linguagem natural sobre o conteúdo

## Setup

```bash
poetry install
cp .env.example .env
# Defina OPENROUTER_API_KEY
# PDF é enviado como content type "file" (OpenRouter file-parser).
# Qualquer modelo funciona; o plugin extrai texto do PDF.
```

PDF de exemplo: `docs/a-comprehensive-overview-of-large-language-models.pdf`

## Rodar a API

```bash
poetry run python -m app.main
# ou
poetry run fastapi dev app/main.py
```

Exemplo:

```bash
curl -X POST \
  -F "file=@docs/a-comprehensive-overview-of-large-language-models.pdf" \
  -F "question=describe what's on this document" \
  http://localhost:4000/chat
```

## LangGraph Studio

```bash
poetry run langgraph dev
```

Grafo: `doc_analysis` → `app/graph/factory.py:graph`

## Testes

```bash
poetry run pytest tests/ -q
poetry run pytest tests/test_chat_e2e.py -s
```

| Caso | O que valida |
|---|---|
| PDF de exemplo | upload + pergunta multimodal (precisa de API key) |
| Não-PDF | retorna 400 |
| Pergunta curta | retorna 422 |

## Fluxo do grafo

```mermaid
flowchart TD
  Start([START]) --> Answer[answer_generation]
  Answer --> EndNode([END])
```

1. **API** recebe multipart (`file` PDF + `question`)
2. PDF vira **base64** e entra no state com `HumanMessage`
3. **answer_generation** chama o modelo multimodal (`generate_with_document`)
4. Resposta volta como `AIMessage`

## Equivalências TS → Python

| TypeScript | Python |
|---|---|
| Fastify + `@fastify/multipart` | FastAPI + `python-multipart` |
| `FormData` / `app.inject` | `curl` / `TestClient` |
| Zod state | `TypedDict` + `add_messages` |
| `data:application/pdf;base64,...` | mesmo formato no `HumanMessage` |
