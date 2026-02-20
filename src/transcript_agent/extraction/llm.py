"""LLM provider factory for transcript extraction."""

from typing import Literal

from langchain_core.language_models import BaseChatModel

Provider = Literal["openai", "azure", "gemini", "ollama"]


def get_llm(
    provider: Provider = "openai",
    model: str | None = None,
    **kwargs,
) -> BaseChatModel:
    """Get LLM instance for the specified provider.

    Args:
        provider: LLM provider ("openai", "azure", "gemini", "ollama")
        model: Model name (uses provider default if not specified)
        **kwargs: Additional provider-specific arguments

    Returns:
        BaseChatModel instance

    Environment variables required:
        - openai: OPENAI_API_KEY
        - azure: AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT
        - gemini: GOOGLE_API_KEY
        - ollama: (none, uses local server)
    """
    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model or "gpt-4o-mini",
            **kwargs,
        )

    elif provider == "azure":
        from langchain_openai import AzureChatOpenAI

        return AzureChatOpenAI(
            azure_deployment=model or kwargs.pop("azure_deployment", "gpt-4o-mini"),
            api_version=kwargs.pop("api_version", "2024-02-15-preview"),
            **kwargs,
        )

    elif provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=model or "gemini-1.5-flash",
            **kwargs,
        )

    elif provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=model or "llama3.2",
            **kwargs,
        )

    else:
        raise ValueError(f"Unknown provider: {provider}")
