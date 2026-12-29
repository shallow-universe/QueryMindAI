import streamlit as st

from src.config import DEFAULT_MODEL
from src.llm import SQLGenerator, get_available_models
from src.query_service import QueryService


st.set_page_config(
    page_title="QueryMindAI",
    layout="wide"
)

st.title("QueryMindAI")
st.write("Ask questions about your database in natural language.")


# Cache model discovery briefly to avoid repeated Ollama API calls.
@st.cache_data(ttl=30)
def load_available_models():
    return get_available_models()


# Create a separate cached service for each selected model.
@st.cache_resource
def get_query_service(model_name):
    generator = SQLGenerator(model_name=model_name)

    return QueryService(generator=generator)


# Retrieve available Ollama models.
try:
    available_models = load_available_models()

except Exception as error:
    st.error(
        "Unable to connect to Ollama. "
        "Please ensure the Ollama service is running."
    )
    st.caption(str(error))
    st.stop()


if not available_models:
    st.warning(
        "No Ollama models found. "
        "Please install a model using 'ollama pull'."
    )
    st.stop()


# Model selection.
default_index = (
    available_models.index(DEFAULT_MODEL)
    if DEFAULT_MODEL in available_models
    else 0
)

selected_model = st.selectbox(
    "Select Ollama Model",
    options=available_models,
    index=default_index
)


# Initialize service using selected model.
try:
    service = get_query_service(selected_model)

except Exception as error:
    st.error(f"Unable to initialize selected model: {error}")
    st.stop()


# User query input.
question = st.text_area(
    "Enter your question",
    placeholder="Show the first 5 products"
)


if st.button("Generate Query"):

    if not question.strip():
        st.warning("Please enter a question.")

    else:
        try:
            with st.spinner(
                f"Generating query using {selected_model}..."
            ):
                sql, results = service.process_question(question)

            st.subheader("Generated SQL")
            st.code(sql, language="sql")

            st.subheader("Query Results")
            st.dataframe(
                results,
                use_container_width=True
            )

        except Exception as error:
            st.error(
                f"Unable to process query: {error}"
            )
