# Capstone Completion Report

**Project:** NSE Stock Market Intelligence  
**Author:** Nidhi Chintamani  
**Institution:** Indian Institute of Quantitative Finance  
**Course:** Capstone Project  
**Version:** 1.0  
**Submission period:** December 2026

## Project Motto

**Turn market data into testable, transparent research rather than untested predictions.**

## Problem Statement

Investors and research teams often have large amounts of market data but no repeatable way to move from raw prices to a documented decision process. Manual analysis can overlook missing data, use future information accidentally, compare models unfairly, or ignore portfolio risk and transaction costs.

This project addresses that problem by building one reproducible workflow for data preparation, indicator engineering, next-session prediction, model explanation, return forecasting, portfolio construction, and investor-profile research. The system does not claim to predict markets with certainty. Its purpose is to make the analysis easier to inspect, repeat, and challenge.

## Project Motivation

The motivation for this capstone was to connect quantitative-finance concepts with a working Python implementation. Instead of looking only at a model score, the project follows the full research process: define the target, prevent leakage, compare against baselines, measure drawdown and costs, explain the model, and communicate limitations.

## Problems Addressed

- Market data arrives in separate files and needs consistent cleaning and validation.
- Technical indicators can be calculated incorrectly or with future information.
- A high classification score does not automatically mean a useful investment strategy.
- Portfolio returns need to be evaluated together with volatility, drawdown, turnover, and costs.
- Stock rankings should show their reasons and risk filters rather than only producing a ticker list.
- Research outputs need a repeatable workflow and human review before they are used.

## How the Project Was Built

1. Daily Yahoo Finance data was collected for five NSE-listed stocks and the NIFTY 50 benchmark.
2. The data was sorted, checked for invalid prices, duplicate dates, missing values, invalid volume, and OHLC inconsistencies.
3. Technical indicators and return features were calculated using rolling and exponentially weighted formulas.
4. The next-session adjusted-close direction was used as the classification target.
5. Logistic Regression, Random Forest, and XGBoost were trained using chronological splits and walk-forward validation.
6. SHAP and permutation importance were used to inspect which features influenced the selected model.
7. An MLP classifier and ARIMA return forecast were evaluated against simpler baselines.
8. Equal-weight, minimum-variance, and risk-adjusted portfolios were back-tested with monthly rebalancing and transaction-cost assumptions.
9. A recommendation engine, supervised agent workflow, and Streamlit dashboard were added to present the research outputs.

## Intended Outcome

The intended outcome is a practical educational research desk prototype. It helps a reviewer reproduce the analysis, understand the assumptions, inspect the evidence, and see where the system is still weak. It is not intended to replace a qualified financial adviser or to make automatic investment decisions.

## Executive Summary

This project delivers a reproducible research prototype for an investment research desk. It downloads historical NSE data, cleans and enriches it with technical indicators, trains next-session classifiers, explains model outputs, forecasts returns, compares portfolio allocation methods, produces investor-profile recommendations, and exposes the results through a supervised workflow and Streamlit dashboard.

The most important finding is negative: the tested predictive models were close to random on the held-out period. The system is therefore suitable for learning, research, and paper-trading discussion, but it is not evidence of a reliable trading edge.

## Requirement Assessment

| Phase | Assessment | Evidence or remaining work |
| --- | --- | --- |
| A. Data acquisition and exploration | Mostly complete | Five NSE stocks, NIFTY benchmark, six-year data, adjusted prices, cleaning, quality report, returns, and charts are included. Missing-date and suspension notes are limited. |
| B. Technical indicators | Complete | The requested trend, momentum, volatility, volume, and return/risk indicators are calculated from documented formulas. |
| C. Direction prediction | Mostly complete | Chronological split, walk-forward validation, three classifiers, baseline diagnostics, and classification metrics are included. |
| D. Indicator explanation | Partial | SHAP and permutation importance are included. A compact feature set is not yet frozen before final testing. |
| E. Neural network | Mostly complete | The MLP uses the same next-session task, scaled inputs, regularisation, and early stopping. It currently uses the full feature set rather than a compact Phase D selection. |
| F. Time-series forecasting | Partial | ARIMA and a zero-return baseline are included. Rolling-origin forecasts, prediction intervals, and volatility forecasting are not yet included. |
| G. Portfolio backtesting | Partial | All three required allocation styles, long-only limits, monthly rebalancing, benchmark comparison, and transaction costs are included. Re-estimation at every rebalance and detailed slippage/cash reporting remain improvements. |
| H. Recommendation engine | Mostly complete | Profile-based ranking, risk filters, reasons, and a research disclaimer are included. Investment horizon and user-entered drawdown limits are not yet exposed as inputs. |
| I. Agent workflow | Complete optional component | The seven task agents and supervisor produce a checked report with human-review prompts. |

