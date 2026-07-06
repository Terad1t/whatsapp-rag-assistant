"""Health-check endpoints."""

from fastapi import APIRouter


router = APIRouter(tags=["health"])


@router.get("/health", summary="Health check")
async def health_check() -> dict[str, str]:
    """Return a lightweight status response."""

    return {"status": "ok"}
