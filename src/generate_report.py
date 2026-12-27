
"""
ZIPPTO NIGHT OWL
Strategic Business Analysis & CFO Memorandum
India AI Open 2026 | Data Analyst (Gen AI)
Author: Buggala Tejendra Raju
"""

from pathlib import Path
from xml.sax.saxutils import escape
import json
import pandas as pd

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet, ParagraphStyle
)
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, PageBreak,
    Preformatted
)
from reportlab.graphics.shapes import (
    Drawing, Rect, String, Line
)

# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
QUERIES = ROOT / "queries"

REPORTS.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#10182E")
PURPLE = colors.HexColor("#635BDB")
LIGHT = colors.HexColor("#F1F5F9")
GRAY = colors.HexColor("#64748B")
GREEN = colors.HexColor("#15803D")
RED = colors.HexColor("#BE123C")

AUTHOR = "Buggala Tejendra Raju"

# ==================================================
# 2. LOAD ANALYTICAL RESULTS
# ==================================================

orders = pd.read_csv(DATA / "economics_orders.csv")

quality = pd.read_csv(
    DATA / "data_quality_report.csv"
)

economics = pd.read_csv(
    DATA / "day_night_economics.csv"
)

cities = pd.read_csv(
    DATA / "city_economics.csv"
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

randomization = pd.read_csv(
    DATA / "experiment_randomization.csv"
)

weekly = pd.read_csv(
    DATA / "experiment_weekly.csv"
)

balance = pd.read_csv(
    DATA / "experiment_city_balance.csv"
)

answers = pd.read_csv(
    REPORTS / "12_business_answers.csv"
)

with open(
    DATA / "cleaning_summary.json",
    encoding="utf-8"
) as f:
    cleaning = json.load(f)

print("All report source files loaded.")

# ==================================================
# 3. EXECUTIVE BUSINESS METRICS
# ==================================================

launch = orders.loc[
    orders["since_launch"].astype(str)
    .str.lower().isin(["true", "1"])
].copy()

night = launch.loc[
    launch["hour_band"].str.lower() == "night"
]

day = launch.loc[
    launch["hour_band"].str.lower() == "day"
]

assert len(night) > 0 and len(day) > 0

night_row = economics.loc[
    economics["hour_band"].str.lower() == "night"
].iloc[0]

day_row = economics.loc[
    economics["hour_band"].str.lower() == "day"
].iloc[0]

night_margin = float(night_row["margin_per_order"])
day_margin = float(day_row["margin_per_order"])

idle_cost = calendar["idle_store_cost"].sum()

night_total = (
    night["contribution_margin"].sum()
    - idle_cost
)

# Reconcile order-level and summary economics.

assert abs(
    night_total / len(night) - night_margin
) < 0.02, "Night margin reconciliation failed."

night_share = len(night) / len(launch) * 100

repeat_rate = (
    night.groupby("customer_id").size() >= 2
).mean() * 100

gmv = launch["gmv"].sum()
net_gmv = launch["net_gmv"].sum()

aov = launch["gmv"].mean()

night_ontime = (
    night["on_time"].astype(str)
    .str.lower().isin(["true", "1"])
).mean() * 100

day_ontime = (
    day["on_time"].astype(str)
    .str.lower().isin(["true", "1"])
).mean() * 100

worst = cities.loc[
    cities["hour_band"].str.lower() == "night"
].dropna(
    subset=["margin_per_order"]
).sort_values(
    "margin_per_order"
).iloc[0]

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
    statistics["metric"].str.contains(
        "contribution per assigned user",
        case=False,
        na=False
    )
]

if effect.empty:
    raise ValueError(
        "Contribution effect metric not found. "
        "Check experiment_statistics.csv."
    )

effect = effect.iloc[0]

if night_margin < 0:
    decision = "OPTIMIZE BEFORE EXPANSION"
    recommendation = (
        "Avoid broad night-delivery expansion. "
        "Run a controlled profitability improvement "
        "pilot while protecting customer demand."
    )
else:
    decision = "CONTROLLED EXPANSION"
    recommendation = (
        "Consider selective expansion in profitable "
        "locations after validating incremental costs."
    )

if effect["ci_upper"] < 0:
    pricing = (
        "Review blanket free delivery because its "
        "estimated contribution effect is negative."
    )
elif effect["ci_lower"] > 0:
    pricing = (
        "Free delivery shows a positive estimated "
        "contribution effect. Validate before scaling."
    )
