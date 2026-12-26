import json

from src.database import Database


def test_extract_schema():
    db = Database()
    schema = json.loads(db.extract_schema())

    assert isinstance(schema, dict)
    assert len(schema) > 0


def test_execute_query():
    db = Database()
    result = db.execute_query("SELECT 1 AS test")

    assert result.iloc[0]["test"] == 1