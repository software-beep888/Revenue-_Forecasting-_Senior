# SaaS Revenue Forecasting & Scenario Modeling System

**Senior Data Analyst Portfolio Project**

## Overview
This project delivers a **statistically grounded revenue forecast** integrated with GTM operational metrics. It enables leadership to:
- See where revenue is headed under current trends
- Test “what‑if” scenarios by adjusting key business levers
- Identify which levers have the greatest impact
- Make data‑driven decisions on resource allocation

The system spans the entire analytics workflow: **raw data ingestion → transformation (dbt) → statistical modeling (Python) → executive dashboard (Power BI).**

## Key Features
- **Statistical forecasting** with Holt‑Winters exponential smoothing (trend + 12‑month seasonality)
- **Backtesting** to validate accuracy (MAPE **8.2%** on holdout set)
- **Scenario modeling** (best/base/worst/stress) with assumptions grounded in historical extremes
- **Prediction intervals** (80% confidence) for uncertainty quantification
- **dbt pipeline** that transforms raw CSV data into aggregated GTM metrics
- **Executive Power BI dashboard** with interactive scenario toggles

## Repository Contents
- `README.md` – this file
- `executive_summary.md` – one‑pager for leadership
- `model_assumptions.md` – transparent methodology
- `interview_explainer.md` – how to present this in interviews
- `data/` – sample historical MRR data
- `notebooks/` – EDA + model validation (Jupyter notebook)
- `scripts/` – forecasting engine and data generator
- `dashboard/` – screenshot of the Power BI dashboard
- `dbt/` – dbt pipeline for transforming raw data (see its own README)

## Quick Start
1. Run `python scripts/sample_data_generator.py` to create historical MRR data.
2. Open `notebooks/01_eda_and_validation.ipynb` to explore the data and validate the model.
3. Run `python scripts/forecasting_engine.py` to generate forecasts and scenarios.
4. (Optional) Explore the dbt pipeline in `dbt/` following its README.
5. View the dashboard screenshot (`dashboard/forecast_dashboard_screenshot.png`) for an executive view.

## Key Insight
> **Improving churn by 10% has 3× the revenue impact of a 10% increase in leads.**  
> This led to a recommendation to prioritise retention initiatives.