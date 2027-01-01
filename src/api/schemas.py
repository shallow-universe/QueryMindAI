from typing import Any

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="Natural-language question about the database",
        examples=["Show the first 5 products"],
    )

    model_name: str | None = Field(
        default=None,
        description="Ollama model to use for SQL generation",
    )


class QueryResponse(BaseModel):
    question: str
    model_name: str
    generated_sql: str
    results: list[dict[str, Any]]


class ModelListResponse(BaseModel):
    models: list[str]
    default_model: str


class HealthResponse(BaseModel):
    status: str