else:
    pricing = (
        "The contribution effect remains uncertain. "
        "Continue controlled experimentation."
    )

# ==================================================
# 4. PROFESSIONAL DOCUMENT STYLES
# ==================================================

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="CoverTitle",
    fontName="Helvetica-Bold",
    fontSize=34,
    leading=40,
    textColor=NAVY,
    spaceAfter=18
))

styles.add(ParagraphStyle(
    name="SectionTitle",
    fontName="Helvetica-Bold",
    fontSize=21,
    leading=26,
    textColor=NAVY,
    spaceBefore=8,
    spaceAfter=14
))

styles.add(ParagraphStyle(
    name="SubTitle",
    fontName="Helvetica-Bold",
    fontSize=13,
    leading=17,
    textColor=PURPLE,
    spaceBefore=12,
    spaceAfter=7
))

styles.add(ParagraphStyle(
    name="ReportBody",
    fontName="Helvetica",
    fontSize=10,
    leading=15,
    textColor=NAVY,
    spaceAfter=9
))

styles.add(ParagraphStyle(
    name="SmallCell",
    fontName="Helvetica",
    fontSize=8,
    leading=11,
    textColor=NAVY,
    wordWrap="CJK"
))

styles.add(ParagraphStyle(
    name="HeaderCell",
    fontName="Helvetica-Bold",
    fontSize=8,
    leading=11,
    textColor=colors.white
))

styles.add(ParagraphStyle(
    name="MemoBody",
    fontName="Helvetica",
    fontSize=10,
    leading=13,
    textColor=NAVY,
    spaceAfter=7
))

styles.add(ParagraphStyle(
    name="SQLStyle",
    fontName="Courier",
    fontSize=7,
    leading=10,
    textColor=NAVY
))

# ==================================================
# 5. REUSABLE REPORT COMPONENTS
# ==================================================

def para(text, style="ReportBody"):
    return Paragraph(
        escape(str(text)).replace("\n", "<br/>"),
        styles[style]
    )


def heading(text):
    return para(text, "SectionTitle")


def subheading(text):
    return para(text, "SubTitle")


def format_value(value):

    if pd.isna(value):
        return "N/A"

    if isinstance(value, float):

        if value != 0 and abs(value) < 0.001:
            return f"{value:.3e}"

        return f"{value:,.3f}"

    return str(value)


def dataframe_table(df, width=495):

    df = df.copy()

    headers = [
        Paragraph(
            escape(str(c).replace("_", " ").title()),
            styles["HeaderCell"]
        )
        for c in df.columns
    ]

    rows = [headers]

    for row in df.itertuples(index=False, name=None):

        rows.append([
            para(format_value(v), "SmallCell")
            for v in row
        ])

    table = Table(
        rows,
        colWidths=[width / len(df.columns)]
        * len(df.columns),
        repeatRows=1,
        hAlign="LEFT"
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, LIGHT]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("LINEBELOW", (0, 0), (-1, 0), 1, PURPLE)
    ]))

    return table


def footer(canvas, doc):

    canvas.saveState()

    w, h = A4

    canvas.setFillColor(NAVY)
    canvas.rect(0, h - 25, w, 25, fill=1, stroke=0)

    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 8)

    canvas.drawString(
        42, h - 16,
        "ZIPPTO NIGHT OWL | INDIA AI OPEN 2026"
    )

    canvas.setStrokeColor(PURPLE)
    canvas.line(42, 38, w - 42, 38)

    canvas.setFillColor(GRAY)
    canvas.setFont("Helvetica", 8)

    canvas.drawString(42, 25, AUTHOR)

    canvas.drawRightString(
        w - 42, 25, f"Page {doc.page}"
    )

    canvas.restoreState()


def build_pdf(filename, story):

    document = SimpleDocTemplate(
        str(REPORTS / filename),
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=48,
        bottomMargin=52,
        title=filename.replace("_", " "),
        author=AUTHOR
    )

    document.build(
        story,
        onFirstPage=footer,
        onLaterPages=footer
    )


