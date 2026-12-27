
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Zippto | Experiment Intelligence",
    page_icon="🧪",
    layout="wide"
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

st.title("🧪 Experiment Intelligence")
st.caption("ZIPPTO NIGHT OWL | Causal Analytics")

summary = pd.read_csv(
    DATA / "experiment_summary.csv"
)

stats = pd.read_csv(
    DATA / "experiment_statistics.csv"
)

weekly = pd.read_csv(
    DATA / "experiment_weekly.csv"
)

randomization = pd.read_csv(
    DATA / "experiment_randomization.csv"
)

free = summary.loc[
    summary["experiment_group"] == "free_delivery"
].iloc[0]

control = summary.loc[
    summary["experiment_group"] == "control"
].iloc[0]

lift = (
    free["orders_per_user"]
    / control["orders_per_user"] - 1
) * 100

st.markdown("""
### Does free delivery create profitable growth?

Compare treatment and control customers using
intention-to-treat analysis and statistical inference.
""")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Assigned Users",
    f"{summary['assigned_users'].sum():,}"
)

c2.metric(
    "Frequency Lift",
    f"{lift:+.2f}%"
)

c3.metric(
    "Free Delivery Margin",
    f"₹{free['margin_per_order']:.2f}"
)

c4.metric(
    "Control Margin",
    f"₹{control['margin_per_order']:.2f}"
)

st.divider()

def style(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111B2E",
        plot_bgcolor="#111B2E",
        height=400,
        legend_title_text=""
    )
    return fig

metrics = [
    ("conversion_pct", "Night Conversion (%)"),
    ("orders_per_user", "Orders per Assigned User"),
    ("aov", "Average Order Value (INR)"),
    ("margin_per_order", "Contribution per Order (INR)")
]

for i in range(0, len(metrics), 2):

    cols = st.columns(2)

    for col, (metric, title) in zip(
        cols, metrics[i:i+2]
    ):
        with col:

            fig = px.bar(
                summary,
                x="experiment_group",
                y=metric,
                color="experiment_group",
                color_discrete_map={
                    "free_delivery": "#8B5CF6",
                    "control": "#22D3EE"
                },
                text_auto=".2f",
                title=title
            )

            st.plotly_chart(
                style(fig),
                width="stretch"
            )

st.subheader("Weekly Novelty Effect")

fig = px.line(
    weekly,
    x="experiment_week",
    y="relative_lift_pct",
    markers=True,
    title="Free Delivery Frequency Lift Over Time",
    labels={
        "experiment_week": "Week Since Launch",
        "relative_lift_pct": "Relative Lift (%)"
    }
)

fig.update_traces(
    line_color="#A78BFA",
    line_width=3
)

fig.add_hline(
    y=0,
    line_dash="dash"
)

st.plotly_chart(
    style(fig),
    width="stretch"
)

st.caption(
    "Weekly trends are exploratory and do not "
    "independently establish a novelty effect."
)

st.subheader("Statistical Evidence | 95% Confidence Intervals")

metric = st.selectbox(
    "Select a treatment effect",
    stats["metric"].tolist()
)

selected = stats.loc[
    stats["metric"] == metric
].copy()

selected["upper_error"] = (
    selected["ci_upper"] - selected["difference"]
)

selected["lower_error"] = (
    selected["difference"] - selected["ci_lower"]
)

fig = px.scatter(
    selected,
    x="difference",
    y="metric",
    error_x="upper_error",
    error_x_minus="lower_error",
    title="Treatment Effect vs Control"
)

fig.update_traces(
    marker=dict(size=14, color="#A78BFA")
)

fig.add_vline(
    x=0,
    line_dash="dash"
)

st.plotly_chart(
    style(fig),
    width="stretch"
)

st.dataframe(
    stats.round(6),
    hide_index=True,
    width="stretch"
)

st.subheader("Randomization & Balance Checks")

st.dataframe(
    randomization,
    hide_index=True,
    width="stretch"
)

st.info(
    "A non-significant balance test does not prove "
    "perfect randomization. It indicates that the "
    "test did not detect a significant imbalance."
)

st.subheader("Business Interpretation")

if lift > 0:
    st.write(
        f"Free delivery increased night order frequency "
        f"by {lift:.2f}% relative to control."
    )
else:
    st.write(
        f"Free delivery frequency lift was {lift:.2f}%."
    )

margin_effect = stats.loc[
    stats["metric"] ==
    "Contribution per assigned user (INR)"
].iloc[0]

st.write(
    f"Contribution difference per assigned user: "
    f"₹{margin_effect['difference']:.2f} "
    f"(95% CI: ₹{margin_effect['ci_lower']:.2f} "
    f"to ₹{margin_effect['ci_upper']:.2f})."
)

if margin_effect["ci_upper"] < 0:
    st.warning(
        "The experiment indicates a negative "
        "contribution effect per assigned user."
    )
elif margin_effect["ci_lower"] > 0:
    st.success(
        "The experiment indicates a positive "
        "contribution effect per assigned user."
    )
else:
    st.info(
        "The contribution effect remains statistically uncertain."
    )

st.caption(
    "Idle store costs are allocated proportionally "
    "across night orders. This is an accounting "
    "assumption, not an incremental causal cost estimate. "
    "Confidence intervals are unadjusted for multiple testing."
)

st.download_button(
    "Download Statistical Results",
    stats.to_csv(index=False),
    "zippto_experiment_statistics.csv",
    "text/csv"
)
