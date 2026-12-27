"""
ZIPPTO NIGHT OWL
Module: Advanced Experiment Intelligence
Purpose: Evaluate free-delivery experiment using
customer-level statistics and confidence intervals.
"""

from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest
from statsmodels.stats.proportion import confint_proportions_2indep

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

LAUNCH = pd.Timestamp("2026-09-28")

print("=" * 65)
print("ZIPPTO | ADVANCED EXPERIMENT INTELLIGENCE")
print("=" * 65)

# 1. Load datasets

orders = pd.read_csv(
    OUT / "economics_orders.csv",
    parse_dates=["created_ist"]
)

history = pd.read_csv(
    OUT / "cleaned_orders.csv",
    parse_dates=["created_ist"]
)

assignments = pd.read_csv(
    RAW / "experiment_assignment.csv"
)

customers = pd.read_csv(
    RAW / "customers.csv"
)

calendar = pd.read_csv(
    OUT / "store_night_calendar.csv"
)

assert assignments["customer_id"].is_unique

assert set(assignments["experiment_group"]) == {
    "free_delivery", "control"
}

# 2. Sample ratio mismatch test

group_counts = (
    assignments["experiment_group"]
    .value_counts()
    .reindex(["free_delivery", "control"])
)

srm_stat, srm_p = stats.chisquare(
    group_counts.to_numpy()
)

print("\nRANDOMIZATION CHECK")

print(group_counts)

print(f"Sample ratio mismatch p-value: {srm_p:.6f}")

# 3. City balance check

balance = assignments[
    ["customer_id", "experiment_group"]
].merge(
    customers[["customer_id", "city"]],
    on="customer_id",
    how="left",
    validate="one_to_one"
)

city_table = pd.crosstab(
    balance["experiment_group"],
    balance["city"]
)

city_chi, city_p, _, _ = (
    stats.chi2_contingency(city_table)
)

city_balance = pd.crosstab(
    balance["experiment_group"],
    balance["city"],
    normalize="index"
) * 100

city_balance.to_csv(
    OUT / "experiment_city_balance.csv"
)

print("\nCITY BALANCE (%)")
print(city_balance.round(2))
print(f"City balance p-value: {city_p:.6f}")

# 4. Pre-launch behaviour check

pre = history.loc[
    history["created_ist"] < LAUNCH
]

pre_counts = pre.groupby(
    "customer_id"
).size()

baseline = assignments[
    ["customer_id", "experiment_group"]
].copy()

baseline["pre_launch_orders"] = (
    baseline["customer_id"]
    .map(pre_counts)
    .fillna(0)
)

pre_free = baseline.loc[
    baseline["experiment_group"] == "free_delivery",
    "pre_launch_orders"
]

pre_control = baseline.loc[
    baseline["experiment_group"] == "control",
    "pre_launch_orders"
]

baseline_test = stats.ttest_ind(
    pre_free,
    pre_control,
    equal_var=False
)

print("\nPRE-LAUNCH BALANCE")

print(f"Free delivery: {pre_free.mean():.4f}")
print(f"Control: {pre_control.mean():.4f}")
print(f"P-value: {baseline_test.pvalue:.6f}")

# 5. Filter night orders

night = orders.loc[
    orders["is_night"]
].copy()

# Include idle store costs in overall experiment
# economics using proportional night-order allocation.

idle_cost = calendar["idle_store_cost"].sum()

night["experiment_margin"] = (
    night["contribution_margin"]
    - idle_cost / len(night)
)

# 6. Aggregate at customer level

customer_metrics = (
    night.groupby("customer_id")
    .agg(
        night_orders=("order_id", "count"),
        total_gmv=("gmv", "sum"),
        total_margin=("experiment_margin", "sum")
    )
    .reset_index()
)

# Retain every assigned user, including zero orders.

