from __future__ import annotations

from pydantic import BaseModel


class ChatMessage(BaseModel):
	role: str
	content: str


class AssistantReply(BaseModel):
	answer: str

