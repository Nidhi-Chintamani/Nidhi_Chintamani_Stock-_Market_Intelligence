# NSE Stock Market Intelligence

**Author:** Nidhi Chintamani  
**Institution:** Indian Institute of Quantitative Finance  
**Course:** Capstone Project  
**Version:** 1.0  
**Submission period:** December 2026

This repository contains my capstone implementation for an investment research workflow using five NSE-listed stocks. The project starts with Yahoo Finance data and ends with model diagnostics, portfolio comparisons, a stock watchlist, and a small Streamlit dashboard.

The system is intended for research and paper-trading discussion. It is not a live trading system and the outputs are not investment advice.

**Project motto:** Turn market data into testable, transparent research rather than untested predictions.

The project addresses a practical research problem: turning raw market data into a repeatable process that can be checked for leakage, compared against simple baselines, evaluated after costs, and explained to a human reviewer.

## What the project does

- Downloads six years of daily data for five NSE stocks and the NIFTY 50 benchmark.
- Checks prices, volume, duplicate dates, OHLC consistency, and missing values.
- Calculates returns, volatility, trend, momentum, volatility, and volume indicators.
- Predicts whether the next adjusted close is higher than the current adjusted close.
- Compares Logistic Regression, Random Forest, and XGBoost using chronological validation.
- Uses SHAP and permutation importance to inspect model behavior.
- Trains an MLP classifier as a neural-network comparison.
- Produces an ARIMA return forecast and compares it with a zero-return baseline.
- Compares equal-weight, minimum-variance, and risk-adjusted portfolios.
- Ranks stocks for conservative, balanced, and growth-style research profiles.
- Runs the optional supervised agent workflow and displays the outputs in Streamlit.

## Stock universe

| Company | Yahoo Finance ticker |
| --- | --- |
| Reliance Industries | `RELIANCE.NS` |
| Tata Consultancy Services | `TCS.NS` |
| Infosys | `INFY.NS` |
| HDFC Bank | `HDFCBANK.NS` |
| ICICI Bank | `ICICIBANK.NS` |

The NIFTY 50 index (`^NSEI`) is used as a benchmark. The modelling price series is adjusted close so that return calculations account for splits and dividends where Yahoo Finance provides that adjustment.

## Current scope and honest limitations

The five-stock universe meets the brief's 5-10 stock requirement. The classifiers are leakage-safe and use a next-session target, but the measured predictive performance is close to random. The current forecasting module contains ARIMA only. The portfolio module includes monthly rebalancing, long-only weights, a 50% position limit, and a 20 bps transaction-cost assumption; it is still a research backtest rather than an execution simulator.

The optional agent workflow is deterministic orchestration with human-review checkpoints. It does not place broker orders. SARIMAX, GARCH, LSTM/GRU, and broker connectivity are not claimed as implemented features.

## Setup

```bash
cd /Users/nidhichintamani/Documents/Projects/stock-market-intelligence
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the pipeline

Run these commands from the repository root:

```bash
python -m src.data.download_data
python -m src.data.clean_data
python -m src.data.exploration
python -m src.features.technical_indicators
python -m src.models.prepare_dataset
python -m src.models.split_dataset
python -m src.models.train_logistic_regression
python -m src.models.train_random_forest
python -m src.models.train_xgboost
python -m src.models.time_series_cv
python -m src.models.tune_hyperparameters
python -m src.models.final_model
python -m src.models.explain_model
python -m src.models.neural_network
python -m src.forecasting.forecast_returns
python -m src.portfolio.optimize_portfolios
python -m src.recommendation.recommend
python -m src.agents.workflow
```

Generated data and reports are written under `data/processed/` and `data/reports/`.

## Dashboard and tests

```bash
streamlit run app.py
python -m pytest -q
```

The dashboard is a read-only research interface. It lets the reviewer change the investor profile, stock, chart range, prediction threshold, portfolio strategy, and SHAP display without rerunning the modelling pipeline.

Public deployment notes are in [`DEPLOYMENT.md`](DEPLOYMENT.md).

## Project record

The phase-by-phase assessment and measured results are in [`reports/capstone_completion_report.md`](reports/capstone_completion_report.md). The presentation structure is in [`reports/presentation_outline.md`](reports/presentation_outline.md).

A formatted submission PDF is available at [`output/pdf/Nidhi_Chintamani_IIQF_Capstone_Report.pdf`](output/pdf/Nidhi_Chintamani_IIQF_Capstone_Report.pdf). It can be regenerated with `python scripts/build_report_pdf.py`.
