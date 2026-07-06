"""OpenAI client adapter."""

from __future__ import annotations

from typing import Sequence

from openai import AsyncOpenAI

from app.core.exceptions import ExternalServiceError


class OpenAIClient:
	"""Async adapter around OpenAI chat and embedding endpoints."""

	def __init__(
		self,
		api_key: str,
		*,
		chat_model: str = "gpt-4o-mini",
		embedding_model: str = "text-embedding-3-small",
	) -> None:
		self._client = AsyncOpenAI(api_key=api_key)
		self._chat_model = chat_model
		self._embedding_model = embedding_model

	async def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
		"""Return embeddings for a batch of documents."""

		try:
			response = await self._client.embeddings.create(model=self._embedding_model, input=list(texts))
		except Exception as exc:  # noqa: BLE001
			raise ExternalServiceError("Failed to create document embeddings") from exc

		return [list(item.embedding) for item in response.data]

	async def embed_query(self, text: str) -> list[float]:
		"""Return an embedding for a single query string."""

		embeddings = await self.embed_documents([text])
		return embeddings[0] if embeddings else []

	async def generate_text(self, prompt: str) -> str:
		"""Generate a chat completion from a single prompt string."""

		try:
			response = await self._client.chat.completions.create(
				model=self._chat_model,
				messages=[{"role": "user", "content": prompt}],
			)
		except Exception as exc:  # noqa: BLE001
			raise ExternalServiceError("Failed to generate chat completion") from exc

		choice = response.choices[0] if response.choices else None
		content = choice.message.content if choice and choice.message.content else ""
		return content
