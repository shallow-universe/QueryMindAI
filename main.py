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