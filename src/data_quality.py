"""
ZIPPTO NIGHT OWL
AI-Powered Profitability & Growth Intelligence

Module: Data Quality and Validation
"""

from pathlib import Path
import pandas as pd
import json

# Project paths
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

PROCESSED.mkdir(parents=True, exist_ok=True)

# Load datasets
orders = pd.read_csv(RAW / "orders.csv")
customers = pd.read_csv(RAW / "customers.csv")
stores = pd.read_csv(RAW / "stores.csv")
riders = pd.read_csv(RAW / "riders.csv")
experiment = pd.read_csv(RAW / "experiment_assignment.csv")
rider_cost = pd.read_csv(RAW / "cost_rider_by_hour.csv")

with open(RAW / "cost_sheet.json", encoding="utf-8") as file:
    costs = json.load(file)

print("=" * 60)
print("ZIPPTO NIGHT OWL | DATA QUALITY ENGINE")
print("=" * 60)

datasets = {
    "Orders": orders,
    "Customers": customers,
    "Stores": stores,
    "Riders": riders,
    "Experiment": experiment,
    "Rider Costs": rider_cost
}

for name, df in datasets.items():
    print(f"{name}: {len(df):,} rows | {len(df.columns)} columns")

print("\nORDER COLUMNS")
print(orders.columns.tolist())

print("\nORDER STATUS")
print(orders["status"].value_counts())

print("\nDUPLICATE ORDER IDS")
print(orders.duplicated("order_id").sum())

print("\nMISSING VALUES")
print(orders.isnull().sum())

print("\nCITY NAME VARIATIONS")
print(orders["city"].value_counts())

print("\nTIMESTAMP SOURCES")
print(orders["source_system"].value_counts())

print("\nTEST ORDERS")
print(orders["is_test"].value_counts())

print("\nCOST DEFINITIONS")
print(json.dumps(costs, indent=4))

print("\nDATA INSPECTION COMPLETED")