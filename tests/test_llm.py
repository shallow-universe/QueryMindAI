
from types import SimpleNamespace

from langchain_core.runnables import RunnableLambda

import src.llm as llm


def test_get_available_models(monkeypatch):
    """Test discovery and alphabetical sorting."""

    models = [
        SimpleNamespace(model="qwen3:1.7b"),
        SimpleNamespace(model="deepseek-r1:8b"),
        SimpleNamespace(model="qwen3:1.7b"),
    ]

    monkeypatch.setattr(
        llm.ollama,
        "list",
        lambda: SimpleNamespace(models=models)
    )

    result = llm.get_available_models()

    assert result == [
        "deepseek-r1:8b",
        "qwen3:1.7b"
    ]


def test_get_available_models_empty(monkeypatch):
    """Test discovery when no models are installed."""

    monkeypatch.setattr(
        llm.ollama,
        "list",
        lambda: SimpleNamespace(models=[])
    )

    assert llm.get_available_models() == []


def test_get_available_models_dictionary_response(monkeypatch):
    """Test compatibility with dictionary responses."""

    monkeypatch.setattr(
        llm.ollama,
        "list",
        lambda: {
            "models": [
                {"name": "qwen3:1.7b"},
                {"model": "deepseek-r1:8b"}
            ]
        }
    )

    assert llm.get_available_models() == [
        "deepseek-r1:8b",
        "qwen3:1.7b"
    ]


def test_sql_generator_initialization(monkeypatch):
    """Test initialization with a selected model."""

    initialized = {}

    def fake_ollama_llm(*, model, temperature):
        initialized["model"] = model
        initialized["temperature"] = temperature

        return RunnableLambda(lambda _: "SELECT 1")

    monkeypatch.setattr(
        llm,
        "OllamaLLM",
        fake_ollama_llm
    )

    generator = llm.SQLGenerator(
        model_name="deepseek-coder:1.3b"
    )

    assert generator.model_name == "deepseek-coder:1.3b"

    assert initialized["model"] == "deepseek-coder:1.3b"

    assert initialized["temperature"] == llm.MODEL_TEMPERATURE


def test_sql_generator_generate(monkeypatch):
    """Test SQL generation and response cleaning."""

    monkeypatch.setattr(
        llm,
        "OllamaLLM",
        lambda **kwargs: RunnableLambda(
            lambda _: "<think>Reasoning</think>\n```sql\nSELECT 1;\n```"
        )
    )

    generator = llm.SQLGenerator(
        model_name="qwen3:1.7b"
    )

    result = generator.generate(
        schema="products(id, name)",
        question="Show all products"
    )

    assert result == "SELECT 1;"