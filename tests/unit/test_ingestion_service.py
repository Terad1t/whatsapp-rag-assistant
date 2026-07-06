import pytest

from app.services.ingestion_service import IngestionService


class FakeRepository:
    def __init__(self) -> None:
        self.calls: list[tuple] = []

    async def upsert_texts(self, *args, **kwargs):
        self.calls.append((args, kwargs))

    async def similarity_search_by_vector(self, *args, **kwargs):
        return []


class FakeEmbedder:
    async def embed_documents(self, texts):
        return [[float(len(text))] for text in texts]

    async def embed_query(self, text):
        return [float(len(text))]


@pytest.mark.asyncio
async def test_ingestion_service_chunks_and_indexes_documents():
    repository = FakeRepository()
    service = IngestionService(repository, FakeEmbedder(), chunk_size=10, chunk_overlap=2)

    indexed = await service.ingest_text("doc-1", "hello world from assistant", metadata={"source": "faq"})

    assert indexed == 3
    args, kwargs = repository.calls[0]
    assert args[0] == "knowledge_base"
    assert len(args[1]) == 3
    assert kwargs == {}
