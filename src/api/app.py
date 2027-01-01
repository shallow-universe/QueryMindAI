from fastapi import FastAPI, HTTPException

from src.config import DEFAULT_MODEL
from src.llm import get_available_models
from src.api.dependencies import get_query_service
from src.api.schemas import (
    HealthResponse,
    ModelListResponse,
    QueryRequest,
    QueryResponse,
)

app = FastAPI(
    title="QueryMindAI API",
    description="Natural Language to SQL API",
    version="0.1.0",
)


@app.get("/")
def root():
    return {
        "message": "Welcome to QueryMindAI API",
        "status": "running",
    }


@app.get("/health", response_model=HealthResponse)
def health_check():
    return {"status": "healthy"}


@app.get("/models", response_model=ModelListResponse)
def list_models():
    try:
        models = get_available_models()

        if not models:
            raise HTTPException(
                status_code=503,
                detail="No Ollama models are installed.",
            )

        default_model = (
            DEFAULT_MODEL if DEFAULT_MODEL in models else models[0]
        )

        return {
            "models": models,
            "default_model": default_model,
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Unable to retrieve models: {error}",
        ) from error


@app.post("/query", response_model=QueryResponse)
def generate_query(request: QueryRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=422,
            detail="Question cannot be empty.",
        )

    service = get_query_service(request.model_name)

    try:
        sql, results = service.process_question(question)

        return {
            "question": question,
            "model_name": service.generator.model_name,
            "generated_sql": sql,
            "results": results,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to process query: {error}",
        ) from error