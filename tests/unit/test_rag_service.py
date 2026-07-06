import pytest

from app.repositories.vector_store_repository import VectorSearchResult
from app.services.rag_service import ConversationTurn, RAGService


class FakeRepository:
    async def upsert_texts(self, *args, **kwargs):
        return None

    async def similarity_search_by_vector(self, *args, **kwargs):
        return [
            VectorSearchResult(
                id="chunk-1",
                document="Shipping takes 2 business days.",
                metadata={"source_id": "faq"},
                distance=0.1,
            )
        ]


class FakeEmbedder:
    async def embed_documents(self, texts):
        return [[1.0] for _ in texts]

    async def embed_query(self, text):
        return [1.0]


@pytest.mark.asyncio
async def test_rag_service_builds_prompt_with_context_and_history():
    service = RAGService(FakeRepository(), FakeEmbedder())

    prompt = await service.build_prompt("What is delivery time?", [ConversationTurn(role="user", content="Hi")])

    assert prompt.context[0].document == "Shipping takes 2 business days."
    assert "Conversation history:" in prompt.prompt
    assert "User: Hi" in prompt.prompt
    assert "Relevant knowledge-base context:" in prompt.prompt
