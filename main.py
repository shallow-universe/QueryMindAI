import streamlit as st

from src.query_service import QueryService


st.set_page_config(
    page_title="QueryMindAI",
    layout="wide"
)

st.title("QueryMindAI")
st.write("Ask questions about your database in natural language.")


@st.cache_resource
def get_query_service():
    return QueryService()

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

service = get_query_service()

question = st.text_area(
    "Enter your question",
    placeholder="Show the first 5 products"
)

if st.button("Generate Query"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        try:
            with st.spinner("Generating and executing query..."):
                sql, results = service.process_question(question)

            st.subheader("Generated SQL")
            st.code(sql, language="sql")

            st.subheader("Query Results")
            st.dataframe(results, use_container_width=True)

        except Exception as error:
            st.error(f"Unable to process query: {error}")
