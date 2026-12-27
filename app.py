"""
ZIPPTO NIGHT OWL
Profitability & Growth Intelligence Platform
Executive Dashboard | India AI Open
"""

from pathlib import Path
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# PAGE CONFIGURATION

st.set_page_config(
    page_title="Zippto | Night Owl",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed"

PURPLE = "#8B5CF6"
CYAN = "#22D3EE"
GREEN = "#34D399"
RED = "#FB7185"
BLUE = "#3B82F6"

# CUSTOM PREMIUM STYLING

st.markdown("""
<style>

.stApp {
    background-color: #080E1C;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

[data-testid="stSidebar"] {
    background-color: #0D1526;
    border-right: 1px solid #253249;
}

[data-testid="stMetric"] {
    background: linear-gradient(
        135deg, #111B2E, #172136
    );
    border: 1px solid #253249;
    border-radius: 15px;
    padding: 20px;
}

[data-testid="stMetricValue"] {
    font-weight: 750;
}

.hero {
    padding: 30px;
    border-radius: 20px;
    background: linear-gradient(
        120deg, #172554, #312E81, #111827
    );
    border: 1px solid #4338CA;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 38px;
    color: white;
    margin: 0;
    letter-spacing: 1px;
}

.hero p {
    color: #CBD5E1;
    font-size: 16px;
}

.insight {
    background-color: #111B2E;
    border-left: 4px solid #8B5CF6;
    border-radius: 10px;
    padding: 18px;
    margin-bottom: 15px;
}

</style>
""", unsafe_allow_html=True)

# DATA LOADING

@st.cache_data
def load_data():

    orders = pd.read_csv(
        DATA / "economics_orders.csv",
        parse_dates=["created_ist", "date"]
    )

    calendar = pd.read_csv(
        DATA / "store_night_calendar.csv",
        parse_dates=["date"]
    )

    return orders, calendar


if not (DATA / "economics_orders.csv").exists():

    st.error(
        "Economics data missing. "
        "Run python src/unit_economics.py first."
    )

    st.stop()

orders, calendar = load_data()

# DASHBOARD HEADER

st.markdown("""
<div class="hero">
    <p>INDIA AI OPEN | BUSINESS INTELLIGENCE</p>
    <h1>🌙 ZIPPTO NIGHT OWL</h1>
    <p>Profitability & Growth Intelligence Platform</p>
    <p>Turning late-night delivery data into
    strategic business decisions.</p>
</div>
""", unsafe_allow_html=True)

# SIDEBAR FILTERS

with st.sidebar:

    st.title("🌙 ZIPPTO")

    st.caption("INTELLIGENCE CONTROL PANEL")

    st.divider()

    st.subheader("Dashboard Filters")

    cities = st.multiselect(
        "City",
        sorted(orders["city"].unique()),
        default=sorted(orders["city"].unique())
    )

    bands = st.multiselect(
        "Hour Band",
        ["Day", "Night"],
        default=["Day", "Night"]
    )

    weeks = st.multiselect(
        "Week",
        sorted(orders["week"].unique()),
        default=sorted(orders["week"].unique())
    )

    available_groups = sorted(
        orders["experiment_group"]
        .dropna()
        .unique()
    )

    groups = st.multiselect(
        "Experiment Group",
        available_groups,
        default=available_groups
    )

    st.divider()

    st.caption("DATA STATUS")

    st.success("Validated analytical dataset")

    st.caption(
        "Launch: 28 September 2026"
    )

    st.caption(
        "Night window: 00:00–03:59 IST"
    )

# FILTER DATA

scope = orders.loc[
    orders["city"].isin(cities)
    & orders["week"].isin(weeks)
    & orders["hour_band"].isin(bands)
].copy()

if set(groups) == set(available_groups):
    df = scope.copy()
else:
    df = scope.loc[
        scope["experiment_group"].isin(groups)
    ].copy()

calendar["week"] = (
    calendar["date"]
    .dt.to_period("W")
    .astype(str)
)

filtered_calendar = calendar.loc[
    calendar["city"].isin(cities)
    & calendar["week"].isin(weeks)
].copy()

if df.empty:

    st.warning("No orders match the selected filters.")

    st.stop()

# COST ALLOCATION

# Allocate idle costs across experiment groups
# proportionally within each selected city-week.

idle = (
    filtered_calendar
    .groupby(["city", "week"])["idle_store_cost"]
    .sum()
)

night_scope = (
    scope.loc[scope["is_night"]]
    .groupby(["city", "week"])
    .size()
)

night_selected = (
    df.loc[df["is_night"]]
    .groupby(["city", "week"])
    .size()
)

if "Night" not in bands:

    selected_idle = idle * 0

elif set(groups) == set(available_groups):

    selected_idle = idle.copy()

else:

    shares = (
        night_selected.reindex(idle.index, fill_value=0)
        / night_scope.reindex(idle.index).replace(0, np.nan)
    )

    selected_idle = idle * shares.fillna(0)

total_idle_cost = selected_idle.sum()

total_contribution = (
    df["contribution_margin"].sum()
    - total_idle_cost
)

# KPI CALCULATIONS

total_orders = len(df)

gmv = df["gmv"].sum()

net_gmv = df["net_gmv"].sum()

aov = df["gmv"].mean()

margin_per_order = (
    total_contribution / total_orders
)

on_time = df["on_time"].mean() * 100

night = df.loc[df["is_night"]]

night_share = len(night) / total_orders * 100

night_counts = night.groupby(
    "customer_id"
).size()

repeat_rate = (
    (night_counts >= 2).mean() * 100
    if len(night_counts) else np.nan
)

refund_rate = (
    df["refund_gmv"].sum() / gmv * 100
    if gmv else np.nan
)

# KPI CARDS

st.subheader("Executive Performance Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Delivered Orders",
    f"{total_orders:,}"
)

c2.metric(
    "Gross GMV",
    f"₹{gmv / 10000000:,.2f} Cr"
)

c3.metric(
    "Average Order Value",
    f"₹{aov:,.2f}"
)

c4.metric(
    "Contribution / Order",
    f"₹{margin_per_order:,.2f}"
)

c5, c6, c7, c8 = st.columns(4)

c5.metric(
    "Night Order Share",
    f"{night_share:.2f}%"
)

c6.metric(
    "On-Time Delivery",
    f"{on_time:.2f}%"
)

c7.metric(
    "Night Repeat Rate",
    f"{repeat_rate:.2f}%"
    if pd.notna(repeat_rate) else "N/A"
)

c8.metric(
    "Refund Rate",
    f"{refund_rate:.2f}%"
    if pd.notna(refund_rate) else "N/A"
)

st.divider()

# CHART STYLE FUNCTION

def style_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111B2E",
        plot_bgcolor="#111B2E",
        font=dict(
            color="#E2E8F0",
            family="Arial"
        ),
        margin=dict(
            l=30, r=25, t=55, b=30
        ),
        legend_title_text="",
        height=390
    )

    return fig

