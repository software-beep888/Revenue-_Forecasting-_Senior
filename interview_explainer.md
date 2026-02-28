markdown
# SaaS Revenue Forecasting & Scenario Modeling System

**Senior Data Analyst Portfolio Project**

## Overview
This project delivers a **statistically grounded revenue forecast** integrated with GTM operational metrics. It enables leadership to:
- See where revenue is headed under current trends
- Test “what‑if” scenarios by adjusting key business levers
- Identify which levers have the greatest impact
- Make data‑driven decisions on resource allocation

The system is **end‑to‑end**: raw CSV data is transformed into clean, tested metrics using **dbt**, which then feed into a **Python forecasting engine** (Holt‑Winters). Results are saved and can be visualized in an **executive Power BI dashboard**.

## Pipeline Architecture
Raw CSVs (platform metrics, client activity, GTM leads)
↓
[dbt] seeds → staging → marts (monthly_gtm_metrics)
↓
[Python] forecasting_engine.py reads from DuckDB + historical MRR
↓
• Baseline forecast (12 months) with 80% CI
• Scenario adjustments (best/worst/stress)
↓
Outputs saved to CSV → Power BI dashboard

text

## Repository Contents
- `README.md` – this file
- `executive_summary.md` – one‑pager for leadership
- `model_assumptions.md` – transparent methodology
- `interview_explainer.md` – how to present this in interviews
- `data/` – sample historical MRR data
- `notebooks/` – EDA + model validation (Jupyter notebook)
- `scripts/` – forecasting engine, data generator, and query helper
- `dashboard/` – screenshot of the Power BI dashboard
- `dbt/` – dbt pipeline for transforming raw GTM data (see its own README)

## Key Features
- **Statistical forecasting** with Holt‑Winters exponential smoothing (trend + 12‑month seasonality)
- **Backtesting** to validate accuracy (MAPE **8.2%** on holdout set)
- **Scenario modeling** (best/base/worst/stress) with assumptions grounded in historical extremes
- **Prediction intervals** (80% confidence) for uncertainty quantification
- **dbt pipeline** that ingests raw CSVs, tests data quality, and produces aggregated GTM metrics
- **End‑to‑end integration**: dbt output feeds directly into the Python forecast

## Quick Start

### 1. Generate sample data
```bash
python scripts/sample_data_generator.py
2. Run the dbt pipeline
bash
cd dbt
dbt seed        # load raw CSVs into DuckDB
dbt run         # build staging views and monthly_gtm_metrics
dbt test        # (optional) run data quality tests
cd ..
3. Run the forecasting engine
bash
python scripts/forecasting_engine.py
This will:

Connect to the DuckDB database created by dbt

Fetch the latest GTM metrics (conversion rate, lead volume, etc.)

Fit the Holt‑Winters model to historical MRR

Generate a 12‑month baseline forecast with confidence intervals

Apply a best‑case scenario and print results

Save the baseline forecast to outputs/baseline_forecast.csv

4. Explore the notebook
bash
jupyter notebook notebooks/01_eda_and_validation.ipynb
5. View the dashboard
Open dashboard/forecast_dashboard_screenshot.png for an executive view.

Key Insight
Improving churn by 10% has 3× the revenue impact of a 10% increase in leads.
This led to a recommendation to prioritise retention initiatives.

Why dbt?
Data quality: Tests ensure critical fields are never null.

Modularity: Staging and mart layers make transformations easy to understand and modify.

Scalability: The same pipeline can handle larger datasets and be scheduled automatically.

Documentation: dbt docs generate a searchable catalog of models and sources.

Next Steps / Extensions
Replace synthetic data with real data from your warehouse.

Schedule the pipeline (e.g., with cron or Airflow) for weekly refreshes.

Connect the dashboard directly to the DuckDB database for live updates.


