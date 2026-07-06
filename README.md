# WhatsApp AI Assistant

Scaffold for a FastAPI-based WhatsApp assistant with RAG.

## Quick start

```bash
uv sync --extra dev
uv run uvicorn app.main:app --reload
```

## Environment variables

Copy `.env.example` to `.env` and set the following values:

- `OPENAI_API_KEY`
- `META_ACCESS_TOKEN`
- `META_VERIFY_TOKEN`
- `META_PHONE_NUMBER_ID`
- `META_APP_SECRET`
- `CHROMA_PERSIST_DIRECTORY`
- `LOG_LEVEL`

## Tests

```bash
uv run pytest
```

## Webhook notes

- `GET /webhook` responds to the Meta verification challenge.
- `POST /webhook` validates the `X-Hub-Signature-256` header before processing messages.

## Project layout

- `src/app/core` for configuration, logging, and custom exceptions
- `src/app/api` for FastAPI routes and dependencies
- `src/app/services` for business rules and orchestration
- `src/app/repositories` for data access abstractions and implementations
- `src/app/integrations` for external clients
- `src/app/schemas` for Pydantic contracts


