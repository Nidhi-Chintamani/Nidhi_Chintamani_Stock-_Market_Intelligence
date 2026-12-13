from pathlib import Path
import json

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from config.project_metadata import (
    AUTHOR,
    INSTITUTION,
    PROJECT_TITLE,
    PROJECT_VERSION,
)


ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "data/reports"
FEATURES = ROOT / "data/processed/features/dashboard_features.csv"
FULL_FEATURES = ROOT / "data/processed/features/all_stocks_features.csv"

st.set_page_config(page_title=PROJECT_TITLE, page_icon="📈", layout="wide")


@st.cache_data
def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


@st.cache_data
def load_json(path: Path) -> dict:
    return json.loads(path.read_text())


def pct(value: float) -> str:
    return f"{value:.2%}"


metrics_path = REPORTS / "modeling/final_model_metrics.json"
required = [
    metrics_path,
    REPORTS / "portfolio/portfolio_metrics.csv",
    REPORTS / "recommendations/balanced_recommendations.csv",
    REPORTS / "explainability/shap_feature_importance.csv",
    FEATURES if FEATURES.exists() else FULL_FEATURES,
]
if not all(path.exists() for path in required):
    st.warning("Run the research pipeline before opening the dashboard.")
    st.stop()

metrics = load_json(metrics_path)
portfolio = load_csv(REPORTS / "portfolio/portfolio_metrics.csv")
weights = load_csv(REPORTS / "portfolio/portfolio_weights.csv")
recommendations = load_csv(REPORTS / "recommendations/balanced_recommendations.csv")
shap = load_csv(REPORTS / "explainability/shap_feature_importance.csv")
features = load_csv(FEATURES if FEATURES.exists() else FULL_FEATURES)
predictions_path = REPORTS / "modeling/final_model_predictions.csv"
predictions = load_csv(predictions_path) if predictions_path.exists() else pd.DataFrame()

features["Date"] = pd.to_datetime(features["Date"])

st.title(PROJECT_TITLE)
st.caption("Interactive research dashboard for the capstone workflow. This is not investment advice.")
st.caption(f"Author: {AUTHOR} | {INSTITUTION} | Version {PROJECT_VERSION}")

with st.sidebar:
    st.header("Dashboard Controls")
    profile = st.selectbox("Investor profile", ["Conservative", "Balanced", "Growth"], index=1)
    tickers = sorted(features["Ticker"].dropna().unique())
    ticker = st.selectbox("Stock", tickers)
    lookback = st.slider("Chart lookback (sessions)", 60, 1_482, 365, step=30)
    probability_threshold = st.slider("Minimum probability of upward move", 0.50, 0.70, 0.52, 0.01)
    selected_strategy = st.selectbox("Portfolio strategy", portfolio["strategy"].str.replace("_", " ").str.title())
    st.divider()
    st.caption("All controls affect the displayed research outputs only. No orders are placed.")

profile_key = profile.lower()
rec = recommendations.copy()
rec["profile"] = profile_key
if profile_key == "conservative":
    rec["score"] = rec["probability_up"] - 0.65 * rec["volatility"] + 0.35 * rec["drawdown"]
    rec["eligible"] = (rec["probability_up"] >= probability_threshold) & (rec["volatility"] <= 0.28)
elif profile_key == "growth":
    rec["score"] = rec["probability_up"] + 0.25 * rec["momentum"] - 0.20 * rec["volatility"]
    rec["eligible"] = rec["probability_up"] >= probability_threshold
else:
    rec["score"] = rec["probability_up"] - 0.35 * rec["volatility"] + 0.15 * rec["momentum"]
    rec["eligible"] = (rec["probability_up"] >= probability_threshold) & (rec["volatility"] <= 0.35)
rec = rec.sort_values("score", ascending=False).reset_index(drop=True)
rec["recommendation"] = rec["eligible"].map({True: "Eligible for review", False: "Filtered out"})

selected_portfolio_name = selected_strategy.lower().replace(" ", "_")
selected_portfolio = portfolio.loc[portfolio["strategy"] == selected_portfolio_name].iloc[0]
selected_weights = weights.loc[weights.iloc[:, 0] == selected_portfolio_name]

top_left, top_mid, top_right, top_end = st.columns(4)
top_left.metric("Selected model", metrics["selected_model"])
top_mid.metric("Test ROC-AUC", f"{metrics['test_metrics']['roc_auc']:.3f}")
top_right.metric("Portfolio return", pct(selected_portfolio["annual_return"]))
top_end.metric("Portfolio Sharpe", f"{selected_portfolio['sharpe']:.2f}")

tab_overview, tab_stock, tab_portfolio, tab_model = st.tabs(
    ["Overview", "Stock Explorer", "Portfolio Lab", "Model Explainability"]
)

