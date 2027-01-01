import json
import sqlite3

import pytest

from src.database import Database


@pytest.fixture
def database_path(tmp_path):
    path = tmp_path / "test.db"

    with sqlite3.connect(path) as connection:
        connection.execute("CREATE TABLE products (id INTEGER, name TEXT)")
        connection.execute("INSERT INTO products VALUES (1, 'Laptop')")

    return path


def test_extract_schema_uses_custom_database_path(database_path):
    db = Database(db_path=database_path)
    schema = json.loads(db.extract_schema())

    assert schema == {"products": ["id", "name"]}


def test_execute_query(database_path):
    db = Database(db_path=database_path)
    result = db.execute_query("SELECT name FROM products")

    assert result.to_dict(orient="records") == [{"name": "Laptop"}]


@pytest.mark.parametrize(
    "query",
    ["UPDATE products SET name = 'x'", "PRAGMA user_version"],
)
def test_execute_query_rejects_non_select_queries(database_path, query):
    db = Database(db_path=database_path)

    with pytest.raises(ValueError, match="Only SELECT queries are allowed"):
        db.execute_query(query)