users = assignments[
    ["customer_id", "experiment_group"]
].merge(
    customer_metrics,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

metric_columns = [
    "night_orders",
    "total_gmv",
    "total_margin"
]

users[metric_columns] = (
    users[metric_columns].fillna(0)
)

users["converted"] = (
    users["night_orders"] > 0
).astype(int)

free = users.loc[
    users["experiment_group"] == "free_delivery"
]

control = users.loc[
    users["experiment_group"] == "control"
]

# 7. Statistical result table

results = []

def add_result(
    metric, treatment, control_value,
    difference, lower, upper, p_value
):

    results.append({
        "metric": metric,
        "free_delivery": treatment,
        "control": control_value,
        "difference": difference,
        "ci_lower": lower,
        "ci_upper": upper,
        "p_value": p_value,
        "significant_5pct": p_value < 0.05
    })

# 8. Conversion rate

successes = [
    free["converted"].sum(),
    control["converted"].sum()
]

sample_sizes = [
    len(free),
    len(control)
]

z_stat, conversion_p = proportions_ztest(
    successes,
    sample_sizes
)

conversion_low, conversion_high = (
    confint_proportions_2indep(
        successes[0],
        sample_sizes[0],
        successes[1],
        sample_sizes[1],
        compare="diff",
        method="newcomb"
    )
)

add_result(
    "Night conversion (%)",
    free["converted"].mean() * 100,
    control["converted"].mean() * 100,
    (
        free["converted"].mean()
        - control["converted"].mean()
    ) * 100,
    conversion_low * 100,
    conversion_high * 100,
    conversion_p
)

# 9. Welch test for user-level metrics

def welch_analysis(metric, column):

    a = free[column].to_numpy(dtype=float)
    b = control[column].to_numpy(dtype=float)

    test = stats.ttest_ind(
        a, b, equal_var=False
    )

    difference = a.mean() - b.mean()

    va = a.var(ddof=1) / len(a)
    vb = b.var(ddof=1) / len(b)

    se = np.sqrt(va + vb)

    dof = (va + vb) ** 2 / (
        va ** 2 / (len(a) - 1)
        + vb ** 2 / (len(b) - 1)
    )

    critical = stats.t.ppf(0.975, dof)

    add_result(
        metric,
        a.mean(),
        b.mean(),
        difference,
        difference - critical * se,
        difference + critical * se,
        test.pvalue
    )

welch_analysis(
    "Night orders per assigned user",
    "night_orders"
)

welch_analysis(
    "GMV per assigned user (INR)",
    "total_gmv"
)

welch_analysis(
    "Contribution per assigned user (INR)",
    "total_margin"
)

# 10. Customer-level ratio inference
# AOV = total GMV / total orders.
# Margin/order = total contribution / total orders.
# Delta method accounts for repeated orders per user.

def ratio_estimate(group, numerator):

    y = group[numerator].to_numpy(dtype=float)
    x = group["night_orders"].to_numpy(dtype=float)

    ratio = y.sum() / x.sum()

    influence = (y - ratio * x) / x.mean()

    variance = (
        influence.var(ddof=1) / len(group)
    )

    return ratio, variance


def ratio_analysis(metric, numerator):

    a, va = ratio_estimate(free, numerator)
    b, vb = ratio_estimate(control, numerator)

    difference = a - b
    se = np.sqrt(va + vb)

    p_value = 2 * stats.norm.sf(
        abs(difference / se)
    )

    add_result(
        metric,
        a,
        b,
        difference,
        difference - 1.96 * se,
        difference + 1.96 * se,
        p_value
    )

ratio_analysis(
    "Night AOV (INR)",
    "total_gmv"
)

ratio_analysis(
    "Night contribution per order (INR)",
    "total_margin"
)

# 11. Experiment summary

experiment_summary = (
    users.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "count"),
        converted_users=("converted", "sum"),
        night_orders=("night_orders", "sum"),
        gmv=("total_gmv", "sum"),
        contribution=("total_margin", "sum")
    )
    .reset_index()
)