def margin_chart(labels, values):

    drawing = Drawing(495, 180)

    maximum = max(
        max(abs(v) for v in values), 1
    )

    zero = 290
    scale = 140 / maximum

    drawing.add(Line(
        zero, 20, zero, 160,
        strokeColor=GRAY
    ))

    for i, (label, value) in enumerate(
        zip(labels, values)
    ):

        y = 125 - i * 65

        drawing.add(String(
            5, y + 8, str(label),
            fontSize=11,
            fillColor=NAVY
        ))

        start = zero if value >= 0 else (
            zero + value * scale
        )

        drawing.add(Rect(
            start, y,
            abs(value) * scale, 25,
            fillColor=GREEN if value >= 0 else RED,
            strokeColor=None
        ))

        drawing.add(String(
            5, y - 12,
            f"INR {value:,.2f} per order",
            fontSize=9,
            fillColor=GRAY
        ))

    return drawing

# ==================================================
# 6. ONE-PAGE CFO MEMORANDUM
# ==================================================

def memo_content():

    return [
        heading("CFO Decision Memorandum"),

        para(
            "TO: Chief Financial Officer | Zippto\n"
            f"FROM: {AUTHOR}\n"
            "SUBJECT: Night delivery profitability",
            "MemoBody"
        ),

        subheading(decision),

        para(recommendation, "MemoBody"),

        subheading("Three supporting findings"),

        para(
            f"1. Profitability: Night contribution is "
            f"INR {night_margin:,.2f} per order versus "
            f"INR {day_margin:,.2f} during the day. "
            f"Night contribution totals INR "
            f"{night_total:,.0f}, including idle costs.",
            "MemoBody"
        ),

        para(
            f"2. Customer demand: Night orders represent "
            f"{night_share:.2f}% of launch-period orders. "
            f"Night repeat rate is {repeat_rate:.2f}%. "
            "Repeat behaviour alone does not establish "
            "incremental habit formation.",
            "MemoBody"
        ),

        para(
            f"3. Experiment: Free delivery frequency "
            f"lift is {lift:+.2f}%. Estimated contribution "
            f"difference per assigned user is INR "
            f"{effect['difference']:.2f}, with 95% CI "
            f"[{effect['ci_lower']:.2f}, "
            f"{effect['ci_upper']:.2f}].",
            "MemoBody"
        ),

        subheading("Recommended actions"),

        para(
            f"Prioritize {worst['city']} "
            f"(INR {worst['margin_per_order']:.2f} "
            f"per night order). Optimize store utilization "
            f"and rider costs. {pricing}",
            "MemoBody"
        ),

        subheading("Risks and decision gate"),

        para(
            "Fee changes may reduce demand. Capacity "
            "reductions may damage delivery reliability. "
            "Allocated fixed costs are not necessarily "
            "avoidable. Expand only after demonstrating "
            "positive incremental contribution and "
            "acceptable service quality.",
            "MemoBody"
        ),

        para(
            "Proposed review horizon: four weeks.",
            "MemoBody"
        )
    ]


build_pdf(
    "CFO_Decision_Memo.pdf",
    memo_content()
)

# ==================================================
# 7. COMPLETE STRATEGIC ANALYSIS REPORT
# ==================================================

story = []

# COVER PAGE

story.append(Spacer(1, 85))

story.append(subheading(
    "INDIA AI OPEN 2026 | ROUND 2"
))

story.append(para(
    "ZIPPTO\nNIGHT OWL",
    "CoverTitle"
))

story.append(heading(
    "Profitability & Growth Intelligence"
))

story.append(para(
    "Strategic Business Analysis Report"
))

story.append(Spacer(1, 25))

cover_metrics = pd.DataFrame([
    ["Delivered orders since launch",
     f"{len(launch):,}"],
    ["Gross GMV",
     f"INR {gmv / 10000000:.2f} crore"],
    ["Average order value",
     f"INR {aov:.2f}"],
    ["Night order share",
     f"{night_share:.2f}%"],
    ["Night repeat rate",
     f"{repeat_rate:.2f}%"]
], columns=["Executive KPI", "Result"])

story.append(dataframe_table(cover_metrics))

story.append(Spacer(1, 40))

story.append(para(
    f"Prepared by: {AUTHOR}\n"
    "Data Analyst (Gen AI)\n"
    "December 2026"
))

story.append(PageBreak())

# EXECUTIVE SUMMARY

story.append(heading("01 | Executive Summary"))

story.append(subheading(decision))

story.append(para(recommendation))

story.append(para(
    "Zippto launched midnight-to-4 AM delivery "
    "across four cities. This analysis evaluates "
    "financial sustainability, customer engagement "
    "and the randomized free-delivery experiment."
))

