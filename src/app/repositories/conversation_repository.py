"""Conversation history repository interface and implementation entrypoint."""

from __future__ import annotations

import asyncio
from collections import defaultdict
from typing import Protocol

from app.services.rag_service import ConversationTurn


class ConversationRepository(Protocol):
	"""Persistence contract for conversation history."""

	async def get_recent_history(self, phone_number: str, *, limit: int = 10) -> list[ConversationTurn]:
		"""Return the most recent messages for a phone number."""

	async def append_message(self, phone_number: str, role: str, content: str) -> None:
		"""Persist a conversation turn."""


class InMemoryConversationRepository:
	"""Thread-safe in-memory conversation history repository for MVP use."""

	def __init__(self, max_history_size: int = 20) -> None:
		self._max_history_size = max_history_size
		self._history: dict[str, list[ConversationTurn]] = defaultdict(list)
		self._lock = asyncio.Lock()

	async def get_recent_history(self, phone_number: str, *, limit: int = 10) -> list[ConversationTurn]:
		"""Return the most recent messages for a phone number."""

		async with self._lock:
			return list(self._history.get(phone_number, []))[-limit:]

	async def append_message(self, phone_number: str, role: str, content: str) -> None:
		"""Persist a conversation turn."""

		async with self._lock:
			self._history[phone_number].append(ConversationTurn(role=role, content=content))
			self._history[phone_number] = self._history[phone_number][-self._max_history_size :]

