"""FastAPI dependency providers."""

from __future__ import annotations

from functools import lru_cache

from app.core.config import Settings, get_settings
from app.integrations.meta_whatsapp_client import MetaWhatsAppClient
from app.integrations.openai_client import OpenAIClient
from app.repositories.conversation_repository import InMemoryConversationRepository
from app.repositories.vector_store_repository import ChromaVectorStoreRepository, VectorStoreRepository
from app.services.conversation_service import ConversationService
from app.services.ingestion_service import EmbeddingProvider
from app.services.rag_service import RAGService


def provide_settings() -> Settings:
	"""Expose cached application settings to FastAPI dependencies."""

	return get_settings()


@lru_cache(maxsize=1)
def provide_vector_store_repository() -> VectorStoreRepository:
	"""Return the vector store repository singleton."""

	settings = provide_settings()
	return ChromaVectorStoreRepository(settings.chroma_persist_directory)


@lru_cache(maxsize=1)
def provide_embedding_provider() -> EmbeddingProvider:
	"""Return the OpenAI embedding provider singleton."""

	settings = provide_settings()
	return OpenAIClient(api_key=settings.openai_api_key)


@lru_cache(maxsize=1)
def provide_meta_whatsapp_client() -> MetaWhatsAppClient:
	"""Return the Meta WhatsApp API client singleton."""

	settings = provide_settings()
	return MetaWhatsAppClient(
		access_token=settings.meta_access_token,
		phone_number_id=settings.meta_phone_number_id,
	)


@lru_cache(maxsize=1)
def provide_conversation_repository() -> InMemoryConversationRepository:
	"""Return the in-memory conversation repository singleton."""

	return InMemoryConversationRepository()


@lru_cache(maxsize=1)
def provide_rag_service() -> RAGService:
	"""Return the RAG service singleton."""

	return RAGService(provide_vector_store_repository(), provide_embedding_provider())


@lru_cache(maxsize=1)
def provide_conversation_service() -> ConversationService:
	"""Return the conversation service singleton."""

	return ConversationService(
		provide_conversation_repository(),
		provide_rag_service(),
		provide_embedding_provider(),
		provide_meta_whatsapp_client(),
	)

