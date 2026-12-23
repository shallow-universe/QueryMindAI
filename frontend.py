
# Step 3: Professional Streamlit Frontend

import streamlit as st
import pandas as pd
from main import get_data_from_database

# Page configuration
st.set_page_config(
    page_title="QueryMind AI",
    page_icon="🤖",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        background-color: #f8fafc;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .main-title {
        font-size: 36px;
        font-weight: 700;
        color: #2563eb;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #64748b;
        font-size: 16px;
        margin-bottom: 25px;
    }

    .result-card {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        margin-bottom: 15px;
    }

    div.stButton > button {
        width: 100%;
        border-radius: 8px;
        height: 45px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# Header
st.markdown(
    '<div class="main-title">🤖 QueryMind AI </div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Transform natural language into SQL queries and actionable insights.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# Query input
st.subheader("Ask Your Data")

user_query = st.text_area(
    "Enter your question",
    placeholder="Example: What are the total sales in 2026?",
    height=100
)

analyze_button = st.button("🔍 Analyze Data", type="primary")


# Execute query
if analyze_button:

    if not user_query.strip():
        st.warning("Please enter a question to analyze.")

    else:

        try:
            with st.spinner("🤖 Understanding your question and querying the database..."):

                # Call backend only ONCE
                sql_query, database_response = get_data_from_database(
                    user_query
                )

            st.success("Analysis completed successfully!")

            st.divider()

            # Display generated SQL
            st.subheader("📝 Generated SQL Query")

            with st.expander("View SQL Query", expanded=True):
                st.code(sql_query, language="sql")

            # Display query results
            st.subheader("📊 Query Results")

            # if isinstance(database_response, str):

            #     st.error(database_response)

            # elif not database_response:

            #     st.info("No records found for your query.")

            # else:

            #     # Handle pandas DataFrame
            #     if isinstance(database_response, pd.DataFrame):
            #         df = database_response

            #     else:
            #         # Support tuple/list results returned by backend
            #         df = pd.DataFrame(database_response)

            #     # Single numeric result -> KPI
            #     if (
            #         df.shape == (1, 1)
            #         and pd.api.types.is_numeric_dtype(df.iloc[:, 0])
            #     ):
            #         value = df.iloc[0, 0]

            #         st.metric(
            #             label=df.columns[0].replace("_", " ").title(),
            #             value=f"{value:,.2f}"
            #         )

            #     else:
            #         st.dataframe(
            #             df,
            #             use_container_width=True,
            #             hide_index=True
            #         )

            #         st.caption(
            #             f"Returned {len(df)} records."
            #         )

            #     # Download results
            #     csv_data = df.to_csv(index=False).encode("utf-8")

            #     st.download_button(
            #         label="⬇️ Download Results as CSV",
            #         data=csv_data,
            #         file_name="analysis_results.csv",
            #         mime="text/csv"
            #     )


            if isinstance(database_response, str):

                st.error(database_response)

            elif database_response.empty:

                st.info("No records found for your query.")

            else:

                df = database_response

                # Single numeric result -> KPI
                if (
                    df.shape == (1, 1)
                    and pd.api.types.is_numeric_dtype(df.iloc[:, 0])
                ):
                    value = df.iloc[0, 0]

                    st.metric(
                        label=df.columns[0].replace("_", " ").title(),
                        value=f"{value:,.2f}"
                    )

                else:
                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.caption(f"Returned {len(df)} records.")

                # Download results
                csv_data = df.to_csv(index=False).encode("utf-8")

                st.download_button(
                    label="⬇️ Download Results as CSV",
                    data=csv_data,
                    file_name="analysis_results.csv",
                    mime="text/csv"
                )


        except Exception as e:
            st.error("Unable to complete the analysis.")
            st.exception(e)


# Footer
st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#94a3b8; font-size:13px;">
        QueryMind AI | Powered by LangChain, Ollama & SQLite
    </div>
    """,
    unsafe_allow_html=True
)
