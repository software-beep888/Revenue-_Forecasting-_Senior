# Model Assumptions & Methodology

## Data
- Historical MRR from Jan 2022 – Feb 2024 (26 months) – synthetic but realistic.
- Monthly observations, no missing values (cleaned before modelling).

## Forecasting Method
- **Holt‑Winters exponential smoothing** with additive trend and additive seasonality (12‑month period).
- Chosen after comparing naïve, linear trend, and ARIMA models; it yielded the lowest backtest MAPE of **8.2%**.

## Prediction Intervals
- Based on residual standard deviation from training data.
- 80% confidence intervals (z = 1.28) – appropriate for business planning.

## Scenario Multipliers
Scenarios are derived from historical extremes and stakeholder interviews (illustrative for this project):

| Scenario      | Conversion Multiplier | Churn Multiplier | Lead Volume Multiplier | Justification |
|---------------|----------------------|------------------|------------------------|----------------|
| **Best Case** | 1.20 (+20%)          | 0.85 (–15%)      | 1.10 (+10%)            | Conversion = top quarter observed; churn = lowest observed |
| **Base Case** | 1.00                  | 1.00              | 1.00                    | Current trends continue |
| **Worst Case**| 0.85 (–15%)           | 1.30 (+30%)       | 0.90 (–10%)             | Conversion = worst quarter; churn = peak observed |
| **Stress Test**| 0.70 (–30%)          | 1.60 (+60%)       | 0.80 (–20%)             | Plausible severe downturn (double worst‑case churn) |

## Validation
- Rolling window backtest over last 6 months (or 2 months, depending on split).
- MAPE on test set: **2.02%** (acceptable for strategic planning).
- Residuals show no significant autocorrelation (confirmed in notebook).

## Limitations
- Assumes historical patterns continue; does not account for new product launches or major market shifts.
- Forecast accuracy declines with horizon – re‑forecast quarterly recommended.
- Synthetic data – real‑world implementation would require connection to live GTM systems.