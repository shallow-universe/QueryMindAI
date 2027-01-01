
import httpx
import streamlit as st


API_BASE_URL = "http://127.0.0.1:8000"


st.set_page_config(
    page_title="QueryMindAI",
    layout="wide",
)

st.title("QueryMindAI")
st.write("Ask questions about your database in natural language.")


@st.cache_data(ttl=30)
def get_available_models():
    response = httpx.get(
        f"{API_BASE_URL}/models",
        timeout=10,
    )
    response.raise_for_status()

    return response.json()


# Retrieve available models from FastAPI.
try:
    model_data = get_available_models()

    available_models = model_data["models"]
    default_model = model_data["default_model"]

except httpx.HTTPStatusError as error:
    st.error(
        f"Unable to retrieve models: "
        f"{error.response.text}"
    )
    st.stop()

except httpx.RequestError:
    st.error(
        "Unable to connect to QueryMindAI API. "
        "Please ensure the FastAPI server is running."
    )
    st.stop()


# Model selection.
default_index = available_models.index(default_model)

selected_model = st.selectbox(
    "Select Ollama Model",
    options=available_models,
    index=default_index,
)


# User question.
question = st.text_area(
    "Enter your question",
    placeholder="Show the first 5 products",
)


if st.button("Generate Query"):

    if not question.strip():
        st.warning("Please enter a question.")

    else:
        try:
            with st.spinner(
                f"Generating query using {selected_model}..."
            ):
                response = httpx.post(
                    f"{API_BASE_URL}/query",
                    json={
                        "question": question,
                        "model_name": selected_model,
                    },
                    timeout=180,
                )

                response.raise_for_status()
                data = response.json()

            st.subheader("Generated SQL")
            st.code(
                data["generated_sql"],
                language="sql",
            )

            st.subheader("Query Results")
            st.dataframe(
                data["results"],
                width=True,
            )

        except httpx.HTTPStatusError as error:
            try:
                detail = error.response.json().get(
                    "detail",
                    error.response.text,
                )
            except ValueError:
                detail = error.response.text

            st.error(f"API Error: {detail}")

        except httpx.RequestError as error:
            st.error(
                f"Unable to communicate with the API: {error}"
            )
