"""
ZIPPTO NIGHT OWL
Module: Unit Economics Intelligence
Purpose: Calculate order profitability and store-night costs.
"""

from pathlib import Path
import pandas as pd
import numpy as np
import json

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

LAUNCH = pd.Timestamp("2026-09-28")

print("=" * 60)
print("ZIPPTO | UNIT ECONOMICS INTELLIGENCE")
print("=" * 60)

# 1. Load cleaned orders and cost data

orders = pd.read_csv(
    OUT / "cleaned_orders.csv",
    parse_dates=["created_ist", "date"]
)

stores = pd.read_csv(RAW / "stores.csv")

rider_cost = pd.read_csv(
    RAW / "cost_rider_by_hour.csv"
)

experiment = pd.read_csv(
    RAW / "experiment_assignment.csv"
)

with open(
    RAW / "cost_sheet.json",
    encoding="utf-8"
) as file:
    costs = json.load(file)

# 2. Read official cost definitions

GROSS_MARGIN = costs["gross_margin_on_goods"]

PACKAGING_COST = costs["packaging_cost_per_order"]

NIGHT_STORE_COST = costs[
    "night_store_cost_per_store_per_night_inr"
]

# 3. Filter orders since launch

df = orders.loc[
    orders["created_ist"] >= LAUNCH
].copy()

# 4. Join hourly rider costs

df = df.merge(
    rider_cost[["hour", "rider_cost_per_order"]],
    on="hour",
    how="left",
    validate="many_to_one"
)

assert df["rider_cost_per_order"].notna().all()

# 5. Calculate revenue and variable costs

df["goods_margin"] = (
    df["gmv"] - df["discount"]
) * GROSS_MARGIN

df["net_revenue"] = (
    df["goods_margin"] + df["delivery_fee"]
)

df["packaging_cost"] = PACKAGING_COST

df["variable_cost"] = (
    df["rider_cost_per_order"]
    + df["packaging_cost"]
)

df["margin_before_store"] = (
    df["net_revenue"] - df["variable_cost"]
)

# 6. Identify night-enabled stores

enabled = stores.loc[
    stores["night_enabled"],
    ["store_id", "city"]
].copy()

# 7. Create complete store-night calendar

# The challenge covers eight weeks after launch.
dates = pd.date_range(
    start=LAUNCH,
    periods=56,
    freq="D"
)

calendar = enabled.merge(
    pd.DataFrame({"date": dates}),
    how="cross"
)

calendar["fixed_store_cost"] = NIGHT_STORE_COST

# 8. Count orders for each store-night

night_orders = df.loc[df["is_night"]].copy()

night_counts = (
    night_orders
    .groupby(["store_id", "date"])
    .size()
    .reset_index(name="night_order_count")
)

calendar = calendar.merge(
    night_counts,
    on=["store_id", "date"],
    how="left",
    validate="one_to_one"
)

calendar["night_order_count"] = (
    calendar["night_order_count"]
    .fillna(0)
    .astype(int)
)

# 9. Allocate store cost per order

calendar["store_cost_per_order"] = (
    calendar["fixed_store_cost"]
    / calendar["night_order_count"].replace(0, np.nan)
).fillna(0)

# Costs for store-nights without orders

calendar["idle_store_cost"] = np.where(
    calendar["night_order_count"] == 0,
    calendar["fixed_store_cost"],
    0
)

# 10. Merge allocated costs into orders

df = df.merge(
    calendar[
        ["store_id", "date", "store_cost_per_order"]
    ],
    on=["store_id", "date"],
    how="left",
    validate="many_to_one"
)

df["store_cost_per_order"] = (
    df["store_cost_per_order"].fillna(0)
)

df["allocated_store_cost"] = np.where(
    df["is_night"],
    df["store_cost_per_order"],
    0
)

# 11. Calculate order-level contribution margin

df["contribution_margin"] = (
    df["margin_before_store"]
    - df["allocated_store_cost"]
)

df["is_profitable"] = (
    df["contribution_margin"] > 0
)

# 12. Join experiment assignment

df = df.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

# 13. Reconcile all fixed store costs

total_fixed_cost = calendar["fixed_store_cost"].sum()

allocated_cost = df["allocated_store_cost"].sum()

idle_cost = calendar["idle_store_cost"].sum()

assert np.isclose(
    total_fixed_cost,
    allocated_cost + idle_cost
), "Store cost reconciliation failed"

# 14. Calculate day vs night profitability

band_summary = (
    df.groupby("hour_band")
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        net_gmv=("net_gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost_per_order", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        allocated_store_cost=("allocated_store_cost", "sum"),
        contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

band_summary["idle_store_cost"] = np.where(
    band_summary["hour_band"] == "Night",
    idle_cost,
    0
)

band_summary["contribution"] -= (
    band_summary["idle_store_cost"]
)

band_summary["margin_per_order"] = (
    band_summary["contribution"]
    / band_summary["orders"]
)

band_summary["aov"] = (
    band_summary["gmv"]
    / band_summary["orders"]
)

# 15. City-level profitability

city_summary = (
    df.groupby(["city", "hour_band"])
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        net_gmv=("net_gmv", "sum"),
        contribution=("contribution_margin", "sum")
    )
    .reset_index()
)

city_idle = calendar.groupby(
    "city"
)["idle_store_cost"].sum()

city_summary["idle_store_cost"] = np.where(
    city_summary["hour_band"] == "Night",
    city_summary["city"].map(city_idle).fillna(0),
    0
)

city_summary["contribution"] -= (
    city_summary["idle_store_cost"]
)

city_summary["margin_per_order"] = (
    city_summary["contribution"]
    / city_summary["orders"]
)

# 16. Export analytical datasets

df.to_csv(
    OUT / "economics_orders.csv",
    index=False
)

calendar.to_csv(
    OUT / "store_night_calendar.csv",
    index=False
)

band_summary.to_csv(
    OUT / "day_night_economics.csv",
    index=False
)

city_summary.to_csv(
    OUT / "city_economics.csv",
    index=False
)

# 17. Print executive summary

print("\nSTORE COST RECONCILIATION")

print(f"Night-enabled stores: {len(enabled)}")
print(f"Calendar nights: {len(dates)}")
print(f"Total store-nights: {len(calendar)}")

print(
    f"Zero-order store-nights: "
    f"{(calendar['night_order_count'] == 0).sum()}"
)

print(f"Total fixed cost: INR {total_fixed_cost:,.2f}")
print(f"Allocated cost: INR {allocated_cost:,.2f}")
print(f"Idle store cost: INR {idle_cost:,.2f}")

print("\nDAY VS NIGHT ECONOMICS")

print(
    band_summary.round(2).to_string(index=False)
)

print("\nCITY PROFITABILITY")

print(
    city_summary.round(2).to_string(index=False)
)

print("\nWORST PERFORMING NIGHT CITY")

worst_city = (
    city_summary[
        city_summary["hour_band"] == "Night"
    ]
    .sort_values("margin_per_order")
    .iloc[0]
)

print(worst_city["city"])

print(
    f"Margin per order: "
    f"INR {worst_city['margin_per_order']:.2f}"
)

print("\nALL COST VALIDATION CHECKS PASSED")
print("UNIT ECONOMICS ENGINE COMPLETED")