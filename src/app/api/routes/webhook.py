"""Webhook endpoints for WhatsApp message ingestion."""

from __future__ import annotations

import hashlib
import hmac

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, status
from fastapi.responses import PlainTextResponse

from app.api.dependencies import provide_conversation_service, provide_settings
from app.core.config import Settings
from app.schemas.webhook import WebhookPayload
from app.services.conversation_service import ConversationService


router = APIRouter(prefix="/webhook", tags=["webhook"])


@router.get("", summary="Verify WhatsApp webhook")
async def verify_webhook(
	mode: str | None = Query(default=None, alias="hub.mode"),
	challenge: str | None = Query(default=None, alias="hub.challenge"),
	verify_token: str | None = Query(default=None, alias="hub.verify_token"),
	settings: Settings = Depends(provide_settings),
) -> PlainTextResponse:
	"""Verify the webhook subscription challenge from Meta."""

	if mode == "subscribe" and verify_token == settings.meta_verify_token and challenge is not None:
		return PlainTextResponse(content=challenge)
	raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Webhook verification failed")


@router.post("", summary="Receive WhatsApp messages")
async def receive_webhook(
	request: Request,
	x_hub_signature_256: str | None = Header(default=None, alias="X-Hub-Signature-256"),
	conversation_service: ConversationService = Depends(provide_conversation_service),
	settings: Settings = Depends(provide_settings),
) -> dict[str, int | str]:
	"""Validate the webhook signature and process inbound messages."""

	if not settings.meta_app_secret:
		raise HTTPException(
			status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
			detail="META_APP_SECRET must be configured to validate webhook signatures",
		)

	body = await request.body()
	if not _is_valid_signature(body, x_hub_signature_256, settings.meta_app_secret):
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid webhook signature")

	payload = WebhookPayload.model_validate_json(body)
	processed_messages = await conversation_service.handle_webhook(payload)
	return {"status": "ok", "processed": len(processed_messages)}


def _is_valid_signature(body: bytes, signature_header: str | None, app_secret: str) -> bool:
	if not signature_header or not signature_header.startswith("sha256="):
		return False

	expected_signature = hmac.new(app_secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
	received_signature = signature_header.removeprefix("sha256=")
	return hmac.compare_digest(received_signature, expected_signature)

