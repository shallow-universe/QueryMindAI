#Step1: Extract Schema
from sqlalchemy import create_engine, inspect
import json
import re
import sqlite3
import pandas as pd

db_url = "sqlite:///amazon.db"

def extract_schema(db_url):
    engine = create_engine(db_url)
    inspector = inspect(engine)
    schema = {}

    for table_name in inspector.get_table_names():
        columns = inspector.get_columns(table_name)
        schema[table_name] = [col['name'] for col in columns]
    return json.dumps(schema)


#Step2: Text to SQL (DeepSeek with Ollama)
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import OllamaLLM



def text_to_sql(schema, user_prompt):

    SYSTEM_PROMPT = """
    You are an expert SQL generator.

    Your task is to convert natural language questions into
    valid SQL queries.
    
    Given a database schema and a user prompt, generate a valid SQL query that answers the prompt. 
    Only use the tables and columns provided in the schema. ALWAYS ensure the SQL syntax is correct and avoid using any unsupported features. 
    Output only the SQL as your response will be directly used to query data from the database. No preamble please. Do not use <think> tags.

    Return ONLY executable SQL
    
    STRICT RULES:

    1. The database engine is SQLite3.
    2. The provided schema is the ONLY source of truth.
    3. Use ONLY tables present in the provided schema.
    4. Use ONLY columns present in the provided schema.
    5. Never assume a table or column exists.
    6. Determine JOIN conditions using the available schema.
    7. Use SQLite3-compatible SQL syntax exclusively.
    8. Do not use MySQL or PostgreSQL functions.
    9. For date extraction, use SQLite strftime().
    10. For current date, use date('now').
    11. For current date and time, use datetime('now').
    12. Use || for string concatenation.
    13. Use SQLite-compatible aggregate functions.
    14. Generate only SELECT or WITH queries.
    15. Never generate INSERT, UPDATE, DELETE, DROP,
        ALTER, CREATE, or other modification statements.
    16. Return ONLY the SQL query.
    17. Do not include explanations or Markdown code blocks.
    18. If the question cannot be answered using the schema,
        return: SELECT 'Cannot answer using the available schema'
    19. Use only tables and columns provided in the schema.
    20. Generate SQLite-compatible SQL only.
    21. Generate only SELECT or WITH queries.
    22. Never generate INSERT, UPDATE, DELETE, DROP, ALTER, or CREATE.
    23. Use correct JOIN conditions based on the schema.
    24. Use SQLite date functions such as strftime().
    25. Do not include explanations, descriptions, comments, or reasoning.
    26. Do not include Markdown code fences.
    27. Do not add text before or after the SQL query.
    28. Your entire response must contain only executable SQL.
    
    Always validate table names, column names, functions,
    and SQL syntax against SQLite3.

    DATE AND AGGREGATION RULES:

    1. When a question asks for sales during a period,
    filter using the order date column, if available.
    2. Do not use customer join_date to calculate sales by year.
    3. For 2026, use:
    order_date >= '2026-01-01'
    AND order_date < '2027-01-01'
    4. Always ensure date range conditions are in chronological order.
    5. For SUM(), use COALESCE(SUM(column), 0) when appropriate.
    6. Do not add unnecessary JOIN operations.
    7. Use only date columns actually present in the schema.

    Return ONLY the SQL query. Remove additional text from before and after the query.
    
    """

    prompt_template = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("user", """
        DATABASE SCHEMA:
        {schema}

        USER QUESTION:
        {user_prompt}

        Generate the SQLite3 query:
        """)
    ])

    model = OllamaLLM(
        #model="deepseek-coder:1.3b",
        model="qwen3:1.7b",
        temperature=0
    )

    chain = prompt_template | model

    raw_response = chain.invoke({
        "schema": schema,
        "user_prompt": user_prompt
    })

    cleaned_response = re.sub(
        r"<think>.*?</think>",
        "",
        raw_response,
        flags=re.DOTALL
    )

    cleaned_response = re.sub(
        r"```(?:sql)?|```",
        "",
        cleaned_response,
        flags=re.IGNORECASE
    ).strip()

    return cleaned_response

def get_data_from_database(prompt):
    schema = extract_schema(db_url)
    sql_query = text_to_sql(schema, prompt)
    conn = sqlite3.connect("amazon.db")

    try:
        conn.execute("PRAGMA query_only = ON")

        # Validate generated SQL
        conn.execute("EXPLAIN QUERY PLAN " + sql_query)

        cursor = conn.cursor()
        cursor.execute(sql_query)

        # Extract column names
        columns = [description[0] for description in cursor.description]

        # Fetch query results
        results = cursor.fetchall()

        # Convert results into DataFrame
        results_df = pd.DataFrame(results, columns=columns)

        print("USER QUESTION:", prompt)
        print("GENERATED SQL:", sql_query)
        print("QUERY RESULTS:", results)

        # Always return exactly two values
        return sql_query, results_df

    except Exception as e:
        print("SQL EXECUTION ERROR:", e)
        return sql_query, f"SQL Error: {str(e)}"

    finally:
        conn.close()


# def text_to_sql(schema, prompt):
#     SYSTEM_PROMPT = """
#     You are an expert SQL generator. Given a database schema and a user prompt, generate a valid SQL query that answers the prompt. 
#     Only use the tables and columns provided in the schema. ALWAYS ensure the SQL syntax is correct and avoid using any unsupported features. 
#     Output only the SQL as your response will be directly used to query data from the database. No preamble please. Do not use <think> tags.
#     """

#     prompt_template = ChatPromptTemplate.from_messages([
#         ("system", SYSTEM_PROMPT),
#         ("user", "Schema:\n{schema}\n\nQuestion: {user_prompt}\n\nSQL Query:")
#     ])

#     #model = OllamaLLM(model="deepseek-r1:8b", temperature=0) #Use any other model if you want
#     model = OllamaLLM(model="deepseek-coder:1.3b", temperature=0) #Use any other model if you want

#     chain = prompt_template | model

#     raw_response = chain.invoke({"schema": schema, "user_prompt": prompt})
#     cleaned_response = re.sub(r"<think>.*?</think>", "", raw_response, flags=re.DOTALL)
#     return cleaned_response.strip()



# def get_data_from_database(prompt):
#     schema = extract_schema(db_url)
#     sql_query = text_to_sql(schema, prompt)
#     conn = sqlite3.connect("amazon.db")
#     cursor = conn.cursor()
#     res = cursor.execute(sql_query)
#     results = res.fetchall()
#     conn.close()
    
#     print("USER QUESTION:", prompt)
#     print("GENERATED SQL:", sql_query)
#     print("QUERY RESULTS:", results)
    
#     return results
