import pytest
from pydantic import ValidationError

from mini_estimator import llm
from mini_estimator.llm import LLMSettings, UnknownProviderError, get_chat_model


def test_defaults_when_the_environment_is_empty():
    settings = LLMSettings.from_env({})
    assert (settings.provider, settings.model) == ("ollama", "qwen3.5:9b")
    assert (settings.temperature, settings.context_tokens, settings.thinking) == (0, 8192, False)


def test_the_model_changes_with_one_variable():
    settings = LLMSettings.from_env({"LLM_MODEL": "bigger-model:70b"})
    assert settings == LLMSettings(model="bigger-model:70b")


def test_every_setting_can_come_from_the_environment():
    env = {
        "LLM_PROVIDER": "other",
        "LLM_MODEL": "m",
        "LLM_TEMPERATURE": "0.5",
        "LLM_CONTEXT_TOKENS": "32768",
        "LLM_THINKING": "true",
    }
    assert LLMSettings.from_env(env) == LLMSettings(
        provider="other", model="m", temperature=0.5, context_tokens=32768, thinking=True
    )


def test_an_empty_variable_means_the_default():
    assert LLMSettings.from_env({"LLM_MODEL": "", "LLM_TEMPERATURE": ""}) == LLMSettings()


def test_an_invalid_value_fails_early():
    with pytest.raises(ValidationError):
        LLMSettings.from_env({"LLM_CONTEXT_TOKENS": "a lot"})


def test_the_provider_receives_the_settings(monkeypatch):
    monkeypatch.setitem(llm.PROVIDERS, "fake", lambda settings: f"model {settings.model}")
    assert get_chat_model(LLMSettings(provider="fake", model="x")) == "model x"


def test_an_unknown_provider_lists_the_available_ones():
    with pytest.raises(UnknownProviderError, match="ollama"):
        get_chat_model(LLMSettings(provider="nope"))


def test_ollama_gets_our_settings(monkeypatch):
    received = {}
    monkeypatch.setattr(llm, "ChatOllama", lambda **kwargs: received.update(kwargs))
    get_chat_model(LLMSettings(model="x", context_tokens=1000, thinking=True, seed=7))
    assert received["seed"] == 7
    assert (received["model"], received["num_ctx"], received["reasoning"]) == ("x", 1000, True)
