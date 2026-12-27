"""
ZIPPTO NIGHT OWL
Module: SQL Business Intelligence
Purpose: Answer all 12 mandatory business questions.
"""

from pathlib import Path
import duckdb
import pandas as pd
import json

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
QUERIES = ROOT / "queries"
REPORTS = ROOT / "reports"

QUERIES.mkdir(exist_ok=True)
REPORTS.mkdir(exist_ok=True)

print("=" * 65)
print("ZIPPTO | SQL BUSINESS INTELLIGENCE ENGINE")
print("=" * 65)

# 1. Initialize DuckDB

con = duckdb.connect()

# 2. Load analytical tables

tables = {
    "raw_orders": RAW / "orders.csv",
    "cleaned_orders": OUT / "cleaned_orders.csv",
    "economics": OUT / "economics_orders.csv",
    "store_calendar": OUT / "store_night_calendar.csv",
    "assignments": RAW / "experiment_assignment.csv"
}

for name, path in tables.items():

    frame = pd.read_csv(path)

    con.register(name, frame)

    print(f"Loaded {name}: {len(frame):,} rows")

# 3. Define all 12 business questions

questions = [

    # QUESTION 1
    (
        1,
        "Total cleaned delivered orders",
        """
        SELECT COUNT(*) AS delivered_orders
        FROM cleaned_orders
        """
    ),

    # QUESTION 2
    (
        2,
        "Net GMV by city since launch",
        """
        SELECT
            RANK() OVER (
                ORDER BY SUM(net_gmv) DESC
            ) AS city_rank,
            city,
            ROUND(SUM(net_gmv), 2) AS net_gmv
        FROM economics
        GROUP BY city
        ORDER BY city_rank
        """
    ),

    # QUESTION 3
    (
        3,
        "Share of night orders",
        """
        SELECT
            COUNT(*) AS total_orders,
            COUNT(*) FILTER (
                WHERE is_night
            ) AS night_orders,
            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE is_night
                ) / COUNT(*),
                2
            ) AS night_share_pct
        FROM economics
        """
    ),

    # QUESTION 4
    (
        4,
        "Average order value by hour band",
        """
        SELECT
            hour_band,
            ROUND(AVG(gmv), 2) AS aov
        FROM economics
        GROUP BY hour_band
        ORDER BY hour_band
        """
    ),

    # QUESTION 5
    (
        5,
        "On-time delivery percentage",
        """
        SELECT
            hour_band,
            ROUND(
                AVG(CAST(on_time AS INTEGER))
                * 100,
                2
            ) AS on_time_pct
        FROM economics
        GROUP BY hour_band
        ORDER BY hour_band
        """
    ),

    # QUESTION 6
    (
        6,
        "Contribution margin per order",
        """
        WITH band AS (
            SELECT
                hour_band,
                COUNT(*) AS orders,
                SUM(contribution_margin) AS cm
            FROM economics
            GROUP BY hour_band
        ),
        idle AS (
            SELECT
                SUM(idle_store_cost) AS idle_cost
            FROM store_calendar
        )
        SELECT
            hour_band,
            orders,
            ROUND(
                (
                    cm - CASE
                        WHEN hour_band = 'Night'
                        THEN idle_cost
                        ELSE 0
                    END
                ) / orders,
                2
            ) AS margin_per_order
        FROM band
        CROSS JOIN idle
        ORDER BY hour_band
        """
    ),

    # QUESTION 7
    (
        7,
        "Worst-performing night city",
        """
        WITH city_margin AS (
            SELECT
                city,
                COUNT(*) AS orders,
                SUM(contribution_margin) AS cm
            FROM economics
            WHERE is_night
            GROUP BY city
        ),
        idle AS (
            SELECT
                city,
                SUM(idle_store_cost) AS idle_cost
            FROM store_calendar
            GROUP BY city
        )
        SELECT
            c.city,
            c.orders,
            ROUND(
                (
                    c.cm - COALESCE(i.idle_cost, 0)
                ) / c.orders,
                2
            ) AS margin_per_order
        FROM city_margin c
        LEFT JOIN idle i
            ON c.city = i.city
        ORDER BY margin_per_order
        LIMIT 1
        """
    ),

    # QUESTION 8
    (
        8,
        "Night customer repeat rate",
        """
        WITH customer_orders AS (
            SELECT
                customer_id,
                COUNT(*) AS night_orders
            FROM economics
            WHERE is_night
            GROUP BY customer_id
        )
        SELECT
            COUNT(*) AS night_customers,
            COUNT(*) FILTER (
                WHERE night_orders >= 2
            ) AS repeat_customers,
            ROUND(
                100.0 * COUNT(*) FILTER (
                    WHERE night_orders >= 2
                ) / COUNT(*),
                2
            ) AS repeat_rate_pct
        FROM customer_orders
        """
    ),

    # QUESTION 9
    (
        9,
        "Refund rate by hour band",
        """
        SELECT
            hour_band,
            ROUND(
                SUM(refund_gmv) * 100.0
                / NULLIF(SUM(gmv), 0),
                2
            ) AS refund_rate_pct
        FROM economics
        GROUP BY hour_band
        ORDER BY hour_band
        """
    ),

    # QUESTION 10
    (
        10,
        "Duplicate order rows removed",
        """
        SELECT
            COUNT(*) - COUNT(DISTINCT order_id)
                AS duplicates_removed
        FROM raw_orders
        """
    ),

    # QUESTION 11
    (
        11,
        "Raw UTC timestamp rows",
        """
        SELECT
            COUNT(*) AS utc_rows
        FROM raw_orders
        WHERE CAST(created_at AS VARCHAR)
            LIKE '%Z'
        """
    ),

    # QUESTION 12
    (
        12,
        "Experiment frequency and relative lift",
        """
        WITH user_counts AS (
            SELECT
                experiment_group,
                COUNT(DISTINCT customer_id)
                    AS assigned_users
            FROM assignments
            GROUP BY experiment_group
        ),
        order_counts AS (
            SELECT
                experiment_group,
                COUNT(*) AS night_orders
            FROM economics
            WHERE is_night
            GROUP BY experiment_group
        ),
        rates AS (
            SELECT
                u.experiment_group,
                u.assigned_users,
                COALESCE(o.night_orders, 0)
                    AS night_orders,
                COALESCE(o.night_orders, 0)
                    * 1.0 / u.assigned_users
                    AS orders_per_user
            FROM user_counts u
            LEFT JOIN order_counts o
                ON u.experiment_group =
                   o.experiment_group
        )
        SELECT
            experiment_group,
            assigned_users,
            night_orders,
            ROUND(orders_per_user, 4)
                AS orders_per_user,
            ROUND(
                100.0 * (
                    orders_per_user /
                    NULLIF(
                        (
                            SELECT orders_per_user
                            FROM rates
                            WHERE experiment_group =
                                'control'
                        ), 0
                    ) - 1
                ), 2
            ) AS lift_vs_control_pct
        FROM rates
        ORDER BY experiment_group
        """
    )
]

