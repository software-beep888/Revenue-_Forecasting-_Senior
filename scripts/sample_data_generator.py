"""
Generate realistic synthetic historical MRR data with trend, seasonality, and noise.
"""
import pandas as pd
import numpy as np
import os
from datetime import datetime


def generate_mrr(start_date='2022-01-01', periods=48, base=300000, trend=0.02, seasonality_amp=50000, noise_std=8000):
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # Go up one level to revenue_forecasting_senior, then into data folder
    data_dir = os.path.join(script_dir, '..', 'data')
    # Create the data directory if it doesn't exist
    os.makedirs(data_dir, exist_ok=True)

    # Output file path
    output_path = os.path.join(data_dir, 'sample_historical_mrr.csv')

    dates = pd.date_range(start=start_date, periods=periods, freq='MS')
    t = np.arange(periods)
    # Linear trend + yearly seasonality (12-month cycle)
    trend_component = base * (1 + trend) ** t
    seasonal = seasonality_amp * \
        np.sin(2 * np.pi * t / 12 - np.pi/2)  # peak in Jan
    noise = np.random.normal(0, noise_std, periods)
    mrr = trend_component + seasonal + noise
    mrr = np.maximum(mrr, 0)  # no negative MRR

    df = pd.DataFrame({'date': dates, 'mrr': mrr.astype(int)})
    df.to_csv(output_path, index=False)
    print(f"✅ Generated sample data at: {output_path}")


if __name__ == '__main__':
    generate_mrr()