experiment_summary["conversion_pct"] = (
    experiment_summary["converted_users"]
    / experiment_summary["assigned_users"]
    * 100
)

experiment_summary["orders_per_user"] = (
    experiment_summary["night_orders"]
    / experiment_summary["assigned_users"]
)

experiment_summary["aov"] = (
    experiment_summary["gmv"]
    / experiment_summary["night_orders"]
)

experiment_summary["margin_per_order"] = (
    experiment_summary["contribution"]
    / experiment_summary["night_orders"]
)

# 12. Relative frequency lift

free_rate = free["night_orders"].mean()
control_rate = control["night_orders"].mean()

frequency_lift = (
    free_rate / control_rate - 1
) * 100

# 13. Weekly novelty effect

night["experiment_week"] = (
    (
        night["created_ist"].dt.normalize()
        - LAUNCH
    ).dt.days // 7
) + 1

weekly = (
    night.groupby(
        ["experiment_week", "experiment_group"]
    )
    .size()
    .unstack(fill_value=0)
    .reindex(range(1, 9), fill_value=0)
    .reindex(
        columns=["free_delivery", "control"],
        fill_value=0
    )
    .reset_index()
)

weekly["free_orders_per_user"] = (
    weekly["free_delivery"] / len(free)
)

weekly["control_orders_per_user"] = (
    weekly["control"] / len(control)
)

weekly["relative_lift_pct"] = (
    weekly["free_orders_per_user"]
    / weekly["control_orders_per_user"].replace(0, np.nan)
    - 1
) * 100

# Descriptive trend, not proof of a novelty effect.

trend = stats.linregress(
    weekly["experiment_week"],
    weekly["relative_lift_pct"]
)

# 14. Randomization audit report

randomization = pd.DataFrame([
    {
        "test": "Sample ratio mismatch",
        "p_value": srm_p,
        "description": "Expected 50:50 assignment"
    },
    {
        "test": "City distribution balance",
        "p_value": city_p,
        "description": "Chi-square independence test"
    },
    {
        "test": "Pre-launch order balance",
        "p_value": baseline_test.pvalue,
        "description": "Customer-level Welch t-test"
    }
])

randomization["balance_flag"] = np.where(
    randomization["p_value"] < 0.05,
    "Investigate",
    "No significant imbalance detected"
)

# 15. Export experiment results

statistical_results = pd.DataFrame(results)

statistical_results.to_csv(
    OUT / "experiment_statistics.csv",
    index=False
)

experiment_summary.to_csv(
    OUT / "experiment_summary.csv",
    index=False
)

weekly.to_csv(
    OUT / "experiment_weekly.csv",
    index=False
)

randomization.to_csv(
    OUT / "experiment_randomization.csv",
    index=False
)

users.to_csv(
    OUT / "experiment_customer_metrics.csv",
    index=False
)

# 16. Final validation

assert len(users) == len(assignments)

assert users["customer_id"].is_unique

assert users["night_orders"].sum() == len(night)

assert np.isclose(
    users["total_margin"].sum(),
    night["experiment_margin"].sum()
)

# 17. Print executive results

print("\nEXPERIMENT SUMMARY")
print(experiment_summary.round(4).to_string(index=False))

print("\nSTATISTICAL SIGNIFICANCE")
print(statistical_results.round(6).to_string(index=False))

print("\nFREQUENCY LIFT")
print(f"Relative lift: {frequency_lift:.2f}%")

print("\nWEEKLY NOVELTY ANALYSIS")
print(weekly.round(4).to_string(index=False))

print(f"\nWeekly lift slope: {trend.slope:.4f}")
print(f"Exploratory trend p-value: {trend.pvalue:.6f}")

print("\nALL EXPERIMENT VALIDATION CHECKS PASSED")
print("EXPERIMENT INTELLIGENCE ENGINE COMPLETED")