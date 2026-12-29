import re
import ollama

from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import OllamaLLM

from src.config import DEFAULT_MODEL, MODEL_TEMPERATURE


SYSTEM_PROMPT = """
You are an expert SQLite query generator.

Convert the user's natural-language question into SQL.

Rules:
- Use only tables and columns from the provided schema.
- Generate SQLite-compatible SQL.
- Generate only read-only SELECT queries.
- Use appropriate JOIN conditions.
- Do not modify database records.
- Return only SQL without explanations or Markdown.
- If the question cannot be answered using the schema,
  return SELECT 'Cannot answer using the available schema'.
"""


def get_available_models():
    """
    Retrieve locally installed Ollama models.

    Returns:
        list[str]: Sorted list of available model names.
    """
    response = ollama.list()

    models = (
        response.models
        if hasattr(response, "models")
        else response.get("models", [])
    )

    model_names = []

    for model in models:
        if isinstance(model, dict):
            name = model.get("model") or model.get("name")
        else:
            name = (
                getattr(model, "model", None)
                or getattr(model, "name", None)
            )

        if name:
            model_names.append(name)

    return sorted(set(model_names))


class SQLGenerator:
    def __init__(self, model_name=DEFAULT_MODEL):
        self.model_name = model_name

        self.model = OllamaLLM(
            model=model_name,
            temperature=MODEL_TEMPERATURE
        )

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("user", "Schema:\n{schema}\n\nQuestion:\n{question}")
        ])

        self.chain = self.prompt | self.model

    def generate(self, schema, question):
        response = self.chain.invoke({
            "schema": schema,
            "question": question
        })

        response = re.sub(
            r"<think>.*?</think>",
            "",
            response,
            flags=re.DOTALL
        )

        response = re.sub(
            r"```(?:sql)?|```",
            "",
            response,
            flags=re.IGNORECASE
        )

        return response.strip()
