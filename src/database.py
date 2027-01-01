import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, inspect

from src.config import DATABASE_PATH


class Database:
    def __init__(self, db_path=None, db_url=None):
        self.db_path = Path(db_path or DATABASE_PATH).resolve()
        database_url = db_url or f"sqlite:///{self.db_path}"
        self.engine = create_engine(database_url)

    def extract_schema(self):
        inspector = inspect(self.engine)
        schema = {}

        for table in inspector.get_table_names():
            columns = inspector.get_columns(table)
            schema[table] = [col["name"] for col in columns]

        return json.dumps(schema)

    def execute_query(self, query):
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be a non-empty SELECT statement.")

        query_start = query.lstrip()
        while True:
            if query_start.startswith("--"):
                query_start = query_start.partition("\n")[2].lstrip()
            elif query_start.startswith("/*"):
                comment_end = query_start.find("*/", 2)
                if comment_end == -1:
                    raise ValueError("Query contains an unterminated comment.")
                query_start = query_start[comment_end + 2:].lstrip()
            else:
                break

        first_keyword = re.match(r"[A-Za-z]+", query_start)

        if not first_keyword or first_keyword.group(0).upper() not in {
            "SELECT",
            "WITH",
        }:
            raise ValueError("Only SELECT queries are allowed.")

        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("PRAGMA query_only = ON")
            conn.set_authorizer(self._read_only_authorizer)

            cursor = conn.execute(query)

            if cursor.description is None:
                raise ValueError("Query must return a result set.")

            columns = [col[0] for col in cursor.description]
            results = cursor.fetchall()

            return pd.DataFrame(results, columns=columns)

    @staticmethod
    def _read_only_authorizer(action, *_):
        denied_actions = {
            sqlite3.SQLITE_ALTER_TABLE,
            sqlite3.SQLITE_ANALYZE,
            sqlite3.SQLITE_ATTACH,
            sqlite3.SQLITE_CREATE_INDEX,
            sqlite3.SQLITE_CREATE_TABLE,
            sqlite3.SQLITE_CREATE_TEMP_INDEX,
            sqlite3.SQLITE_CREATE_TEMP_TABLE,
            sqlite3.SQLITE_CREATE_TEMP_TRIGGER,
            sqlite3.SQLITE_CREATE_TEMP_VIEW,
            sqlite3.SQLITE_CREATE_TRIGGER,
            sqlite3.SQLITE_CREATE_VIEW,
            sqlite3.SQLITE_DELETE,
            sqlite3.SQLITE_DETACH,
            sqlite3.SQLITE_DROP_INDEX,
            sqlite3.SQLITE_DROP_TABLE,
            sqlite3.SQLITE_DROP_TEMP_INDEX,
            sqlite3.SQLITE_DROP_TEMP_TABLE,
            sqlite3.SQLITE_DROP_TEMP_TRIGGER,
            sqlite3.SQLITE_DROP_TEMP_VIEW,
            sqlite3.SQLITE_DROP_TRIGGER,
            sqlite3.SQLITE_DROP_VIEW,
            sqlite3.SQLITE_INSERT,
            sqlite3.SQLITE_PRAGMA,
            sqlite3.SQLITE_REINDEX,
            sqlite3.SQLITE_TRANSACTION,
            sqlite3.SQLITE_UPDATE,
        }

        return (
            sqlite3.SQLITE_DENY
            if action in denied_actions
            else sqlite3.SQLITE_OK
        )
