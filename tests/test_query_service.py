
import pandas as pd

from src.query_service import QueryService


class FakeDatabase:

    def extract_schema(self):
        return "products(id, name)"

    def execute_query(self, query):
        return pd.DataFrame([
            {"id": 1, "name": "Laptop"}
        ])


class FakeGenerator:

    def __init__(self):
        self.received_schema = None
        self.received_question = None

    def generate(self, schema, question):
        self.received_schema = schema
        self.received_question = question

        return "SELECT * FROM products;"


def test_query_service_dependency_injection():

    database = FakeDatabase()
    generator = FakeGenerator()

    service = QueryService(
        database=database,
        generator=generator
    )

    sql, results = service.process_question(
        "Show all products"
    )

    assert sql == "SELECT * FROM products;"

    assert results == [
        {"id": 1, "name": "Laptop"}
    ]

    assert generator.received_schema == "products(id, name)"

    assert generator.received_question == "Show all products"
