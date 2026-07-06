from __future__ import annotations

from typing import Any

import httpx

from app.core.exceptions import ExternalServiceError


class MetaWhatsAppClient:

	def __init__(
		self,
		access_token: str,
		phone_number_id: str,
		*,
		api_version: str = "v20.0",
		client: httpx.AsyncClient | None = None,
	) -> None:
		self._access_token = access_token
		self._phone_number_id = phone_number_id
		self._api_version = api_version
		self._client = client or httpx.AsyncClient(timeout=30.0)
		self._owns_client = client is None

	async def send_text_message(self, to: str, body: str) -> dict[str, Any]:
		url = f"https://graph.facebook.com/{self._api_version}/{self._phone_number_id}/messages"
		headers = {
			"Authorization": f"Bearer {self._access_token}",
			"Content-Type": "application/json",
		}
		payload = {
			"messaging_product": "whatsapp",
			"recipient_type": "individual",
			"to": to,
			"type": "text",
			"text": {"preview_url": False, "body": body},
		}

		try:
			response = await self._client.post(url, headers=headers, json=payload)
			response.raise_for_status()
		except httpx.HTTPError as exc:
			raise ExternalServiceError("Failed to send WhatsApp message") from exc

		return response.json()

	async def aclose(self) -> None:
		if self._owns_client:
			await self._client.aclose()
