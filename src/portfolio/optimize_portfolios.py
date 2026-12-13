import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize


ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / "data/reports/portfolio"
REPORT_DIR.mkdir(parents=True, exist_ok=True)
TRADING_DAYS = 252
RISK_FREE_RATE = 0.06
MAX_WEIGHT = 0.50
TRANSACTION_COST_RATE = 0.002


def _metrics(returns: pd.Series) -> dict:
    annual_return = float(returns.mean() * TRADING_DAYS)
    annual_vol = float(returns.std() * np.sqrt(TRADING_DAYS))
    sharpe = (annual_return - RISK_FREE_RATE) / annual_vol if annual_vol else 0.0
    equity = (1 + returns).cumprod()
    drawdown = equity / equity.cummax() - 1
    return {
        "annual_return": annual_return,
        "annual_volatility": annual_vol,
        "sharpe": float(sharpe),
        "max_drawdown": float(drawdown.min()),
        "cumulative_return": float(equity.iloc[-1] - 1),
    }


def _rebalance_backtest(returns: pd.DataFrame, weights: dict[str, float]) -> tuple[pd.Series, float]:
    target = pd.Series(weights, dtype=float)
    current = pd.Series(0.0, index=target.index)
    portfolio_returns = []
    total_cost = 0.0
    for date, row in returns.iterrows():
        is_rebalance = date == returns.index[0] or date.to_period("M") != returns.index[returns.index.get_loc(date) - 1].to_period("M")
        if is_rebalance:
            turnover = float((target - current).abs().sum())
            cost = turnover * TRANSACTION_COST_RATE
            total_cost += cost
        else:
            cost = 0.0
        daily_return = float(row[target.index].mul(target).sum()) - cost
        portfolio_returns.append(daily_return)
        current = current * (1 + row[target.index])
        current = current / current.sum()
    return pd.Series(portfolio_returns, index=returns.index), total_cost


def _allocation(returns: pd.DataFrame) -> dict[str, float]:
    symbols = list(returns.columns)
    n = len(symbols)
    covariance = returns.cov().to_numpy() * TRADING_DAYS
    expected = returns.mean().to_numpy() * TRADING_DAYS
    bounds = [(0.0, MAX_WEIGHT)] * n
    constraints = {"type": "eq", "fun": lambda weights: np.sum(weights) - 1}
    equal = np.repeat(1 / n, n)
    min_variance = minimize(lambda w: w @ covariance @ w, equal, bounds=bounds, constraints=constraints).x
    def negative_sharpe(weights):
        volatility = np.sqrt(weights @ covariance @ weights)
        return -(weights @ expected - RISK_FREE_RATE) / volatility if volatility else 0.0
    max_sharpe = minimize(negative_sharpe, equal, bounds=bounds, constraints=constraints).x
    return {
        "equal_weight": dict(zip(symbols, equal)),
        "minimum_variance": dict(zip(symbols, min_variance)),
        "risk_adjusted": dict(zip(symbols, max_sharpe)),
    }


def run() -> dict:
    data = pd.read_csv(ROOT / "data/processed/combined_stocks.csv", parse_dates=["Date"])
    prices = data.pivot(index="Date", columns="Ticker", values="Adj Close").sort_index().ffill()
    returns = prices.pct_change().dropna()
    split = int(len(returns) * 0.8)
    train, test = returns.iloc[:split], returns.iloc[split:]
    allocations = _allocation(train)
    rows = []
    for name, weights in allocations.items():
        weight_series = pd.Series(weights)
        portfolio_returns, transaction_costs = _rebalance_backtest(test, weights)
        result = {
            "strategy": name,
            **_metrics(portfolio_returns),
            "initial_turnover": float(np.abs(weight_series).sum()),
            "transaction_costs": transaction_costs,
            "transaction_cost_rate": TRANSACTION_COST_RATE,
        }
        rows.append(result)
    weight_frame = pd.DataFrame(allocations).T
    weight_frame.to_csv(REPORT_DIR / "portfolio_weights.csv")
    metrics = pd.DataFrame(rows)
    metrics.to_csv(REPORT_DIR / "portfolio_metrics.csv", index=False)
    benchmark_path = ROOT / "data/raw/^NSEI.csv"
    benchmark_metrics = None
    if benchmark_path.exists():
        benchmark = pd.read_csv(benchmark_path, parse_dates=["Date"])
        benchmark_returns = benchmark.sort_values("Date")["Adj Close"].pct_change().dropna()
        benchmark_returns = benchmark_returns.iloc[-len(test):]
        benchmark_metrics = {"strategy": "NIFTY 50 benchmark", **_metrics(benchmark_returns)}
    summary = {
        "strategies": rows,
        "benchmark": benchmark_metrics,
        "train_rows": len(train),
        "test_rows": len(test),
        "max_weight": MAX_WEIGHT,
        "transaction_cost_rate": TRANSACTION_COST_RATE,
    }
    (REPORT_DIR / "portfolio_summary.json").write_text(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