# DAY VS NIGHT PROFITABILITY

band = (
    df.groupby("hour_band")
    .agg(
        orders=("order_id", "count"),
        contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

band["contribution"] -= np.where(
    band["hour_band"] == "Night",
    total_idle_cost,
    0
)

band["margin_per_order"] = (
    band["contribution"] / band["orders"]
)

left, right = st.columns(2)

with left:

    fig = px.bar(
        band,
        x="hour_band",
        y="margin_per_order",
        color="hour_band",
        color_discrete_map={
            "Day": GREEN,
            "Night": PURPLE
        },
        text_auto=".2f",
        title="Contribution Margin | Day vs Night"
    )

    fig.update_yaxes(
        title="INR per order",
        zeroline=True
    )

    fig.update_xaxes(title="")

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

# CITY PROFITABILITY

with right:

    city = (
        df.groupby("city")
        .agg(
            orders=("order_id", "count"),
            contribution=("contribution_margin", "sum")
        )
        .reset_index()
    )

    city_idle = selected_idle.groupby(
        level="city"
    ).sum()

    city["contribution"] -= (
        city["city"].map(city_idle).fillna(0)
    )

    city["margin_per_order"] = (
        city["contribution"] / city["orders"]
    )

    city = city.sort_values("margin_per_order")

    fig = px.bar(
        city,
        x="margin_per_order",
        y="city",
        orientation="h",
        color="margin_per_order",
        color_continuous_scale=[
            RED, "#64748B", GREEN
        ],
        color_continuous_midpoint=0,
        text_auto=".2f",
        title="City Profitability Intelligence"
    )

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

# WEEKLY TRENDS

weekly = (
    df.groupby(["week", "hour_band"])
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum")
    )
    .reset_index()
)

left, right = st.columns(2)

with left:

    fig = px.line(
        weekly,
        x="week",
        y="orders",
        color="hour_band",
        markers=True,
        color_discrete_map={
            "Day": CYAN,
            "Night": PURPLE
        },
        title="Weekly Order Momentum"
    )

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

with right:

    fig = px.area(
        weekly,
        x="week",
        y="gmv",
        color="hour_band",
        color_discrete_map={
            "Day": BLUE,
            "Night": PURPLE
        },
        title="Weekly GMV Performance"
    )

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

# HOURLY DEMAND HEATMAP

st.subheader("Hourly Demand Intelligence")

hourly = df.pivot_table(
    index="city",
    columns="hour",
    values="order_id",
    aggfunc="count",
    fill_value=0
).reindex(
    columns=range(24),
    fill_value=0
)

fig = px.imshow(
    hourly,
    aspect="auto",
    color_continuous_scale="Purples",
    labels={
        "x": "Hour of Day (IST)",
        "y": "City",
        "color": "Orders"
    },
    title="City × Hour Demand Heatmap"
)

st.plotly_chart(
    style_chart(fig),
    width="stretch"
)

# CONTRIBUTION WATERFALL

st.subheader("Revenue-to-Contribution Bridge")

fig = go.Figure(
    go.Waterfall(
        measure=[
            "absolute",
            "relative",
            "relative",
            "relative",
            "relative",
            "total"
        ],
        x=[
            "Net Revenue",
            "Rider Cost",
            "Packaging",
            "Store Cost",
            "Idle Cost",
            "Contribution"
        ],
        y=[
            df["net_revenue"].sum(),
            -df["rider_cost_per_order"].sum(),
            -df["packaging_cost"].sum(),
            -df["allocated_store_cost"].sum(),
            -total_idle_cost,
            0
        ],
        increasing={
            "marker": {"color": GREEN}
        },
        decreasing={
            "marker": {"color": RED}
        },
        totals={
            "marker": {"color": PURPLE}
        },
        connector={
            "line": {"color": "#64748B"}
        }
    )
)

fig.update_layout(
    title="Unit Economics Waterfall | INR"
)

st.plotly_chart(
    style_chart(fig),
    width="stretch"
)

# DYNAMIC EXECUTIVE INSIGHT

st.subheader("Executive Decision Intelligence")

night_band = band.loc[
    band["hour_band"] == "Night"
]

if not night_band.empty:

    night_margin = float(
        night_band["margin_per_order"].iloc[0]
    )

    if night_margin < 0:

        st.error(
            f"Night operations are contribution-negative "
            f"within the selected filters: "
            f"₹{night_margin:,.2f} per order. "
            "Review rider costs, delivery pricing "
            "and store utilization before expansion."
        )

    else:

        st.success(
            f"Night operations are contribution-positive "
            f"within the selected filters: "
            f"₹{night_margin:,.2f} per order."
        )

st.caption(
    "Insights above are generated using deterministic "
    "business rules, not a generative AI model."
)

# DRILL-DOWN

st.divider()

st.subheader("Interactive Order-Level Drill-Down")

selected_city = st.selectbox(
    "Inspect City",
    ["All Cities"] + sorted(df["city"].unique())
)

detail = df.copy()

if selected_city != "All Cities":

    detail = detail.loc[
        detail["city"] == selected_city
    ]

search = st.text_input(
    "Search Order ID"
)

if search:

    detail = detail.loc[
        detail["order_id"]
        .astype(str)
        .str.contains(
            search,
            case=False,
            regex=False
        )
    ]

columns = [
    "order_id",
    "created_ist",
    "city",
    "hour_band",
    "gmv",
    "net_gmv",
    "contribution_margin",
    "on_time",
    "experiment_group"
]

st.dataframe(
    detail[columns].head(1000),
    width="stretch",
    hide_index=True
)

st.caption(
    "Order-level margin excludes unallocated idle "
    "store costs. Aggregate charts include these costs."
)

st.download_button(
    "Download Filtered Orders",
    data=detail[columns].to_csv(index=False),
    file_name="zippto_filtered_orders.csv",
    mime="text/csv"
)

# FOOTER

st.divider()

st.markdown(
    "**ZIPPTO NIGHT OWL** | "
    "India AI Open · Data Analyst (Gen AI)"
)

st.caption(
    "Built by Buggala Tejendra Raju | "
    "Python · DuckDB · Streamlit · Plotly"
)