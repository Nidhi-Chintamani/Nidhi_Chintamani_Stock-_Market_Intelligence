import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / "data/reports/recommendations"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


PROFILE_LIMITS = {
    "conservative": {"max_volatility": 0.35, "max_drawdown": -0.25, "probability_weight": 0.3},
    "balanced": {"max_volatility": 0.50, "max_drawdown": -0.35, "probability_weight": 0.5},
    "growth": {"max_volatility": 1.00, "max_drawdown": -0.60, "probability_weight": 0.7},
}


def run(profile: str = "balanced") -> pd.DataFrame:
    if profile not in PROFILE_LIMITS:
        raise ValueError(f"Unknown profile: {profile}")
    limits = PROFILE_LIMITS[profile]
    predictions = pd.read_csv(ROOT / "data/reports/modeling/final_model_predictions.csv", parse_dates=["Date"])
    features = pd.read_csv(ROOT / "data/processed/features/all_stocks_features.csv", parse_dates=["Date"])
    latest = features.sort_values("Date").groupby("Ticker").tail(1)
    risk = features.groupby("Ticker").agg(
        volatility=("Rolling_Volatility_20", "last"),
        drawdown=("Rolling_Drawdown_20", "last"),
        momentum=("Lag_Return_20", "last"),
    ).reset_index()
    probability = predictions.groupby("Ticker")["Probability_Up"].mean().rename("probability_up").reset_index()
    result = probability.merge(risk, on="Ticker", how="inner")
    result["eligible"] = (result["volatility"] <= limits["max_volatility"]) & (result["drawdown"] >= limits["max_drawdown"])
    result["score"] = (
        limits["probability_weight"] * result["probability_up"]
        + 0.3 * result["momentum"].clip(-1, 1)
        + 0.2 * (1 - result["volatility"].clip(0, 1))
    )
    result.loc[~result["eligible"], "score"] = -np.inf
    eligible = result[result["eligible"]].sort_values("score", ascending=False).copy()
    eligible["suggested_weight"] = 1 / len(eligible) if len(eligible) else 0.0
    result["profile"] = profile
    result["reason"] = np.where(result["eligible"], "Passes probability, volatility, and drawdown filters", "Excluded by risk filters")
    result = result.sort_values("score", ascending=False)
    result.to_csv(REPORT_DIR / f"{profile}_recommendations.csv", index=False)
    (REPORT_DIR / f"{profile}_recommendations.json").write_text(json.dumps({"profile": profile, "disclaimer": "Research prototype, not personalized financial advice", "stocks": result.to_dict(orient="records")}, indent=2, default=str))
    return result


if __name__ == "__main__":
    print(run().to_string(index=False))
