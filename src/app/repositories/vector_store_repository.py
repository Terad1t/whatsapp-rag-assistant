"""Vector store repository interface and Chroma-backed implementation."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Protocol, Sequence

import chromadb
from chromadb.errors import NotFoundError


@dataclass(slots=True, frozen=True)
class VectorSearchResult:
	"""Single similarity-search result from the vector store."""

	id: str
	document: str
	metadata: dict[str, Any]
	distance: float | None


class VectorStoreRepository(Protocol):
	"""Persistence contract for vector store operations."""

	async def upsert_texts(
		self,
		collection_name: str,
		ids: Sequence[str],
		documents: Sequence[str],
		embeddings: Sequence[Sequence[float]],
		metadatas: Sequence[Mapping[str, Any]] | None = None,
	) -> None:
		"""Insert or update vectors in a collection."""

	async def similarity_search_by_vector(
		self,
		collection_name: str,
		query_embedding: Sequence[float],
		*,
		k: int = 4,
	) -> list[VectorSearchResult]:
		"""Return the nearest vectors for a query embedding."""


class ChromaVectorStoreRepository:
	"""ChromaDB implementation of the vector store repository."""

	def __init__(self, persist_directory: str) -> None:
		self._persist_directory = Path(persist_directory)
		self._client = chromadb.PersistentClient(path=str(self._persist_directory))

	async def upsert_texts(
		self,
		collection_name: str,
		ids: Sequence[str],
		documents: Sequence[str],
		embeddings: Sequence[Sequence[float]],
		metadatas: Sequence[Mapping[str, Any]] | None = None,
	) -> None:
		"""Insert or update vectors in a collection."""

		await asyncio.to_thread(
			self._upsert_texts_sync,
			collection_name,
			ids,
			documents,
			embeddings,
			metadatas,
		)

	async def similarity_search_by_vector(
		self,
		collection_name: str,
		query_embedding: Sequence[float],
		*,
		k: int = 4,
	) -> list[VectorSearchResult]:
		"""Return the nearest vectors for a query embedding."""

		return await asyncio.to_thread(
			self._similarity_search_by_vector_sync,
			collection_name,
			query_embedding,
			k,
		)

	def _get_collection(self, collection_name: str):
		try:
			return self._client.get_collection(name=collection_name)
		except NotFoundError:
			return self._client.get_or_create_collection(name=collection_name)

	def _upsert_texts_sync(
		self,
		collection_name: str,
		ids: Sequence[str],
		documents: Sequence[str],
		embeddings: Sequence[Sequence[float]],
		metadatas: Sequence[Mapping[str, Any]] | None,
	) -> None:
		collection = self._get_collection(collection_name)
		payload: dict[str, Any] = {
			"ids": list(ids),
			"documents": list(documents),
			"embeddings": [list(embedding) for embedding in embeddings],
		}
		if metadatas is not None:
			payload["metadatas"] = [dict(metadata) for metadata in metadatas]
		collection.upsert(**payload)

	def _similarity_search_by_vector_sync(
		self,
		collection_name: str,
		query_embedding: Sequence[float],
		k: int,
	) -> list[VectorSearchResult]:
		try:
			collection = self._client.get_collection(name=collection_name)
		except NotFoundError:
			return []

		response = collection.query(
			query_embeddings=[list(query_embedding)],
			n_results=k,
			include=["documents", "metadatas", "distances"],
		)

		ids = response.get("ids", [[]])[0]
		documents = response.get("documents", [[]])[0]
		metadatas = response.get("metadatas", [[]])[0]
		distances = response.get("distances", [[]])[0]

		results: list[VectorSearchResult] = []
		for index, item_id in enumerate(ids):
			metadata = metadatas[index] if index < len(metadatas) and metadatas[index] is not None else {}
			distance = distances[index] if index < len(distances) else None
			results.append(
				VectorSearchResult(
					id=str(item_id),
					document=str(documents[index]) if index < len(documents) and documents[index] is not None else "",
					metadata=dict(metadata),
					distance=float(distance) if distance is not None else None,
				)
			)

		return results
