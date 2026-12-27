
from pathlib import Path
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Zippto | Business Answers",
    page_icon="📊",
    layout="wide"
)

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
QUERIES = ROOT / "queries"

st.title("📊 Business Intelligence Answers")
st.caption("ZIPPTO NIGHT OWL | Reproducible SQL Analytics")

answer_path = REPORTS / "12_business_answers.csv"

if not answer_path.exists():
    st.error(
        "Run python src/business_questions.py first."
    )
    st.stop()

answers = pd.read_csv(answer_path)

c1, c2, c3 = st.columns(3)

c1.metric(
    "Questions Answered",
    f"{len(answers)}/12"
)

c2.metric("Query Engine", "DuckDB")
c3.metric("Analysis Type", "SQL")

st.markdown("""
### Business Questions & Verified Queries

Explore the results, inspect the underlying SQL
and download the complete answer table.
""")

search = st.text_input(
    "Search business questions",
    placeholder="Example: profitability, GMV, refund..."
)

filtered = answers.copy()

if search:
    filtered = filtered.loc[
        filtered["question"].str.contains(
            search,
            case=False,
            regex=False,
            na=False
        )
    ]

for _, row in filtered.iterrows():

    number = int(row["question_number"])

    with st.expander(
        f"Q{number:02d} | {row['question']}",
        expanded=(number == 1)
    ):

        st.markdown("#### Business Answer")

        result_file = (
            QUERIES / f"q{number:02d}_result.csv"
        )

        if result_file.exists():

            result = pd.read_csv(result_file)

            st.dataframe(
                result,
                width="stretch",
                hide_index=True
            )

        else:
            st.write(row["answer"])

        st.markdown("#### SQL Query")

        st.code(
            row["sql_query"],
            language="sql"
        )

st.divider()

st.subheader("Complete Answer Table")

st.dataframe(
    answers,
    width="stretch",
    hide_index=True
)

st.download_button(
    "Download All 12 Business Answers",
    answers.to_csv(index=False),
    "zippto_business_answers.csv",
    "text/csv"
)

sql_path = QUERIES / "all_business_queries.sql"

if sql_path.exists():

    st.download_button(
        "Download Complete SQL Queries",
        sql_path.read_text(encoding="utf-8"),
        "zippto_business_queries.sql",
        "text/plain"
    )

excel_path = REPORTS / "12_business_answers.xlsx"

if excel_path.exists():

    st.download_button(
        "Download Excel Answer Report",
        excel_path.read_bytes(),
        "zippto_business_answers.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
