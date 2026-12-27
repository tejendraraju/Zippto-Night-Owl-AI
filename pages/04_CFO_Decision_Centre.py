
"""
ZIPPTO NIGHT OWL
CFO Decision Centre
Executive recommendations and AI judgment
"""

from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

st.set_page_config(
    page_title="Zippto | CFO Decision Centre",
    page_icon="🎯",
    layout="wide"
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

st.markdown("""
<style>
[data-testid="stMetric"] {
    background: #111B2E;
    border: 1px solid #253249;
    border-radius: 15px;
    padding: 20px;
}
</style>
""", unsafe_allow_html=True)

st.title("🎯 CFO Decision Centre")

st.caption(
    "ZIPPTO NIGHT OWL | "
    "Executive Strategy & Financial Intelligence"
)

# Load validated analytical outputs

@st.cache_data
def load_data():

    orders = pd.read_csv(
        DATA / "economics_orders.csv",
        parse_dates=["created_ist"]
    )

    calendar = pd.read_csv(
        DATA / "store_night_calendar.csv"
    )

    experiment = pd.read_csv(
        DATA / "experiment_summary.csv"
    )

    statistics = pd.read_csv(
        DATA / "experiment_statistics.csv"
    )

    return orders, calendar, experiment, statistics


orders, calendar, experiment, statistics = load_data()

orders = orders.loc[
    orders["created_ist"] >= pd.Timestamp("2026-09-28")
].copy()

night = orders.loc[orders["is_night"]].copy()

day = orders.loc[~orders["is_night"]].copy()

if night.empty or day.empty:
    st.error("Insufficient day or night data.")
    st.stop()

# Full operating economics

idle_cost = calendar["idle_store_cost"].sum()

night_contribution = (
    night["contribution_margin"].sum()
    - idle_cost
)

night_margin = night_contribution / len(night)

day_margin = day["contribution_margin"].mean()

night_share = len(night) / len(orders) * 100

night_counts = night.groupby("customer_id").size()

repeat_rate = (night_counts >= 2).mean() * 100

night_ontime = night["on_time"].mean() * 100

day_ontime = day["on_time"].mean() * 100

# City profitability including idle store costs

city = night.groupby("city").agg(
    night_orders=("order_id", "count"),
    contribution=("contribution_margin", "sum")
)

city_idle = calendar.groupby(
    "city"
)["idle_store_cost"].sum()

city = city.join(
    city_idle.rename("idle_cost"),
    how="outer"
).fillna(0)

city["contribution"] -= city["idle_cost"]

city["margin_per_order"] = (
    city["contribution"]
    / city["night_orders"].replace(0, np.nan)
)

city = city.reset_index()

ranked = city.dropna(
    subset=["margin_per_order"]
).sort_values("margin_per_order")

worst = ranked.iloc[0]

# Experiment results

free = experiment.loc[
    experiment["experiment_group"] == "free_delivery"
].iloc[0]

control = experiment.loc[
    experiment["experiment_group"] == "control"
].iloc[0]

lift = (
    free["orders_per_user"]
    / control["orders_per_user"] - 1
) * 100

effect = statistics.loc[
    statistics["metric"] ==
    "Contribution per assigned user (INR)"
].iloc[0]

# Decision rules

if night_margin < 0:

    decision = "OPTIMIZE BEFORE EXPANSION"

    recommendation = (
        "Do not expand night delivery across all stores. "
        "Run a targeted profitability improvement pilot "
        "while preserving customer demand."
    )

else:

    decision = "CONTROLLED EXPANSION"

    recommendation = (
        "Consider a limited expansion in profitable "
        "locations while monitoring service quality "
        "and incremental contribution."
    )

if effect["ci_upper"] < 0:

    pricing = (
        "Review or restrict blanket free delivery. "
        "The allocated contribution effect per assigned "
        "user is statistically negative."
    )

elif effect["ci_lower"] > 0:

    pricing = (
        "Free delivery shows a positive allocated "
        "contribution effect. Validate incremental "
        "costs before wider rollout."
    )

else:

    pricing = (
        "The contribution effect of free delivery "
        "remains uncertain. Continue controlled testing."
    )

# Executive decision banner

st.subheader("Strategic Recommendation")

if night_margin < 0:
    st.warning(decision)
else:
    st.success(decision)

st.write(recommendation)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Night Margin / Order",
    f"₹{night_margin:,.2f}"
)

