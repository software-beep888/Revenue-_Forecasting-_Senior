"""
Enhanced Revenue Forecasting Engine with statistical model and scenario analysis.
Now reads GTM metrics from DuckDB (dbt output).
"""
import pandas as pd
import numpy as np
import os
import duckdb
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from sklearn.metrics import mean_absolute_percentage_error


class RevenueForecastingEngine:
    def __init__(self, historical_data: pd.DataFrame, gtm_metrics: dict):
        """
        historical_data: DataFrame with columns 'date' and 'mrr' (index as date)
        gtm_metrics: dict with keys like 'conversion_rate', 'monthly_churn', etc.
        """
        self.historical = historical_data.sort_index()
        self.gtm = gtm_metrics
        self.fitted_model = None
        self.residual_std = None

    def fit_model(self):
        """Fit Holt-Winters model and store residual std for prediction intervals."""
        model = ExponentialSmoothing(
            self.historical['mrr'],
            trend='add',
            seasonal='add',
            seasonal_periods=12,
            initialization_method='estimated'
        )
        self.fitted_model = model.fit()
        self.residual_std = np.std(self.fitted_model.resid)
        return self

    def backtest(self, test_months=6):
        """Rolling window backtest; returns test DataFrame with predictions and MAPE."""
        train = self.historical.iloc[:-test_months]
        test = self.historical.iloc[-test_months:]
        predictions = []
        for i in range(test_months):
            window = self.historical.iloc[:-(test_months - i)]
            m = ExponentialSmoothing(
                window['mrr'], trend='add', seasonal='add', seasonal_periods=12
            ).fit()
            pred = m.forecast(1).iloc[0]
            predictions.append(pred)
        test = test.copy()
        test['predicted'] = predictions
        mape = mean_absolute_percentage_error(test['mrr'], test['predicted'])
        return test, mape

    def forecast(self, periods=12, scenario_multipliers=None):
        """Generate baseline forecast and optionally apply scenario multipliers."""
        if self.fitted_model is None:
            raise ValueError("Must fit model first.")

        # Baseline forecast
        baseline = self.fitted_model.forecast(periods)

        # Prediction intervals (80% confidence)
        z = 1.28
        lower = baseline - z * self.residual_std
        upper = baseline + z * self.residual_std

        # Translate to driver table (simplified – in practice use GTM relationships)
        driver_table = self._baseline_to_drivers(baseline)

        if scenario_multipliers:
            adjusted_table = self._apply_scenario(
                driver_table, scenario_multipliers)
            return adjusted_table, pd.DataFrame({'lower': lower, 'upper': upper})
        else:
            return driver_table, pd.DataFrame({'lower': lower, 'upper': upper})

    def _baseline_to_drivers(self, baseline_series):
        """Convert baseline MRR into driver components using current GTM metrics."""
        current_mrr = self.historical['mrr'].iloc[-1]
        churn_rate = self.gtm.get('monthly_churn', 0.035)
        expansion_rate = self.gtm.get('expansion_rate', 0.02)

        rows = []
        for i, (date, ending_mrr) in enumerate(baseline_series.items()):
            starting = current_mrr if i == 0 else rows[-1]['ending_mrr']
            churned = starting * churn_rate
            expansion = starting * expansion_rate
            new = ending_mrr - starting + churned - expansion
            rows.append({
                'date': date,
                'starting_mrr': starting,
                'new_mrr': new,
                'expansion_mrr': expansion,
                'churned_mrr': churned,
                'ending_mrr': ending_mrr
            })
        return pd.DataFrame(rows)

    def _apply_scenario(self, driver_table, multipliers):
        """Apply scenario multipliers to drivers and recompute ending MRR."""
        adj = driver_table.copy()
        # multipliers affect new_mrr and churned_mrr (simplified)
        adj['new_mrr'] *= multipliers.get('conversion_mult',
                                          1.0) * multipliers.get('lead_vol_mult', 1.0)
        adj['churned_mrr'] *= multipliers.get('churn_mult', 1.0)
        # Recalculate ending_mrr
        adj['ending_mrr'] = adj['starting_mrr'] + adj['new_mrr'] + \
            adj['expansion_mrr'] - adj['churned_mrr']
        return adj


