import json
import sqlite3
from contextlib import closing

import pandas as pd
from sqlalchemy import create_engine, inspect

from src.config import DATABASE_PATH, DATABASE_URL


class Database:
    def __init__(self, db_path=DATABASE_PATH, db_url=DATABASE_URL):
        self.db_path = db_path
        self.engine = create_engine(db_url)

    def extract_schema(self):
        inspector = inspect(self.engine)
        schema = {}

        for table in inspector.get_table_names():
            columns = inspector.get_columns(table)
            schema[table] = [col["name"] for col in columns]

        return json.dumps(schema)

    def execute_query(self, query):
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("PRAGMA query_only = ON")

            cursor = conn.execute(query)

            if cursor.description is None:
                raise ValueError("Query must return a result set.")

            columns = [col[0] for col in cursor.description]
            results = cursor.fetchall()

            return pd.DataFrame(results, columns=columns)