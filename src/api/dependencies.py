from fastapi import HTTPException

from src.config import DEFAULT_MODEL
from src.llm import SQLGenerator, get_available_models
from src.query_service import QueryService


def get_query_service(model_name: str | None = None) -> QueryService:
    try:
        available_models = get_available_models()

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Unable to connect to Ollama: {error}",
        ) from error

    if not available_models:
        raise HTTPException(
            status_code=503,
            detail="No Ollama models are installed.",
        )

    selected_model = model_name or (
        DEFAULT_MODEL
        if DEFAULT_MODEL in available_models
        else available_models[0]
    )

    if selected_model not in available_models:
        raise HTTPException(
            status_code=400,
            detail=f"Model '{selected_model}' is not installed.",
        )

    try:
        generator = SQLGenerator(model_name=selected_model)
        service = QueryService(generator=generator)

        return service

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to initialize query service: {error}",
        ) from error