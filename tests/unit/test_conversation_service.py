import pytest

from app.schemas.webhook import WebhookChange, WebhookEntry, WebhookPayload, WebhookValue, WhatsAppMessage, WhatsAppText
from app.services.conversation_service import ConversationService
from app.services.rag_service import RAGPrompt


class FakeRepository:
    def __init__(self) -> None:
        self.history = {}
        self.appended = []

    async def get_recent_history(self, phone_number: str, *, limit: int = 10):
        return self.history.get(phone_number, [])[-limit:]

    async def append_message(self, phone_number: str, role: str, content: str):
        self.appended.append((phone_number, role, content))


class FakeRagService:
    async def build_prompt(self, question: str, history):
        return RAGPrompt(prompt=f"PROMPT: {question}", context=[])


class FakeOpenAIClient:
    async def generate_text(self, prompt: str):
        return "Answer from AI"

    async def embed_documents(self, texts):
        return [[1.0] for _ in texts]

    async def embed_query(self, text):
        return [1.0]


class FakeMetaClient:
    def __init__(self) -> None:
        self.calls = []

    async def send_text_message(self, to: str, body: str):
        self.calls.append((to, body))
        return {"ok": True}


@pytest.mark.asyncio
async def test_conversation_service_processes_inbound_text_message():
    repository = FakeRepository()
    rag_service = FakeRagService()
    openai_client = FakeOpenAIClient()
    meta_client = FakeMetaClient()
    service = ConversationService(repository, rag_service, openai_client, meta_client)

    payload = WebhookPayload(
        object="whatsapp_business_account",
        entry=[
            WebhookEntry(
                id="entry-1",
                changes=[
                    WebhookChange(
                        field="messages",
                        value=WebhookValue(
                            messages=[
                                WhatsAppMessage(
                                    from_="5511999999999",
                                    id="msg-1",
                                    type="text",
                                    text=WhatsAppText(body="Hello"),
                                )
                            ]
                        ),
                    )
                ],
            )
        ],
    )

    processed = await service.handle_webhook(payload)

    assert len(processed) == 1
    assert processed[0].answer == "Answer from AI"
    assert meta_client.calls == [("5511999999999", "Answer from AI")]
    assert repository.appended[0] == ("5511999999999", "user", "Hello")