def get_gtm_metrics_from_dbt(db_path):
    """
    Connect to DuckDB (created by dbt) and fetch the latest monthly GTM metrics.
    Returns a dictionary of metrics for the forecasting engine.
    """
    if not os.path.exists(db_path):
        raise FileNotFoundError(
            f"DuckDB database not found at {db_path}. Run dbt seed and dbt run first.")

    conn = duckdb.connect(db_path)
    query = """
        SELECT 
            month,
            total_leads,
            lead_to_trial_rate,
            trial_to_paid_rate,
            avg_days_to_trial,
            avg_days_to_paid
        FROM monthly_gtm_metrics
        ORDER BY month DESC
        LIMIT 1
    """
    df = conn.execute(query).fetchdf()
    conn.close()

    if df.empty:
        raise ValueError("No data found in monthly_gtm_metrics table.")

    # Convert percentages to decimals (e.g., 60.0% -> 0.6)
    lead_to_trial = df['lead_to_trial_rate'].iloc[0] / 100.0
    trial_to_paid = df['trial_to_paid_rate'].iloc[0] / 100.0

    # For simplicity, we assume an overall conversion rate = lead_to_trial * trial_to_paid
    # In a real system, you'd have more sophisticated relationships.
    conversion_rate = lead_to_trial * trial_to_paid

    # Other metrics (these would ideally come from other tables, but we'll set sensible defaults)
    # For demonstration, we'll derive approximate values.
    metrics = {
        'conversion_rate': conversion_rate,
        'monthly_churn': 0.035,  # could come from client activity table
        'expansion_rate': 0.02,
        'lead_volume': int(df['total_leads'].iloc[0]),
        'avg_contract_value': 2000,  # from your earlier data
        'avg_days_to_trial': float(df['avg_days_to_trial'].iloc[0]),
        'avg_days_to_paid': float(df['avg_days_to_paid'].iloc[0])
    }
    return metrics


if __name__ == "__main__":
    # Get script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # Path to DuckDB database (created by dbt in the dbt folder)
    db_path = os.path.join(script_dir, '..', 'dbt',
                           'revenue_forecasting.duckdb')

    # Path to historical MRR CSV
    data_path = os.path.join(script_dir, '..', 'data',
                             'sample_historical_mrr.csv')

    # Load historical MRR data
    df = pd.read_csv(data_path, parse_dates=['date'])
    df.set_index('date', inplace=True)
    df.sort_index(inplace=True)

    # Fetch latest GTM metrics from DuckDB
    print("Connecting to DuckDB to fetch GTM metrics...")
    try:
        gtm_metrics = get_gtm_metrics_from_dbt(db_path)
        print("GTM metrics loaded successfully:")
        for k, v in gtm_metrics.items():
            print(f"  {k}: {v}")
    except Exception as e:
        print(f"Error loading GTM metrics: {e}")
        print("Falling back to hard-coded default values.")
        gtm_metrics = {
            'conversion_rate': 0.22,
            'monthly_churn': 0.035,
            'expansion_rate': 0.02,
            'lead_volume': 120,
            'avg_contract_value': 2000,
            'avg_days_to_trial': 7,
            'avg_days_to_paid': 14
        }

    # Initialize engine, fit model, and generate forecast
    engine = RevenueForecastingEngine(df, gtm_metrics)
    engine.fit_model()

    # Baseline forecast
    baseline_drivers, ci = engine.forecast(periods=12)
    print("\nBaseline forecast (12 months):")
    print(baseline_drivers[['date', 'ending_mrr']].head(12))
    print(f"\n80% confidence interval (last month): {ci.iloc[-1].values}")

    # Example scenario: best case (conversion +20%, churn -15%, lead volume +10%)
    scenario_mult = {'conversion_mult': 1.20,
                     'churn_mult': 0.85, 'lead_vol_mult': 1.10}
    scenario_drivers, _ = engine.forecast(
        periods=12, scenario_multipliers=scenario_mult)
    print(
        f"\nBest case ending MRR (month 12): {scenario_drivers['ending_mrr'].iloc[-1]:.2f}")

    # Save baseline forecast to CSV
    outputs_dir = os.path.join(script_dir, '..', 'outputs')
    os.makedirs(outputs_dir, exist_ok=True)
    baseline_drivers.to_csv(os.path.join(
        outputs_dir, 'baseline_forecast.csv'), index=False)
    print(f"\n✅ Baseline forecast saved to outputs/baseline_forecast.csv")