c2.metric(
    "Day Margin / Order",
    f"₹{day_margin:,.2f}"
)

c3.metric(
    "Night Repeat Rate",
    f"{repeat_rate:.2f}%"
)

c4.metric(
    "Free Delivery Frequency Lift",
    f"{lift:+.2f}%"
)

st.divider()

# Three pieces of business evidence

st.subheader("Three Pieces of Decision Evidence")

with st.container(border=True):

    st.markdown("### 01 | Profitability")

    st.write(
        f"Night contribution is ₹{night_margin:,.2f} "
        f"per order compared with ₹{day_margin:,.2f} "
        "during the day."
    )

    st.write(
        f"Total night contribution: "
        f"₹{night_contribution:,.2f}, including "
        f"₹{idle_cost:,.2f} of idle store-night costs."
    )

with st.container(border=True):

    st.markdown("### 02 | Customer Demand")

    st.write(
        f"Night orders represent {night_share:.2f}% "
        "of delivered orders since launch."
    )

    st.write(
        f"{repeat_rate:.2f}% of night customers "
        "placed at least two night orders."
    )

    st.caption(
        "Repeat purchasing indicates engagement, "
        "but does not establish incremental habit formation."
    )

with st.container(border=True):

    st.markdown("### 03 | Experiment Evidence")

    st.write(
        f"Free delivery frequency lift: {lift:+.2f}%."
    )

    st.write(
        f"Contribution effect per assigned user: "
        f"₹{effect['difference']:.2f}."
    )

    st.write(
        f"95% confidence interval: "
        f"₹{effect['ci_lower']:.2f} to "
        f"₹{effect['ci_upper']:.2f}."
    )

    st.write(
        f"P-value: {effect['p_value']:.4g}"
    )

    st.info(pricing)

# City strategy

st.subheader("City-Level Profitability Strategy")

fig = px.bar(
    ranked,
    x="margin_per_order",
    y="city",
    orientation="h",
    color="margin_per_order",
    color_continuous_scale=[
        "#FB7185", "#64748B", "#34D399"
    ],
    color_continuous_midpoint=0,
    text_auto=".2f",
    title="Night Contribution Margin by City",
    labels={
        "margin_per_order": "INR per order",
        "city": "City"
    }
)

fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="#111B2E",
    plot_bgcolor="#111B2E"
)

st.plotly_chart(fig, width="stretch")

st.write(
    f"Priority city for investigation: "
    f"**{worst['city']}**, with contribution "
    f"of ₹{worst['margin_per_order']:.2f} "
    "per night order."
)

# Action plan

st.subheader("Proposed Four-Week Action Plan")

actions = pd.DataFrame([
    {
        "Timeline": "Week 1",
        "Action": "Review city and store profitability",
        "Success metric": "Identify loss drivers"
    },
    {
        "Timeline": "Week 2",
        "Action": "Test store and rider optimization",
        "Success metric": "Lower cost per order"
    },
    {
        "Timeline": "Week 3",
        "Action": "Test targeted delivery incentives",
        "Success metric": "Contribution per assigned user"
    },
    {
        "Timeline": "Week 4",
        "Action": "Evaluate pilot and rollout decision",
        "Success metric": "Positive incremental contribution"
    }
])

st.dataframe(
    actions,
    width="stretch",
    hide_index=True
)

# Business risks

st.subheader("Business Risks & Guardrails")

st.warning(
    "High repeat rates may reflect existing loyal "
    "customers rather than new habit formation."
)

st.write(
    f"Night on-time delivery: {night_ontime:.2f}% "
    f"versus day: {day_ontime:.2f}%."
)

st.write(
    "Reducing night capacity may harm delivery "
    "reliability and customer retention."
)

st.write(
    "Allocated fixed costs are not necessarily "
    "avoidable costs. Store closure decisions require "
    "incremental cost and demand analysis."
)

