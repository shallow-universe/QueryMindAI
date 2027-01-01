from src.database import Database
from src.llm import SQLGenerator


class QueryService:
    def __init__(self, database=None, generator=None):
        self.database = database or Database()
        self.generator = generator or SQLGenerator()

    # def process_question(self, question):
    #     schema = self.database.extract_schema()

    #     sql_query = self.generator.generate(
    #         schema,
    #         question
    #     )

    #     results = self.database.execute_query(sql_query)

    #     return sql_query, results

    def process_question(self, question):
        schema = self.database.extract_schema()

        sql_query = self.generator.generate(
            schema,
            question
        )

        dataframe = self.database.execute_query(sql_query)

        results = dataframe.to_dict(orient="records")

        return sql_query, results
