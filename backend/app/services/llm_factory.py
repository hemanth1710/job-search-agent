"""
Shared LLM client factory.
Routes all model calls through the LiteLLM Gateway when LLM_GATEWAY_URL is configured
(enabling centralized token/cost tracking and automatic model fallbacks),
or falls back directly to Google Gemini for local non-gateway runs.
"""
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI

from app.config import settings


def has_llm_configured() -> bool:
    """Return True if either the LLM Gateway or a direct Gemini key is configured."""
    return bool(settings.llm_gateway_url or settings.gemini_api_key)


def get_gateway_admin_base_url() -> str:
    """Strip trailing /v1 from llm_gateway_url for LiteLLM management endpoints."""
    return settings.llm_gateway_url.rstrip("/").removesuffix("/v1")


def get_chat_model(node_name: str) -> BaseChatModel:
    """Create a chat model tagged with the calling LangGraph node for usage attribution."""
    if settings.llm_gateway_url:
        return ChatOpenAI(
            model=settings.llm_gateway_model,
            base_url=settings.llm_gateway_url,
            api_key=settings.llm_gateway_api_key or "sk-litellm-master-key-dev",
            timeout=25,
            max_retries=1,
            extra_body={
                "metadata": {
                    "tags": [node_name],
                    "app": "job-search-agent",
                    "node": node_name,
                }
            },
        )

    return ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        google_api_key=settings.gemini_api_key,
        timeout=25,
        max_retries=1,
    )
