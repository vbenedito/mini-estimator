"""The only module that knows which LLM we use (ADR 0002).

The rest of the code asks for get_chat_model() and gets LangChain's common chat interface back.

Change the model:    edit LLM_MODEL in .env. No code change.
Change the provider: write one _build_* function, add it to PROVIDERS, set LLM_PROVIDER in .env.
"""

import os
from collections.abc import Callable, Mapping

from langchain_core.language_models import BaseChatModel
from langchain_ollama import ChatOllama
from pydantic import BaseModel, ConfigDict, Field


class LLMSettings(BaseModel):
    """Everything that defines how we call the LLM. Defaults: ADR 0002, ADR 0007 and ADR 0013."""

    model_config = ConfigDict(frozen=True)

    provider: str = "ollama"
    model: str = "qwen3.5:9b"
    temperature: float = Field(default=0, ge=0, le=2)  # 0 = least variation between runs
    context_tokens: int = Field(default=8192, gt=0)  # fixed, so a long run is not cut silently
    thinking: bool = False  # off for latency (ADR 0002)
    seed: int | None = None  # with temperature > 0, the same seed repeats the same random choices

    @classmethod
    def from_env(cls, env: Mapping[str, str] = os.environ) -> "LLMSettings":
        """Read LLM_PROVIDER, LLM_MODEL, LLM_TEMPERATURE... Unset or empty means the default."""
        values = {name: env.get(f"LLM_{name.upper()}") for name in cls.model_fields}
        return cls.model_validate({name: value for name, value in values.items() if value})


class UnknownProviderError(RuntimeError):
    def __init__(self, provider: str) -> None:
        super().__init__(f"Unknown LLM_PROVIDER {provider!r}. Available: {', '.join(PROVIDERS)}.")


def _build_ollama(settings: LLMSettings) -> BaseChatModel:
    return ChatOllama(
        model=settings.model,
        temperature=settings.temperature,
        num_ctx=settings.context_tokens,
        reasoning=settings.thinking,
        seed=settings.seed,
        base_url=os.getenv("OLLAMA_HOST") or None,
        validate_model_on_init=True,  # a model that was not pulled fails here, not mid-run
    )


PROVIDERS: dict[str, Callable[[LLMSettings], BaseChatModel]] = {
    "ollama": _build_ollama,
}


def get_chat_model(settings: LLMSettings | None = None) -> BaseChatModel:
    """Build the chat model from the given settings, or from the environment."""
    settings = settings or LLMSettings.from_env()
    if settings.provider not in PROVIDERS:
        raise UnknownProviderError(settings.provider)
    return PROVIDERS[settings.provider](settings)
