from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class WhatsAppText(BaseModel):
	model_config = ConfigDict(populate_by_name=True)

	body: str


class WhatsAppMessage(BaseModel):
	model_config = ConfigDict(populate_by_name=True)

	from_: str = Field(alias="from")
	id: str
	timestamp: str | None = None
	type: str
	text: WhatsAppText | None = None


class WhatsAppContactProfile(BaseModel):
	name: str | None = None


class WhatsAppContact(BaseModel):
	profile: WhatsAppContactProfile | None = None
	wa_id: str | None = None


class WebhookValue(BaseModel):
	messaging_product: str | None = None
	metadata: dict[str, Any] = Field(default_factory=dict)
	contacts: list[WhatsAppContact] = Field(default_factory=list)
	messages: list[WhatsAppMessage] = Field(default_factory=list)


class WebhookChange(BaseModel):
	field: str
	value: WebhookValue


class WebhookEntry(BaseModel):
	id: str
	changes: list[WebhookChange] = Field(default_factory=list)


class WebhookPayload(BaseModel):
	object: str
	entry: list[WebhookEntry] = Field(default_factory=list)

