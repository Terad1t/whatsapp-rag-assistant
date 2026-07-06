from types import SimpleNamespace

import pytest

from app.integrations.meta_whatsapp_client import MetaWhatsAppClient
from app.integrations.openai_client import OpenAIClient


class FakeOpenAIEmbeddings:
    async def create(self, model, input):
        return SimpleNamespace(
            data=[SimpleNamespace(embedding=[float(index + 1)]) for index, _ in enumerate(input)]
        )


class FakeOpenAIChatCompletions:
    async def create(self, model, messages):
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="assistant reply"))]
        )


class FakeOpenAIAsyncClient:
    def __init__(self, api_key):
        self.embeddings = FakeOpenAIEmbeddings()
        self.chat = SimpleNamespace(completions=FakeOpenAIChatCompletions())


class FakeHTTPResponse:
    def raise_for_status(self):
        return None

    def json(self):
        return {"messages": [{"id": "msg-1"}]}


class FakeHTTPClient:
    def __init__(self):
        self.calls = []

    async def post(self, url, headers=None, json=None):
        self.calls.append((url, headers, json))
        return FakeHTTPResponse()

    async def aclose(self):
        return None


@pytest.mark.asyncio
async def test_openai_client_generates_embeddings_and_text(monkeypatch):
    monkeypatch.setattr("app.integrations.openai_client.AsyncOpenAI", FakeOpenAIAsyncClient)

    client = OpenAIClient(api_key="test-key")
    embeddings = await client.embed_documents(["hello", "world"])
    answer = await client.generate_text("prompt")

    assert embeddings == [[1.0], [2.0]]
    assert answer == "assistant reply"


@pytest.mark.asyncio
async def test_meta_whatsapp_client_posts_message():
    http_client = FakeHTTPClient()
    client = MetaWhatsAppClient("token", "phone-id", client=http_client)

    response = await client.send_text_message("5511999999999", "hello")

    assert response == {"messages": [{"id": "msg-1"}]}
    url, headers, payload = http_client.calls[0]
    assert url.endswith("/phone-id/messages")
    assert headers["Authorization"] == "Bearer token"
    assert payload["to"] == "5511999999999"
