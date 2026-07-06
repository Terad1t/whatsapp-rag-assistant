"""Knowledge-base ingestion service."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Protocol, Sequence

from app.repositories.vector_store_repository import VectorStoreRepository


@dataclass(slots=True, frozen=True)
class SourceDocument:
	"""Single source document to be indexed into the vector store."""

	source_id: str
	text: str
	metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True, frozen=True)
class IngestionChunk:
	"""Chunk created from a source document."""

	chunk_id: str
	text: str
	metadata: dict[str, Any]


class EmbeddingProvider(Protocol):
	"""Text embedding contract used by ingestion and retrieval services."""

	async def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
		"""Return embeddings for a batch of documents."""

	async def embed_query(self, text: str) -> list[float]:
		"""Return an embedding for a single query string."""


class IngestionService:
	"""Chunk and index knowledge-base documents into the vector store."""

	def __init__(
		self,
		vector_store_repository: VectorStoreRepository,
		embedding_provider: EmbeddingProvider,
		*,
		collection_name: str = "knowledge_base",
		chunk_size: int = 1000,
		chunk_overlap: int = 150,
	) -> None:
		if chunk_size <= 0:
			raise ValueError("chunk_size must be greater than zero")
		if chunk_overlap < 0:
			raise ValueError("chunk_overlap cannot be negative")
		if chunk_overlap >= chunk_size:
			raise ValueError("chunk_overlap must be smaller than chunk_size")

		self._vector_store_repository = vector_store_repository
		self._embedding_provider = embedding_provider
		self._collection_name = collection_name
		self._chunk_size = chunk_size
		self._chunk_overlap = chunk_overlap

	async def ingest_documents(self, documents: Sequence[SourceDocument]) -> int:
		"""Chunk and index a batch of knowledge-base documents."""

		chunks = self._build_chunks(documents)
		if not chunks:
			return 0

		embeddings = await self._embedding_provider.embed_documents([chunk.text for chunk in chunks])
		await self._vector_store_repository.upsert_texts(
			self._collection_name,
			[chunk.chunk_id for chunk in chunks],
			[chunk.text for chunk in chunks],
			embeddings,
			[chunk.metadata for chunk in chunks],
		)
		return len(chunks)

	async def ingest_text(
		self,
		source_id: str,
		text: str,
		*,
		metadata: Mapping[str, Any] | None = None,
	) -> int:
		"""Convenience wrapper for ingesting a single text source."""

		document = SourceDocument(source_id=source_id, text=text, metadata=dict(metadata or {}))
		return await self.ingest_documents([document])

	def _build_chunks(self, documents: Sequence[SourceDocument]) -> list[IngestionChunk]:
		chunks: list[IngestionChunk] = []
		for document in documents:
			document_chunks = self._chunk_text(document.text)
			for index, chunk_text in enumerate(document_chunks):
				chunk_metadata = {**document.metadata, "source_id": document.source_id, "chunk_index": index}
				chunk_id = f"{document.source_id}:{index}"
				chunks.append(
					IngestionChunk(
						chunk_id=chunk_id,
						text=chunk_text,
						metadata=chunk_metadata,
					)
				)
		return chunks

	def _chunk_text(self, text: str) -> list[str]:
		normalized_text = " ".join(text.split())
		if not normalized_text:
			return []

		chunks: list[str] = []
		start = 0
		text_length = len(normalized_text)

		while start < text_length:
			end = min(text_length, start + self._chunk_size)
			chunk = normalized_text[start:end].strip()
			if chunk:
				chunks.append(chunk)
			if end >= text_length:
				break
			start = max(0, end - self._chunk_overlap)
			if start == end:
				start = end + 1

		return chunks
