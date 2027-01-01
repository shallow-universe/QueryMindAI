from fastapi.testclient import TestClient

import src.api.app as api_app


client = TestClient(api_app.app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_list_models(monkeypatch):
    monkeypatch.setattr(
        api_app,
        "get_available_models",
        lambda: ["deepseek-r1:8b", "qwen3:1.7b"],
    )

    response = client.get("/models")

    assert response.status_code == 200
    assert response.json() == {
        "models": ["deepseek-r1:8b", "qwen3:1.7b"],
        "default_model": "qwen3:1.7b",
    }


def test_query_rejects_whitespace_only_question():
    response = client.post(
        "/query",
        json={"question": "   "},
    )

    assert response.status_code == 422


def test_query_returns_service_result(monkeypatch):
    class FakeGenerator:
        model_name = "test-model"

    class FakeService:
        generator = FakeGenerator()

        def process_question(self, question):
            assert question == "Show products"
            return "SELECT * FROM products", [{"id": 1}]

    monkeypatch.setattr(
        api_app,
        "get_query_service",
        lambda model_name: FakeService(),
    )

    response = client.post(
        "/query",
        json={"question": " Show products ", "model_name": "test-model"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "question": "Show products",
        "model_name": "test-model",
        "generated_sql": "SELECT * FROM products",
        "results": [{"id": 1}],
    }
