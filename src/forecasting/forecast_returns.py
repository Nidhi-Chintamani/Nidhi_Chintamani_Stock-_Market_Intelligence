import json
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_absolute_error, mean_squared_error


ROOT = Path(__file__).resolve().parents[2]
INPUT_FILE = ROOT / "data/processed/combined_stocks.csv"
REPORT_DIR = ROOT / "data/reports/forecasting"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def run() -> dict:
    data = pd.read_csv(INPUT_FILE, parse_dates=["Date"])
    records = []
    metrics = []
    for ticker, stock in data.groupby("Ticker"):
        returns = stock.sort_values("Date")["Adj Close"].pct_change().dropna().reset_index(drop=True)
        split = int(len(returns) * 0.8)
        train, test = returns.iloc[:split], returns.iloc[split:]
        if len(test) < 5:
            continue
        model = ARIMA(train, order=(1, 0, 0), trend="c").fit()
        forecast = model.forecast(steps=len(test))
        baseline = np.zeros(len(test))
        metrics.append({
            "Ticker": ticker,
            "MAE": float(mean_absolute_error(test, forecast)),
            "RMSE": float(np.sqrt(mean_squared_error(test, forecast))),
            "Baseline_MAE": float(mean_absolute_error(test, baseline)),
            "Train_Rows": len(train),
            "Test_Rows": len(test),
        })
        records.extend({"Ticker": ticker, "Step": i + 1, "Actual_Return": float(actual), "Forecast_Return": float(pred)}
                        for i, (actual, pred) in enumerate(zip(test, forecast)))
    forecast_frame = pd.DataFrame(records)
    metric_frame = pd.DataFrame(metrics)
    forecast_frame.to_csv(REPORT_DIR / "arima_return_forecasts.csv", index=False)
    metric_frame.to_csv(REPORT_DIR / "arima_metrics.csv", index=False)
    summary = {
        "model": "ARIMA(1,0,0)",
        "stocks": int(len(metric_frame)),
        "mean_mae": float(metric_frame["MAE"].mean()),
        "mean_rmse": float(metric_frame["RMSE"].mean()),
        "mean_baseline_mae": float(metric_frame["Baseline_MAE"].mean()),
    }
    (REPORT_DIR / "forecast_summary.json").write_text(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