with tab_overview:
    st.subheader(f"{profile} profile watchlist")
    st.write(f"Showing {int(rec['eligible'].sum())} of {len(rec)} stocks above the selected probability and risk filters.")
    display_rec = rec[
        ["Ticker", "probability_up", "volatility", "drawdown", "momentum", "score", "recommendation", "reason"]
    ].copy()
    display_rec.columns = ["Ticker", "Probability Up", "Volatility", "Drawdown", "Momentum", "Score", "Status", "Reason"]
    st.dataframe(
        display_rec.style.format(
            {"Probability Up": "{:.1%}", "Volatility": "{:.1%}", "Drawdown": "{:.1%}", "Momentum": "{:.1%}", "Score": "{:.3f}"}
        ),
        use_container_width=True,
        hide_index=True,
    )
    st.download_button(
        "Download filtered watchlist",
        display_rec.to_csv(index=False).encode("utf-8"),
        file_name=f"{profile_key}_watchlist.csv",
        mime="text/csv",
    )

    st.subheader("Model and portfolio snapshot")
    summary = portfolio.copy()
    summary["strategy"] = summary["strategy"].str.replace("_", " ").str.title()
    summary["annual_return"] = summary["annual_return"].map(pct)
    summary["annual_volatility"] = summary["annual_volatility"].map(pct)
    summary["max_drawdown"] = summary["max_drawdown"].map(pct)
    st.dataframe(summary, use_container_width=True, hide_index=True)

with tab_stock:
    st.subheader(f"{ticker} price and indicators")
    stock = features.loc[features["Ticker"] == ticker].sort_values("Date").tail(lookback).copy()
    chart_type = st.radio("Chart", ["Price and moving averages", "RSI and MACD", "Volume"], horizontal=True)
    fig, ax = plt.subplots(figsize=(12, 4.5))
    if chart_type == "Price and moving averages":
        ax.plot(stock["Date"], stock["Adj Close"], label="Adjusted close", linewidth=2)
        for column in ["SMA_20", "SMA_50", "BB_UPPER", "BB_LOWER"]:
            if column in stock:
                ax.plot(stock["Date"], stock[column], label=column, alpha=0.75)
        ax.set_ylabel("Price")
    elif chart_type == "RSI and MACD":
        ax.plot(stock["Date"], stock["RSI_14"], label="RSI 14")
        ax.axhline(70, color="red", linestyle="--", alpha=0.6)
        ax.axhline(30, color="green", linestyle="--", alpha=0.6)
        ax.set_ylabel("RSI")
        ax.set_ylim(0, 100)
    else:
        ax.bar(stock["Date"], stock["Volume"], width=1.5, alpha=0.7, label="Volume")
        ax.set_ylabel("Volume")
    ax.grid(alpha=0.2)
    ax.legend(loc="upper left")
    fig.autofmt_xdate()
    st.pyplot(fig, clear_figure=True)
    latest = stock.iloc[-1]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Latest adjusted close", f"{latest['Adj Close']:.2f}")
    c2.metric("RSI 14", f"{latest['RSI_14']:.1f}" if pd.notna(latest["RSI_14"]) else "n/a")
    c3.metric("20-day volatility", pct(latest["Rolling_Volatility_20"]) if pd.notna(latest["Rolling_Volatility_20"]) else "n/a")
    c4.metric("20-day drawdown", pct(latest["Rolling_Drawdown_20"]) if pd.notna(latest["Rolling_Drawdown_20"]) else "n/a")

with tab_portfolio:
    st.subheader(f"{selected_strategy} portfolio")
    p1, p2, p3, p4 = st.columns(4)
    p1.metric("Annual return", pct(selected_portfolio["annual_return"]))
    p2.metric("Annual volatility", pct(selected_portfolio["annual_volatility"]))
    p3.metric("Maximum drawdown", pct(selected_portfolio["max_drawdown"]))
    p4.metric("Transaction costs", pct(selected_portfolio["transaction_costs"]))
    if not selected_weights.empty:
        weight_row = selected_weights.iloc[0, 1:].sort_values(ascending=False)
        st.bar_chart(weight_row)
        st.dataframe(
            pd.DataFrame({"Ticker": weight_row.index, "Weight": weight_row.values}).style.format({"Weight": "{:.1%}"}),
            use_container_width=True,
            hide_index=True,
        )

with tab_model:
    st.subheader("Model explainability")
    top_n = st.slider("Number of SHAP features", 5, 20, 10)
    st.bar_chart(shap.head(top_n).set_index("feature")["mean_absolute_shap"])
    st.caption("SHAP importance describes model influence in this run. It does not prove causation.")
    if not predictions.empty:
        pred = predictions.loc[predictions["Ticker"] == ticker].copy()
        if not pred.empty:
            pred["Signal"] = (pred["Probability_Up"] >= probability_threshold).map({True: "Review long signal", False: "No long signal"})
            st.subheader(f"Recent {ticker} prediction history")
            st.dataframe(pred.tail(30), use_container_width=True, hide_index=True)
            st.download_button(
                "Download prediction history",
                pred.to_csv(index=False).encode("utf-8"),
                file_name=f"{ticker}_predictions.csv",
                mime="text/csv",
            )

st.info("Forecasts and model probabilities are uncertain. Review the methodology and risk controls before drawing conclusions.")
