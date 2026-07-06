from types import SimpleNamespace

import pytest

from app.repositories.vector_store_repository import ChromaVectorStoreRepository, VectorSearchResult


class FakeCollection:
    def __init__(self) -> None:
        self.upserts: list[dict[str, object]] = []
        self.query_calls: list[dict[str, object]] = []

    def upsert(self, **payload):
        self.upserts.append(payload)

    def query(self, **payload):
        self.query_calls.append(payload)
        return {
            "ids": [["chunk-1"]],
            "documents": [["Stored chunk"]],
            "metadatas": [[{"source_id": "faq"}]],
            "distances": [[0.12]],
        }


class FakeClient:
    def __init__(self, path: str) -> None:
        self.path = path
        self.collection = FakeCollection()

    def get_collection(self, name: str):
        return self.collection

    def get_or_create_collection(self, name: str):
        return self.collection


@pytest.mark.asyncio
async def test_chroma_repository_upsert_and_search(monkeypatch):
    monkeypatch.setattr("app.repositories.vector_store_repository.chromadb.PersistentClient", FakeClient)

    repository = ChromaVectorStoreRepository("./.chroma")
    await repository.upsert_texts(
        "knowledge_base",
        ["chunk-1"],
        ["Stored chunk"],
        [[1.0, 2.0]],
        [{"source_id": "faq"}],
    )

    results = await repository.similarity_search_by_vector("knowledge_base", [1.0, 2.0], k=1)

    assert repository._client.collection.upserts[0]["ids"] == ["chunk-1"]
    assert results == [
        VectorSearchResult(
            id="chunk-1",
            document="Stored chunk",
            metadata={"source_id": "faq"},
            distance=0.12,
        )
    ]
