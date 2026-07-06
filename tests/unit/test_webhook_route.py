import hashlib
import hmac

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import app
from app.api.dependencies import provide_conversation_service, provide_settings


class FakeConversationService:
    def __init__(self) -> None:
        self.payloads = []

    async def handle_webhook(self, payload):
        self.payloads.append(payload)
        return []


def test_webhook_verification_and_message_handling():
    fake_settings = Settings.model_construct(
        openai_api_key="x",
        meta_access_token="x",
        meta_verify_token="verify-token",
        meta_phone_number_id="123",
        meta_app_secret="secret",
        chroma_persist_directory="./.chroma",
        log_level="INFO",
    )
    fake_service = FakeConversationService()

    app.dependency_overrides[provide_settings] = lambda: fake_settings
    app.dependency_overrides[provide_conversation_service] = lambda: fake_service

    client = TestClient(app)
    verification = client.get(
        "/webhook",
        params={"hub.mode": "subscribe", "hub.challenge": "12345", "hub.verify_token": "verify-token"},
    )
    assert verification.status_code == 200
    assert verification.text == "12345"

    body = b'{"object":"whatsapp_business_account","entry":[{"id":"1","changes":[{"field":"messages","value":{"messages":[{"from":"5511999999999","id":"msg-1","type":"text","text":{"body":"Hello"}}]}}]}]}'
    signature = "sha256=" + hmac.new(fake_settings.meta_app_secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    response = client.post("/webhook", content=body, headers={"X-Hub-Signature-256": signature})

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "processed": 0}
    assert len(fake_service.payloads) == 1

    app.dependency_overrides.clear()
