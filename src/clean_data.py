"""
ZIPPTO NIGHT OWL
Module: Automated Data Cleaning Pipeline
Purpose: Create validated, analysis-ready order data.
"""

from pathlib import Path
import pandas as pd
import json

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

OUT.mkdir(parents=True, exist_ok=True)

LAUNCH = pd.Timestamp("2026-09-28")

orders = pd.read_csv(RAW / "orders.csv")

audit = []

def record(issue, before, after, action):
    audit.append({
        "issue": issue,
        "before": int(before),
        "after": int(after),
        "action": action
    })

print("=" * 60)
print("ZIPPTO | AUTOMATED DATA CLEANING")
print("=" * 60)

raw_count = len(orders)

# 1. Normalize timestamps to IST
utc_mask = orders["created_at"].astype(str).str.endswith("Z")
utc_count = utc_mask.sum()

orders["created_ist"] = pd.NaT

orders.loc[utc_mask, "created_ist"] = (
    pd.to_datetime(
        orders.loc[utc_mask, "created_at"],
        format="mixed",
        utc=True
    )
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

orders.loc[~utc_mask, "created_ist"] = pd.to_datetime(
    orders.loc[~utc_mask, "created_at"],
    format="mixed"
)

record(
    "UTC timestamps",
    utc_count,
    0,
    "Converted UTC timestamps to IST"
)

# 2. Normalize city names
city_map = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

original_city = orders["city"].copy()

orders["city"] = (
    orders["city"]
    .str.strip()
    .str.lower()
    .map(city_map)
)

city_changes = (original_city != orders["city"]).sum()

assert orders["city"].notna().all(), "Unknown city found"

record(
    "Inconsistent city names",
    city_changes,
    0,
    "Standardized city names"
)

# 3. Remove duplicate order IDs
duplicates = orders.duplicated("order_id").sum()

orders = (
    orders.sort_values(
        ["order_id", "source_system"],
        kind="stable"
    )
    .drop_duplicates("order_id", keep="first")
    .copy()
)

record(
    "Duplicate order rows",
    duplicates,
    orders.duplicated("order_id").sum(),
    "Retained one row per order ID"
)

# 4. Remove test orders
test_count = orders["is_test"].sum()

orders = orders.loc[~orders["is_test"]].copy()

record(
    "Test orders",
    test_count,
    orders["is_test"].sum(),
    "Excluded internal test orders"
)

# 5. Separate and link refunds
refunds = orders.loc[
    orders["status"] == "REFUNDED"
].copy()

refunds["base_order_id"] = (
    refunds["order_id"]
    .str.replace(r"-R$", "", regex=True)
)

refund_lookup = refunds.groupby(
    "base_order_id"
)["gmv"].sum()

# 6. Retain delivered orders
delivered = orders.loc[
    orders["status"] == "DELIVERED"
].copy()

delivered["refund_gmv"] = (
    -delivered["order_id"]
    .map(refund_lookup)
    .fillna(0)
)

delivered["net_gmv"] = (
    delivered["gmv"] - delivered["refund_gmv"]
)

matched_refunds = refunds["base_order_id"].isin(
    delivered["order_id"]
).sum()

record(
    "Refund rows",
    len(refunds),
    0,
    f"Linked {matched_refunds} refund rows to delivered orders"
)

record(
    "Unmatched refund rows",
    len(refunds) - matched_refunds,
    len(refunds) - matched_refunds,
    "Retained for separate audit"
)

# 7. Create analytical features
delivered["date"] = delivered["created_ist"].dt.normalize()

delivered["hour"] = delivered["created_ist"].dt.hour

delivered["is_night"] = delivered["hour"].between(0, 3)

delivered["hour_band"] = delivered["is_night"].map({
    True: "Night",
    False: "Day"
})

delivered["since_launch"] = (
    delivered["created_ist"] >= LAUNCH
)

delivered["week"] = (
    delivered["created_ist"]
    .dt.to_period("W")
    .astype(str)
)

delivered["on_time"] = (
    delivered["delivered_minutes"]
    <= delivered["promised_minutes"]
)

# 8. Validate cleaned dataset
assert delivered["order_id"].is_unique
assert delivered["created_ist"].notna().all()
assert delivered["city"].notna().all()
assert delivered["status"].eq("DELIVERED").all()
assert not delivered["is_test"].any()
assert delivered["refund_gmv"].ge(0).all()

# 9. Export results
delivered.to_csv(
    OUT / "cleaned_orders.csv",
    index=False
)

refunds.to_csv(
    OUT / "refund_audit.csv",
    index=False
)

audit_df = pd.DataFrame(audit)

audit_df.to_csv(
    OUT / "data_quality_report.csv",
    index=False
)

summary = {
    "raw_rows": raw_count,
    "cleaned_delivered_orders": len(delivered),
    "duplicate_rows_removed": int(duplicates),
    "utc_rows_converted": int(utc_count),
    "test_orders_removed": int(test_count),
    "city_rows_corrected": int(city_changes),
    "refund_rows": len(refunds),
    "unmatched_refund_rows": int(
        len(refunds) - matched_refunds
    ),
    "since_launch_orders": int(
        delivered["since_launch"].sum()
    ),
    "validation_status": "PASSED"
}

with open(
    OUT / "cleaning_summary.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(summary, file, indent=4)

print("\nDATA QUALITY REPORT")
print(audit_df.to_string(index=False))

print("\nCLEANING SUMMARY")
print(json.dumps(summary, indent=4))

print("\nALL VALIDATION CHECKS PASSED")
print("CLEANING PIPELINE COMPLETED")