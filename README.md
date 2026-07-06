# WhatsApp AI Assistant

Scaffold for a FastAPI-based WhatsApp assistant with RAG.

## Quick start

```bash
uv sync
uv run uvicorn app.main:app --reload
```

## Project layout

- `src/app/core` for configuration, logging, and custom exceptions
- `src/app/api` for FastAPI routes and dependencies
- `src/app/services` for business rules and orchestration
- `src/app/repositories` for data access abstractions and implementations
- `src/app/integrations` for external clients
- `src/app/schemas` for Pydantic contracts
