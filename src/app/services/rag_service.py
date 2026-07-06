"""Retrieval-augmented generation orchestration service."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from app.repositories.vector_store_repository import VectorSearchResult, VectorStoreRepository
from app.services.ingestion_service import EmbeddingProvider


@dataclass(slots=True, frozen=True)
class ConversationTurn:
	"""Single message in a conversation history."""

	role: str
	content: str


@dataclass(slots=True, frozen=True)
class RAGPrompt:
	"""Structured RAG prompt bundle."""

	prompt: str
	context: list[VectorSearchResult]


class RAGService:
	"""Retrieve knowledge-base context and assemble the final prompt."""

	def __init__(
		self,
		vector_store_repository: VectorStoreRepository,
		embedding_provider: EmbeddingProvider,
		*,
		collection_name: str = "knowledge_base",
		top_k: int = 4,
	) -> None:
		if top_k <= 0:
			raise ValueError("top_k must be greater than zero")

		self._vector_store_repository = vector_store_repository
		self._embedding_provider = embedding_provider
		self._collection_name = collection_name
		self._top_k = top_k

	async def retrieve_context(self, question: str) -> list[VectorSearchResult]:
		"""Retrieve the most relevant knowledge-base chunks for a question."""

		query_embedding = await self._embedding_provider.embed_query(question)
		return await self._vector_store_repository.similarity_search_by_vector(
			self._collection_name,
			query_embedding,
			k=self._top_k,
		)

	async def build_prompt(
		self,
		question: str,
		history: Sequence[ConversationTurn] | None = None,
	) -> RAGPrompt:
		"""Assemble the final prompt from question, history, and retrieved context."""

		context = await self.retrieve_context(question)
		prompt = self._format_prompt(question, context, history or [])
		return RAGPrompt(prompt=prompt, context=context)

	def _format_prompt(
		self,
		question: str,
		context: Sequence[VectorSearchResult],
		history: Sequence[ConversationTurn],
	) -> str:
		instructions = (
			"You are a helpful WhatsApp assistant for a small business. "
			"Answer in the user's language, stay concise, and use the provided context first. "
			"If the context is insufficient, say that you do not have enough information and suggest human follow-up."
		)

		history_block = self._format_history(history)
		context_block = self._format_context(context)

		return (
			f"System instructions:\n{instructions}\n\n"
			f"Conversation history:\n{history_block}\n\n"
			f"Relevant knowledge-base context:\n{context_block}\n\n"
			f"User question:\n{question}\n\n"
			"Assistant answer:"
		)

	def _format_history(self, history: Sequence[ConversationTurn]) -> str:
		if not history:
			return "No previous messages."

		lines = [f"{turn.role.title()}: {turn.content}" for turn in history]
		return "\n".join(lines)

	def _format_context(self, context: Sequence[VectorSearchResult]) -> str:
		if not context:
			return "No relevant knowledge-base entries were found."

		lines: list[str] = []
		for index, item in enumerate(context, start=1):
			metadata_fragment = ", ".join(f"{key}={value}" for key, value in item.metadata.items())
			suffix = f" ({metadata_fragment})" if metadata_fragment else ""
			lines.append(f"{index}. {item.document}{suffix}")
		return "\n".join(lines)
