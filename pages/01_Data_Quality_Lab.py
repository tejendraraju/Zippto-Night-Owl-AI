
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
import json

st.set_page_config(
    page_title="Zippto | Data Quality Lab",
    page_icon="🛡️",
    layout="wide"
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

st.title("🛡️ Data Quality Lab")
st.caption("ZIPPTO NIGHT OWL | Data Governance & Validation")

st.markdown("""
### Trust begins with clean data

Every business decision depends on reliable data.
This module documents the cleaning pipeline,
data quality issues and validation results.
""")

with open(DATA / "cleaning_summary.json") as f:
    summary = json.load(f)

audit = pd.read_csv(
    DATA / "data_quality_report.csv"
)

raw = summary["raw_rows"]
clean = summary["cleaned_delivered_orders"]

c1, c2, c3, c4 = st.columns(4)

c1.metric("Raw Records", f"{raw:,}")
c2.metric("Cleaned Delivered Orders", f"{clean:,}")
c3.metric(
    "Duplicates Removed",
    f"{summary['duplicate_rows_removed']:,}"
)
c4.metric(
    "UTC Rows Converted",
    f"{summary['utc_rows_converted']:,}"
)

c5, c6, c7, c8 = st.columns(4)

c5.metric(
    "Test Orders Removed",
    f"{summary['test_orders_removed']:,}"
)
c6.metric(
    "City Names Corrected",
    f"{summary['city_rows_corrected']:,}"
)
c7.metric(
    "Refund Records",
    f"{summary['refund_rows']:,}"
)
c8.metric(
    "Unmatched Refunds",
    summary["unmatched_refund_rows"]
)

st.divider()

st.subheader("Data Cleaning Impact")

impact = pd.DataFrame({
    "Stage": [
        "Raw Records",
        "Cleaned Delivered Orders"
    ],
    "Records": [raw, clean]
})

fig = px.bar(
    impact,
    x="Stage",
    y="Records",
    color="Stage",
    text_auto=True,
    color_discrete_sequence=[
        "#8B5CF6", "#34D399"
    ],
    template="plotly_dark"
)

fig.update_layout(
    paper_bgcolor="#111B2E",
    plot_bgcolor="#111B2E",
    showlegend=False
)

st.plotly_chart(
    fig,
    width="stretch"
)

st.subheader("Data Quality Audit")

st.dataframe(
    audit,
    width="stretch",
    hide_index=True
)

st.caption(
    "Issue counts may overlap. "
    "Before and after values represent individual "
    "cleaning stages, not additive row losses."
)

st.subheader("Cleaning Methodology")

with st.expander("01 | Duplicate order records"):
    st.write(
        "Retained one record per order ID. "
        "Conflicting duplicates require source-level review."
    )

with st.expander("02 | Mixed UTC and IST timestamps"):
    st.write(
        "Converted UTC timestamps to Asia/Kolkata "
        "before classifying night orders."
    )

with st.expander("03 | Inconsistent city spellings"):
    st.write(
        "Standardized city aliases into canonical names."
    )

with st.expander("04 | Negative refund records"):
    st.write(
        "Linked refund records to original delivered "
        "orders and calculated net GMV."
    )

with st.expander("05 | Test and cancelled orders"):
    st.write(
        "Excluded internal test orders and retained "
        "delivered orders for business analysis."
    )

st.divider()

st.subheader("Pipeline Validation")

if summary["validation_status"] == "PASSED":
    st.success("All implemented cleaning checks passed.")
else:
    st.error("Data validation requires investigation.")

st.download_button(
    "Download Data Quality Audit",
    audit.to_csv(index=False),
    "zippto_data_quality_audit.csv",
    "text/csv"
)