# Interactive financial scenario

st.divider()

st.subheader("Profitability Scenario Simulator")

st.caption(
    "Illustrative sensitivity analysis, "
    "not a forecast of customer behaviour."
)

cost_saving = st.slider(
    "Variable cost saving per night order (INR)",
    min_value=0,
    max_value=100,
    value=10
)

fee_increase = st.slider(
    "Additional realized delivery revenue per order (INR)",
    min_value=0,
    max_value=60,
    value=0
)

projected_margin = (
    night_margin + cost_saving + fee_increase
)

projected_contribution = (
    projected_margin * len(night)
)

a, b, c = st.columns(3)

a.metric(
    "Current Night Margin",
    f"₹{night_margin:.2f}"
)

b.metric(
    "Scenario Margin",
    f"₹{projected_margin:.2f}",
    delta=f"₹{projected_margin-night_margin:.2f}"
)

c.metric(
    "Scenario Total Contribution",
    f"₹{projected_contribution:,.0f}"
)

st.caption(
    "Assumes unchanged order volume, customer mix, "
    "refunds and fixed store costs. Price sensitivity "
    "and implementation costs are not modeled."
)

# AI judgment

st.divider()

st.subheader("🤖 AI Judgment & Responsible Analytics")

st.write(
    "Generative AI assisted with Python development, "
    "SQL drafting, statistical methods, dashboard "
    "design and interpretation."
)

st.markdown("#### How AI output was checked")

st.write(
    "The analytical pipeline includes validation "
    "assertions for data cleaning, cost reconciliation "
    "and experiment customer counts."
)

st.markdown("#### One limitation identified in AI-generated code")

st.write(
    "An earlier AI-generated dashboard allocated "
    "idle store costs using night-order proportions. "
    "When a city-week had no orders, its group-level "
    "allocation became zero. This could understate "
    "costs in filtered experiment views."
)

st.write(
    "The CFO analysis therefore includes the complete "
    "idle store-night cost ledger in aggregate "
    "night contribution. Group-level allocations "
    "remain an explicitly disclosed assumption."
)

st.caption(
    "Further manual reconciliation and independent "
    "query checks are required before submission."
)

# Generate CFO memo

memo = f"""
# ZIPPTO NIGHT OWL
## CFO Decision Memorandum

**Prepared by:** Buggala Tejendra Raju

**Analysis period:** Since 28 September 2026

### Decision

**{decision}**

{recommendation}

### Three supporting pieces of evidence

1. **Unit economics:** Night contribution per order
is INR {night_margin:.2f}, compared with INR
{day_margin:.2f} during the day. Total night
contribution is INR {night_contribution:,.2f},
including idle store-night costs.

2. **Customer engagement:** Night orders account
for {night_share:.2f}% of delivered orders.
The night repeat rate is {repeat_rate:.2f}%.
Repeat purchasing alone does not establish
incremental habit formation.

3. **Experiment:** Free delivery frequency lift
is {lift:+.2f}%. The allocated contribution
difference per assigned user is INR
{effect['difference']:.2f}, with a 95% confidence
interval of INR {effect['ci_lower']:.2f} to
{effect['ci_upper']:.2f}.

### Recommended actions

- Investigate {worst['city']}, the lowest-margin
city at INR {worst['margin_per_order']:.2f}
per night order.
- Optimize store utilization and rider costs.
- {pricing}
- Run a four-week controlled improvement pilot.

### Risks

- Delivery fee changes may reduce demand.
- Repeat rate is not proof of causal retention.
- Reduced store capacity may harm service quality.
- Allocated fixed costs may not be avoidable costs.

### Decision gate

Expand only after validating positive incremental
contribution and acceptable service quality.
"""

st.subheader("Executive Memo")

with st.expander("Preview CFO Memorandum"):
    st.markdown(memo)

st.download_button(
    "Download CFO Decision Memo",
    memo,
    file_name="CFO_Decision_Memo.md",
    mime="text/markdown"
)

st.divider()

st.caption(
    "Built by Buggala Tejendra Raju | "
    "India AI Open | Data Analyst (Gen AI)"
)
