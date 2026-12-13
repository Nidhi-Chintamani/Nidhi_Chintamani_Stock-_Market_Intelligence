import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]


@dataclass
class AgentResult:
    name: str
    status: str
    output: dict[str, Any]
    errors: list[str]


def _read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(path)
    return pd.read_csv(path)


def data_acquisition_agent() -> dict[str, Any]:
    quality = _read_csv(ROOT / "data/reports/data_quality_report.csv")
    return {"stocks": int(quality["Ticker"].nunique()), "quality_rows": len(quality), "report": str(quality.shape)}


def indicator_engineering_agent() -> dict[str, Any]:
    features = _read_csv(ROOT / "data/processed/features/all_stocks_features.csv")
    return {"rows": len(features), "features": len(features.columns), "tickers": int(features["Ticker"].nunique())}


def market_prediction_agent() -> dict[str, Any]:
    metrics = json.loads((ROOT / "data/reports/modeling/final_model_metrics.json").read_text())
    return {"model": metrics["selected_model"], "roc_auc": metrics["test_metrics"]["roc_auc"], "target": metrics["target"]}


def explainability_agent() -> dict[str, Any]:
    importance = _read_csv(ROOT / "data/reports/explainability/shap_feature_importance.csv")
    return {"top_features": importance.head(5)["feature"].tolist()}


def forecasting_agent() -> dict[str, Any]:
    summary = json.loads((ROOT / "data/reports/forecasting/forecast_summary.json").read_text())
    return summary


def portfolio_agent() -> dict[str, Any]:
    summary = json.loads((ROOT / "data/reports/portfolio/portfolio_summary.json").read_text())
    best = max(summary["strategies"], key=lambda row: row["sharpe"])
    return {"best_strategy": best["strategy"], "sharpe": best["sharpe"], "benchmark": summary.get("benchmark")}


def recommendation_agent() -> dict[str, Any]:
    recommendations = _read_csv(ROOT / "data/reports/recommendations/balanced_recommendations.csv")
    return {"profile": "balanced", "ranked_stocks": recommendations["Ticker"].tolist()}


def supervisor_agent(results: list[AgentResult]) -> dict[str, Any]:
    failures = [result.name for result in results if result.status != "ok"]
    return {"status": "review_required" if failures else "ready_for_human_review", "failed_agents": failures}


def run_workflow() -> dict[str, Any]:
    agents: list[tuple[str, Callable[[], dict[str, Any]]]] = [
        ("data_acquisition", data_acquisition_agent),
        ("indicator_engineering", indicator_engineering_agent),
        ("market_prediction", market_prediction_agent),
        ("explainability", explainability_agent),
        ("forecasting", forecasting_agent),
        ("portfolio", portfolio_agent),
        ("recommendation", recommendation_agent),
    ]
    results: list[AgentResult] = []
    for name, function in agents:
        try:
            results.append(AgentResult(name, "ok", function(), []))
        except Exception as exc:
            results.append(AgentResult(name, "failed", {}, [str(exc)]))
    payload = {
        "workflow": "stock-market-research",
        "agents": [result.__dict__ for result in results],
        "supervisor": supervisor_agent(results),
        "human_oversight": [
            "Review data coverage and ticker validity",
            "Check model metrics before using predictions",
            "Confirm portfolio constraints and transaction costs",
            "Treat recommendations as research output, not personal advice",
        ],
    }
    output_path = ROOT / "data/reports/agent_workflow.json"
    output_path.write_text(json.dumps(payload, indent=2, default=str))
    return payload


if __name__ == "__main__":
    print(json.dumps(run_workflow(), indent=2, default=str))