story.append(dataframe_table(pd.DataFrame([
    ["Delivered orders", len(launch)],
    ["Gross GMV (INR)", gmv],
    ["Net GMV (INR)", net_gmv],
    ["Night orders", len(night)],
    ["Day orders", len(day)],
    ["Night share (%)", night_share],
    ["Night repeat rate (%)", repeat_rate],
    ["Night on-time (%)", night_ontime],
    ["Day on-time (%)", day_ontime],
    ["Night margin/order (INR)", night_margin],
    ["Day margin/order (INR)", day_margin]
], columns=["Metric", "Value"])))

story.append(subheading("Analytical scope"))

story.append(para(
    "Night orders are placed from 00:00 inclusive "
    "to 04:00 exclusive in IST. Launch-period "
    "analysis begins on 28 September 2026. "
    "Business question 1 covers the full dataset."
))

story.append(PageBreak())

# DATA QUALITY

story.append(heading("02 | Data Quality & Validation"))

story.append(para(
    "The cleaning pipeline addresses duplicate rows, "
    "city spelling inconsistencies, mixed UTC/IST "
    "timestamps, negative refund records and test orders."
))

story.append(dataframe_table(quality))

story.append(subheading("Cleaning reconciliation"))

story.append(dataframe_table(pd.DataFrame(
    list(cleaning.items()),
    columns=["Validation metric", "Result"]
)))

story.append(para(
    "Converting timestamps to IST before classifying "
    "night orders is essential. Refund rows must be "
    "linked to their original orders rather than counted "
    "as additional delivered orders."
))

story.append(PageBreak())

# UNIT ECONOMICS

story.append(heading("03 | Unit Economics"))

story.append(para(
    "Contribution margin is calculated from net "
    "revenue after discounts, less rider, packaging "
    "and applicable night store costs. The complete "
    "store-night calendar captures fixed costs even "
    "when no orders are delivered."
))

story.append(margin_chart(
    ["Day delivery", "Night delivery"],
    [day_margin, night_margin]
))

story.append(dataframe_table(
    economics[[
        "hour_band", "orders", "gmv",
        "net_revenue", "margin_per_order"
    ]]
))

story.append(subheading("Cost reconciliation"))

story.append(dataframe_table(
    economics[[
        "hour_band", "rider_cost",
        "packaging_cost", "allocated_store_cost",
        "idle_store_cost", "contribution"
    ]]
))

story.append(para(
    f"Total idle store-night cost: "
    f"INR {idle_cost:,.2f}."
))

story.append(para(
    f"Total night contribution after idle costs: "
    f"INR {night_total:,.2f}."
))

story.append(PageBreak())

# CITY INTELLIGENCE

story.append(heading("04 | City Performance"))

story.append(dataframe_table(
    cities[[
        "city", "hour_band", "orders",
        "net_gmv", "margin_per_order"
    ]].sort_values(
        ["hour_band", "margin_per_order"]
    )
))

story.append(subheading(
    "Priority city for investigation"
))

story.append(para(
    f"{worst['city']} has the lowest night "
    f"contribution margin per order at INR "
    f"{worst['margin_per_order']:.2f}."
))

story.append(para(
    "Investigate order density, store utilization "
    "and rider costs before making store closure "
    "or capacity reduction decisions."
))

story.append(PageBreak())

# EXPERIMENT

story.append(heading("05 | Experiment Intelligence"))

story.append(para(
    "The free-delivery and control groups are "
    "evaluated using assigned users as the "
    "denominator for conversion and frequency."
))

story.append(subheading("Randomization checks"))

story.append(dataframe_table(randomization))

story.append(subheading("City balance"))

story.append(dataframe_table(balance))

story.append(subheading("Experiment outcomes"))

story.append(dataframe_table(
    experiment[[
        "experiment_group",
        "assigned_users",
        "conversion_pct",
        "orders_per_user",
        "aov",
        "margin_per_order"
    ]]
))

story.append(para(
    f"Relative night-order frequency lift: "
    f"{lift:+.2f}%."
))

story.append(PageBreak())

story.append(heading(
    "06 | Statistical Evidence"
))

story.append(dataframe_table(
    statistics[[
        "metric", "difference",
        "ci_lower", "ci_upper",
        "p_value", "significant_5pct"
    ]]
))

