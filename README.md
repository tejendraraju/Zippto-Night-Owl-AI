
# 🌙 ZIPPTO NIGHT OWL

### AI-Assisted Profitability & Growth Intelligence Platform

![Python](https://img.shields.io/badge/Python-Analytics-3776AB)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)
![DuckDB](https://img.shields.io/badge/DuckDB-SQL-FFD700)
![Plotly](https://img.shields.io/badge/Plotly-Visualization-6366F1)
![India AI Open](https://img.shields.io/badge/India_AI_Open-2026-8B5CF6)

> Turning late-night delivery data into strategic business decisions.

## 🏆 Competition

- India AI Open 2026
- Round 2 — Build
- Data Analyst (Gen AI)
- Individual Project
- Author: Buggala Tejendra Raju

## 🎯 Business Problem

Zippto introduced midnight-to-4 AM grocery delivery
across four cities.

The CFO believes night deliveries destroy profitability,
while the Growth team believes they build customer habits.

This platform evaluates both perspectives through
financial analytics, customer behaviour analysis,
randomized experimentation and interactive dashboards.

## 📊 Key Business Findings

| Business Metric | Result |
|---|---:|
| Delivered Orders Since Launch | 173,726 |
| Gross GMV | INR 9.70 Crore |
| Average Order Value | INR 558.37 |
| Night Order Share | 16.89% |
| Night Repeat Rate | 85.72% |
| Day Contribution per Order | INR 97.17 |
| Night Contribution per Order | INR -21.52 |
| Free Delivery Frequency Lift | +14.85% |
| Worst Performing Night City | Hyderabad |
| Hyderabad Night Margin | INR -52.14 |

## 💡 Strategic Recommendation

### Optimize Before Expansion

Night delivery demonstrates strong repeat purchasing
but currently generates negative contribution margin.

Prioritize operational efficiency, store utilization
and controlled delivery-fee experiments before
expanding the service.

Repeat purchasing alone does not establish causal
habit formation.

## 🚀 Platform Modules

| Module | Purpose |
|---|---|
| Executive Dashboard | Business KPIs and interactive analytics |
| Data Quality Lab | Cleaning, auditing and validation |
| Unit Economics Engine | Revenue and cost reconciliation |
| Experiment Intelligence | A/B testing and statistical analysis |
| Business Answers | 12 reproducible SQL answers |
| CFO Decision Centre | Evidence-based strategic recommendations |

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Raw Dataset] --> B[Data Quality Validation]
    B --> C[Data Cleaning Pipeline]
    C --> D[Unit Economics Engine]
    D --> E[DuckDB SQL Analytics]
    D --> F[Experiment Intelligence]
    E --> G[Streamlit Dashboard]
    F --> G
    G --> H[CFO Decision Centre]
    H --> I[Strategic Business Reports]
```

## 🧹 Data Quality

The analytical pipeline addresses:

- Duplicate order records
- Inconsistent city spellings
- Mixed UTC and IST timestamps
- Negative refund records
- Test orders
- Financial reconciliation
- Data validation checks

## 💰 Unit Economics

Contribution margin is calculated using:

Net revenue after discounts
minus rider costs
minus packaging costs
minus applicable night store costs.

The analysis includes fixed costs from store-nights
with zero delivered orders.

## 🧪 Experiment Intelligence

The free-delivery experiment evaluates:

- Randomization balance
- Customer conversion
- Orders per assigned user
- Average order value
- Contribution margin
- Statistical significance
- Confidence intervals
- Weekly novelty effects

## 🛠️ Technology Stack

- Python
- Pandas
- NumPy
- DuckDB
- SQL
- Streamlit
- Plotly
- SciPy
- Statsmodels
- ReportLab

## 📁 Project Structure

    Zippto-Night-Owl-AI/
    ├── .streamlit/
    ├── assets/
    ├── data/
    ├── pages/
    ├── queries/
    ├── reports/
    ├── src/
    ├── tests/
    ├── app.py
    ├── requirements.txt
    ├── .gitignore
    └── README.md

## ⚙️ Local Installation

Install dependencies:

    python -m pip install -r requirements.txt

Obtain the official competition dataset and extract
the required source files into data/raw/.

Execute the analytical pipeline:

    python src/data_quality.py
    python src/clean_data.py
    python src/unit_economics.py
    python src/business_questions.py
    python src/experiment_analysis.py
    python src/generate_report.py

Launch the application:

    python -m streamlit run app.py

## 📑 Business Reports

- [Strategic Analysis Report](reports/Zippto_Strategic_Analysis.pdf)
- [CFO Decision Memo](reports/CFO_Decision_Memo.pdf)
- [12 Business Answers](reports/12_business_answers.xlsx)

## 🤖 AI Judgment

Generative AI assisted with code development,
SQL drafting, analytical reasoning, visualization
and report generation.

AI-generated outputs require validation through
reproducible calculations and human review.

## ⚠️ Limitations

- Repeat purchasing does not prove causal habit formation.
- Fixed-cost allocation may differ from avoidable costs.
- Experiment conclusions depend on statistical assumptions.
- Dataset redistribution is subject to competition permissions.

## 👨‍💻 Author

**Buggala Tejendra Raju**

B.Tech — 2027 Batch

India AI Open 2026 | Data Analyst (Gen AI)

---

**ZIPPTO NIGHT OWL**

Data → Intelligence → Business Decisions
