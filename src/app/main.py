"""Application entrypoint for the WhatsApp AI assistant."""

from fastapi import FastAPI

from app.api.routes.webhook import router as webhook_router
from app.api.routes.health import router as health_router


app = FastAPI(
    title="WhatsApp AI Assistant",
    version="0.1.0",
)
app.include_router(health_router)
app.include_router(webhook_router)