## Scope Completed

The implemented workflow covers Phases A-H of the capstone for five NSE-listed stocks:

- RELIANCE.NS
- TCS.NS
- INFY.NS
- HDFCBANK.NS
- ICICIBANK.NS

The data window contains 1,482 observations per stock from 2020-12-14 through 2026-12-11. The modeling target is next-session direction: `Target_1D = 1` when the next session's adjusted close is higher than the current adjusted close.

## Generated Evidence

- Clean data and quality report: `data/processed/`, `data/reports/data_quality_report.csv`
- Exploration charts: `data/reports/charts/`
- Technical features: `data/processed/features/all_stocks_features.csv`
- Chronological modeling split: `data/processed/modeling/`
- Model metrics and predictions: `data/reports/modeling/`
- SHAP explainability: `data/reports/explainability/`
- Neural-network metrics: `data/reports/modeling/mlp_metrics.json`
- ARIMA forecasts: `data/reports/forecasting/`
- Portfolio allocations and metrics: `data/reports/portfolio/`
- Investor-profile recommendations: `data/reports/recommendations/`
- Agent workflow status: `data/reports/agent_workflow.json`
- Streamlit dashboard: `app.py`
- Presentation outline: `reports/presentation_outline.md`

## Observed Results

The final XGBoost model achieved test ROC-AUC of approximately 0.509 and walk-forward ROC-AUC of approximately 0.519. This is close to random ranking, so the result should not be presented as a strong predictive edge.

The ARIMA return forecast had mean MAE approximately 0.0117 versus approximately 0.0117 for the zero-return baseline, so it did not materially improve the baseline.

The risk-adjusted portfolio had the strongest out-of-sample result among the three implemented allocation methods in this run, with annualized return approximately 8.18%, annualized volatility approximately 15.94%, Sharpe ratio approximately 0.14, and maximum drawdown approximately -17.49%. The NIFTY 50 benchmark returned approximately 4.41% annualized with approximately 13.92% volatility, Sharpe ratio approximately -0.11, and maximum drawdown approximately -15.56% over the same test period.

## Limitations

- The universe contains five stocks and uses the NIFTY 50 as the benchmark.
- The prediction results are weak and must not be interpreted as investment advice.
- ARIMA is implemented as a simple ARIMA(1,0,0) return baseline; GARCH and SARIMAX are not included.
- The agent workflow is a deterministic orchestration layer, not an autonomous broker-connected trading agent.
- The Streamlit dashboard is a reporting interface; it does not place live orders.
- Portfolio results include a 20 bps transaction-cost assumption at monthly rebalancing points.
- The portfolio optimiser estimates expected returns and covariance from the training period and holds those estimates through the test period. A stronger version would refit them at every rebalance date.
- The forecast evaluation is a fixed chronological holdout rather than a rolling-origin procedure.
- The final classifier uses 45 features. A compact feature-selection stage should be added and frozen before the final test is treated as untouched.

## Reproducibility

Run the project from its root with the project virtual environment activated. The main commands are:

```bash
pip install -r requirements.txt
python -m src.agents.workflow
streamlit run app.py
python -m pytest -q
```

Yahoo Finance data is an external dependency and may change when the pipeline is rerun. Generated metrics in this report refer to the checked project artifacts, not a promise of future performance. This report is intended to be a transparent record of what was implemented, including the methodological improvements still outstanding.

## Ethics and Use

The system must be used in paper-trading or controlled research mode until it has been independently validated with a larger universe, longer out-of-sample periods, realistic execution simulation, and broker-specific controls. Any live deployment requires human approval, monitoring, credentials management, and explicit loss limits.