story.append(para(
    "Confidence intervals describe uncertainty "
    "in estimated treatment effects. Statistical "
    "significance does not guarantee commercial "
    "importance. Multiple comparisons and fixed-cost "
    "allocation assumptions should be considered."
))

story.append(subheading("Novelty effect"))

story.append(dataframe_table(
    weekly[[
        "experiment_week",
        "free_orders_per_user",
        "control_orders_per_user",
        "relative_lift_pct"
    ]]
))

story.append(para(
    "Compare relative lift across experiment weeks "
    "to assess whether the initial response persists. "
    "Weekly variation alone is not proof of a "
    "statistically significant novelty effect."
))

story.append(PageBreak())

# BUSINESS QUESTIONS

story.append(heading("07 | Twelve Business Questions"))

questions = [
    "Delivered orders after cleaning: all 16 weeks",
    "Net GMV by city since launch, ranked",
    "Night order share since launch",
    "Average order value: night versus day",
    "On-time delivery: night versus day",
    "Contribution margin per order: night versus day",
    "City with the lowest night margin per order",
    "Night customer repeat rate",
    "Refund rate: night versus day",
    "Duplicate order rows removed",
    "Raw rows with UTC timestamps",
    "Experiment frequency and relative lift"
]

for i, question in enumerate(questions, start=1):

    story.append(subheading(f"Q{i:02d} | {question}"))

    result_path = QUERIES / f"q{i:02d}_result.csv"
    sql_path = QUERIES / f"q{i:02d}.sql"

    # Support both q01.sql and q1.sql naming.

    if not result_path.exists():
        result_path = QUERIES / f"q{i}_result.csv"

    if not sql_path.exists():
        sql_path = QUERIES / f"q{i}.sql"

    if not result_path.exists():
        raise FileNotFoundError(result_path)

    if not sql_path.exists():
        raise FileNotFoundError(sql_path)

    result = pd.read_csv(result_path)

    story.append(dataframe_table(result))

    story.append(Spacer(1, 8))

    story.append(para(
        "Reproducible SQL query:",
        "SubTitle"
    ))

    sql = sql_path.read_text(encoding="utf-8")

    story.append(Preformatted(
        sql,
        styles["SQLStyle"],
        maxLineLength=105
    ))

    story.append(Spacer(1, 15))

    if i in [3, 6, 9]:
        story.append(PageBreak())

story.append(PageBreak())

# AI JUDGMENT

story.append(heading("08 | AI Judgment"))

story.append(subheading("Where AI assisted"))

story.append(para(
    "Generative AI assisted with Python development, "
    "SQL drafting, statistical analysis, dashboard "
    "design and report generation."
))

story.append(subheading("How outputs were checked"))

story.append(para(
    "The project includes cleaning validations, "
    "cost reconciliation checks and experiment "
    "customer-count assertions. The report generator "
    "also reconciles aggregate night contribution "
    "with the unit economics summary."
))

story.append(subheading(
    "AI-generated approach requiring correction"
))

story.append(para(
    "Allocating idle store costs only through observed "
    "night orders can omit store-nights with zero orders. "
    "The aggregate CFO calculation instead includes "
    "the complete idle store-night cost ledger."
))

story.append(para(
    "This is a methodological risk identified during "
    "AI-assisted development. Confirm the actual "
    "correction against the project code before "
    "describing it as an observed AI error."
))

story.append(subheading("Limitations"))

story.append(para(
    "Repeat purchasing does not establish causal habit "
    "formation. Fixed-cost allocations do not necessarily "
    "represent avoidable costs. Experiment findings "
    "depend on valid randomization, consistent measurement "
    "and appropriate statistical assumptions."
))

story.append(PageBreak())

# CFO MEMO INSIDE THE MAIN REPORT

story.extend(memo_content())

# GENERATE FINAL REPORT

build_pdf(
    "Zippto_Strategic_Analysis.pdf",
    story
)

print("\n" + "=" * 55)
print("ZIPPTO NIGHT OWL")
print("REPORT GENERATION COMPLETED")
print("=" * 55)

print("\nDelivered orders:", len(launch))
print("Night margin:", round(night_margin, 2))
print("Day margin:", round(day_margin, 2))
print("Night repeat rate:", round(repeat_rate, 2))
print("Frequency lift:", round(lift, 2))

print("\nGenerated files:")

for file in REPORTS.glob("*.pdf"):
    print(file.name)

print("\nALL REPORTS GENERATED SUCCESSFULLY")