# 4. Execute every SQL query

answer_table = []
all_sql = []

for number, question, sql in questions:

    print("\n" + "=" * 65)
    print(f"Q{number}: {question}")
    print("=" * 65)

    result = con.execute(sql).df()

    print(result.to_string(index=False))

    result.to_csv(
        QUERIES / f"q{number:02d}_result.csv",
        index=False
    )

    (QUERIES / f"q{number:02d}.sql").write_text(
        sql.strip() + ";\n",
        encoding="utf-8"
    )

    answer = " | ".join(
        ", ".join(
            f"{key}: {value}"
            for key, value in row.items()
        )
        for row in result.to_dict("records")
    )

    answer_table.append({
        "question_number": number,
        "question": question,
        "answer": answer,
        "sql_query": sql.strip()
    })

    all_sql.append(
        f"-- Q{number}: {question}\n"
        + sql.strip()
        + ";\n"
    )

# 5. Export consolidated answer table

answers = pd.DataFrame(answer_table)

answers.to_csv(
    REPORTS / "12_business_answers.csv",
    index=False
)

answers.to_excel(
    REPORTS / "12_business_answers.xlsx",
    index=False
)

(QUERIES / "all_business_queries.sql").write_text(
    "\n\n".join(all_sql),
    encoding="utf-8"
)

# 6. Validation

assert len(answers) == 12

assert answers["answer"].notna().all()

assert answers["question_number"].is_unique

assert con.execute("""
    SELECT COUNT(*) FROM economics
""").fetchone()[0] == con.execute("""
    SELECT COUNT(*)
    FROM cleaned_orders
    WHERE since_launch
""").fetchone()[0]

con.close()

print("\n" + "=" * 65)
print("ALL 12 BUSINESS QUESTIONS ANSWERED")
print("SQL VALIDATION PASSED")
print("BUSINESS INTELLIGENCE ENGINE COMPLETED")
print("=" * 65)