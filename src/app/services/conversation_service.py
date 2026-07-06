"""Conversation lifecycle and message handling service."""

from __future__ import annotations

from dataclasses import dataclass

from app.integrations.meta_whatsapp_client import MetaWhatsAppClient
from app.integrations.openai_client import OpenAIClient
from app.repositories.conversation_repository import ConversationRepository
from app.schemas.webhook import WhatsAppMessage, WebhookPayload
from app.services.rag_service import ConversationTurn, RAGService


@dataclass(slots=True, frozen=True)
class ProcessedMessage:
	"""Result of processing an inbound WhatsApp message."""

	sender: str
	answer: str


class ConversationService:
	"""Coordinate conversation history, retrieval, LLM generation, and reply delivery."""

	def __init__(
		self,
		conversation_repository: ConversationRepository,
		rag_service: RAGService,
		openai_client: OpenAIClient,
		meta_whatsapp_client: MetaWhatsAppClient,
		*,
		history_limit: int = 10,
	) -> None:
		self._conversation_repository = conversation_repository
		self._rag_service = rag_service
		self._openai_client = openai_client
		self._meta_whatsapp_client = meta_whatsapp_client
		self._history_limit = history_limit

	async def handle_webhook(self, payload: WebhookPayload) -> list[ProcessedMessage]:
		"""Process all inbound text messages from a webhook payload."""

		processed_messages: list[ProcessedMessage] = []
		for message in self._extract_messages(payload):
			processed_message = await self._process_message(message)
			if processed_message is not None:
				processed_messages.append(processed_message)
		return processed_messages

	async def _process_message(self, message: WhatsAppMessage) -> ProcessedMessage | None:
		if message.text is None:
			return None

		text = message.text.body.strip()
		if not text:
			return None

		sender = message.from_
		history = await self._conversation_repository.get_recent_history(sender, limit=self._history_limit)
		prompt_bundle = await self._rag_service.build_prompt(text, history)
		answer = await self._openai_client.generate_text(prompt_bundle.prompt)

		await self._conversation_repository.append_message(sender, "user", text)
		await self._conversation_repository.append_message(sender, "assistant", answer)
		await self._meta_whatsapp_client.send_text_message(sender, answer)

		return ProcessedMessage(sender=sender, answer=answer)

	def _extract_messages(self, payload: WebhookPayload) -> list[WhatsAppMessage]:
		messages: list[WhatsAppMessage] = []
		for entry in payload.entry:
			for change in entry.changes:
				messages.extend(change.value.messages)
		return messages

