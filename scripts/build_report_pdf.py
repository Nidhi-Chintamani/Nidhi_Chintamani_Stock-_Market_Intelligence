"""Build the IIQF capstone submission report as a PDF."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "output/pdf"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT = OUTPUT_DIR / "Nidhi_Chintamani_IIQF_Capstone_Report.pdf"

NAVY = colors.HexColor("#17324D")
TEAL = colors.HexColor("#147D80")
LIGHT_TEAL = colors.HexColor("#E8F4F3")
LIGHT_BLUE = colors.HexColor("#EEF3F8")
MUTED = colors.HexColor("#536273")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold",
    fontSize=28, leading=34, textColor=NAVY, alignment=TA_CENTER, spaceAfter=16,
))
styles.add(ParagraphStyle(
    name="CoverSub", parent=styles["Normal"], fontName="Helvetica",
    fontSize=13, leading=19, textColor=MUTED, alignment=TA_CENTER, spaceAfter=8,
))
styles.add(ParagraphStyle(
    name="Section", parent=styles["Heading1"], fontName="Helvetica-Bold",
    fontSize=18, leading=22, textColor=NAVY, spaceBefore=6, spaceAfter=10,
))
styles.add(ParagraphStyle(
    name="Subsection", parent=styles["Heading2"], fontName="Helvetica-Bold",
    fontSize=12, leading=15, textColor=TEAL, spaceBefore=8, spaceAfter=5,
))
styles.add(ParagraphStyle(
    name="BodyTextCustom", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=9.5, leading=14, textColor=colors.HexColor("#263746"), spaceAfter=7,
))
styles.add(ParagraphStyle(
    name="Small", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=8, leading=11, textColor=MUTED, spaceAfter=4,
))
styles.add(ParagraphStyle(
    name="BulletCustom", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=9.2, leading=13, leftIndent=13, firstLineIndent=-8,
    textColor=colors.HexColor("#263746"), spaceAfter=4,
))
styles.add(ParagraphStyle(
    name="TableCell", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=7.8, leading=10, textColor=colors.HexColor("#263746"),
))
styles.add(ParagraphStyle(
    name="TableHead", parent=styles["BodyText"], fontName="Helvetica-Bold",
    fontSize=7.8, leading=10, textColor=colors.white,
))


def p(text, style="BodyTextCustom"):
    return Paragraph(text, styles[style])


def bullet(text):
    return p(f"&#8226; {text}", "BulletCustom")


def section(title):
    return [Spacer(1, 4), Paragraph(title, styles["Section"])]


def table(data, widths, header=True, font_size=7.8):
    converted = []
    for row_index, row in enumerate(data):
        converted.append([
            Paragraph(str(value), styles["TableHead" if header and row_index == 0 else "TableCell"])
            for value in row
        ])
    result = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD6DE")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        commands.extend([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ])
        for row in range(1, len(data)):
            if row % 2 == 0:
                commands.append(("BACKGROUND", (0, row), (-1, row), LIGHT_BLUE))
    result.setStyle(TableStyle(commands))
    return result


def chart(path, width=6.7 * inch, max_height=3.25 * inch):
    path = Path(path)
    if not path.exists():
        return p(f"Chart not available: {path.name}", "Small")
    image_reader = ImageReader(str(path))
    image_width, image_height = image_reader.getSize()
    height = min(max_height, width * image_height / image_width)
    width = height * image_width / image_height
    image = Image(str(path), width=width, height=height)
    image.hAlign = "CENTER"
    return image


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#D8E1E8"))
    canvas.line(0.65 * inch, 0.52 * inch, A4[0] - 0.65 * inch, 0.52 * inch)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(0.65 * inch, 0.32 * inch, "Nidhi Chintamani | IIQF Capstone Project")
    canvas.drawRightString(A4[0] - 0.65 * inch, 0.32 * inch, f"Page {doc.page}")
    canvas.restoreState()


story = []

# Cover
story.extend([
    Spacer(1, 0.7 * inch),
    p("INDIAN INSTITUTE OF QUANTITATIVE FINANCE", "CoverSub"),
    Spacer(1, 0.35 * inch),
    Paragraph("NSE Stock Market Intelligence", styles["CoverTitle"]),
    p("Capstone Project Report", "CoverSub"),
    Spacer(1, 0.45 * inch),
    Table([
        [p("Author", "Small"), p("Nidhi Chintamani", "BodyTextCustom")],
        [p("Institution", "Small"), p("Indian Institute of Quantitative Finance", "BodyTextCustom")],
        [p("Course", "Small"), p("Capstone Project", "BodyTextCustom")],
        [p("Version", "Small"), p("1.0", "BodyTextCustom")],
        [p("Submission period", "Small"), p("December 2026", "BodyTextCustom")],
    ], colWidths=[1.5 * inch, 4.4 * inch], style=TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT_TEAL),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#B8D7D6")),
        ("INNERGRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#D6E4E4")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ])),
    Spacer(1, 0.55 * inch),
    p("Project motto: Turn market data into testable, transparent research rather than untested predictions.", "CoverSub"),
    Spacer(1, 1.5 * inch),
    p("Educational research prototype. Not investment advice and not a live trading system.", "Small"),
    PageBreak(),
])

# Executive summary and problem
story.extend(section("1. Executive Summary"))
story.extend([
    p("This project implements a repeatable investment research workflow for five NSE-listed stocks. It begins with daily Yahoo Finance data and produces cleaned datasets, technical indicators, next-session classification models, explainability outputs, an ARIMA return forecast, portfolio comparisons, investor-profile rankings, a supervised agent workflow, and an interactive Streamlit dashboard."),
    p("The main result is intentionally cautious. The final XGBoost classifier achieved a test ROC-AUC of approximately 0.509 and a walk-forward ROC-AUC of approximately 0.519. These values are close to random ranking, so the system should be used for research and paper-trading discussion rather than treated as evidence of a reliable trading edge."),
    Paragraph("Problem statement", styles["Subsection"]),
    p("Investors and research teams often have large amounts of market data but no repeatable way to move from raw prices to a documented decision process. Manual analysis can overlook missing data, use future information accidentally, compare models unfairly, or ignore portfolio risk and transaction costs. This project addresses that process problem by making each stage visible and reproducible."),
    Paragraph("Learning objectives", styles["Subsection"]),
    bullet("Acquire, clean, and document six years of stock data using Python and Yahoo Finance."),
    bullet("Engineer technical indicators and define a leakage-safe next-session target."),
    bullet("Compare conventional classifiers and a neural network using time-aware evaluation."),
    bullet("Explain model behavior and identify influential technical features."),
    bullet("Forecast returns, compare allocation methods, and communicate risk and limitations."),
])

# Data and architecture
story.extend(section("2. Data and System Design"))
story.extend([
    Paragraph("Stock universe and data choices", styles["Subsection"]),
    table([
        ["Asset", "Yahoo Finance ticker", "Role"],
        ["Reliance Industries", "RELIANCE.NS", "Selected stock"],
        ["Tata Consultancy Services", "TCS.NS", "Selected stock"],
        ["Infosys", "INFY.NS", "Selected stock"],
        ["HDFC Bank", "HDFCBANK.NS", "Selected stock"],
        ["ICICI Bank", "ICICIBANK.NS", "Selected stock"],
        ["NIFTY 50", "^NSEI", "Benchmark"],
    ], [2.15 * inch, 1.65 * inch, 2.7 * inch]),
    Spacer(1, 8),
    p("The data window used in the checked artifacts runs from 2020-12-14 to 2026-12-11, with 1,482 observations per selected stock. Adjusted close is used for return calculations so that splits and dividends are handled consistently where Yahoo Finance provides the adjustment."),
    Paragraph("Pipeline architecture", styles["Subsection"]),
    table([
        ["Stage", "Output"],
        ["Data acquisition and cleaning", "Per-stock clean files, combined panel, data-quality report"],
        ["Feature engineering", "Technical indicators, returns, lags, volatility, drawdown, volume features"],
        ["Prediction", "Chronological train/test data, walk-forward scores, final predictions"],
        ["Explainability", "SHAP summaries, permutation importance, ranked feature table"],
        ["Forecasting and portfolio", "ARIMA forecasts, allocation weights, benchmark and risk metrics"],
        ["Presentation", "Recommendation engine, agent report, Streamlit dashboard"],
    ], [1.85 * inch, 4.65 * inch]),
])

# Methodology
story.extend(section("3. Methodology"))
story.extend([
    Paragraph("Data quality checks", styles["Subsection"]),
    bullet("Chronological sorting and duplicate-date checks."),
    bullet("Missing-value, non-positive-price, negative-volume, and OHLC consistency checks."),
    bullet("Daily simple returns, log returns, and 20-session annualised rolling volatility."),
    Paragraph("Technical indicators", styles["Subsection"]),
    p("The feature table contains 45 model inputs. The implementation covers SMA, EMA, MACD, ADX, RSI, ROC, stochastic oscillator, Williams %R, Bollinger Bands, ATR, rolling standard deviation, OBV, volume moving average, volume change, MFI, lagged returns, rolling maximum drawdown, gap return, open-to-close return, and close-to-SMA ratio."),
    Paragraph("Target and leakage control", styles["Subsection"]),
    p("The target is `Target_1D = 1` when the next trading session's adjusted close is higher than the current adjusted close, otherwise 0. The data is split chronologically. Imputation and scaling are fitted inside model pipelines using training data only. Walk-forward validation is used for model comparison."),
    Paragraph("Portfolio assumptions", styles["Subsection"]),
    bullet("Long-only portfolio with a maximum weight of 50% per stock."),
    bullet("Monthly rebalancing on a separate 80/20 chronological train/test split."),
    bullet("20 basis points transaction-cost assumption at rebalance points."),
    bullet("NIFTY 50 used as the benchmark where data is available."),
])

# ML results
story.extend(section("4. Prediction and Explainability Results"))
story.extend([
    Paragraph("Classifier comparison", styles["Subsection"]),
    table([
        ["Model", "Walk-forward ROC-AUC", "Held-out test ROC-AUC", "Interpretation"],
        ["Logistic Regression", "0.5164", "See model report", "Simple linear baseline"],
        ["Random Forest", "0.5100", "See model report", "Tree ensemble"],
        ["XGBoost", "0.5187", "0.5088", "Selected model; close to random on test"],
        ["MLP neural network", "-", "0.4949", "Did not improve on XGBoost"],
    ], [1.45 * inch, 1.25 * inch, 1.35 * inch, 2.45 * inch]),
    Spacer(1, 8),
    table([
        ["Final XGBoost test metric", "Value"],
        ["Accuracy", "0.5097"],
        ["Balanced accuracy", "0.5206"],
        ["Precision", "0.4768"],
        ["Recall", "0.6588"],
        ["F1-score", "0.5532"],
        ["ROC-AUC", "0.5088"],
    ], [3.0 * inch, 3.5 * inch]),
    Spacer(1, 10),
    chart(ROOT / "data/reports/modeling/model_comparison.png", width=6.5 * inch, max_height=2.65 * inch),
    Paragraph("Figure 1. Model comparison generated by the project pipeline.", styles["Small"]),
    PageBreak(),
])

story.extend([
    Paragraph("Important features", styles["Subsection"]),
    p("The leading features in the checked SHAP output were STOCH_D, Lag_Return_1, Volume_Change, Daily_Return, and Lag_Return_20. These rankings describe model influence in this run; they do not establish causality or guarantee that the same ranking will hold on new data."),
    chart(ROOT / "data/reports/explainability/shap_feature_importance.png", width=6.5 * inch, max_height=3.0 * inch),
    Paragraph("Figure 2. SHAP feature importance from the final model analysis.", styles["Small"]),
    Paragraph("Individual prediction and forecast outputs", styles["Subsection"]),
    bullet("The MLP uses a 64-32 hidden-layer structure, standardisation, L2-style regularisation through alpha, and early stopping."),
    bullet("The ARIMA(1,0,0) return forecast produced mean MAE of approximately 0.0117 versus approximately 0.0117 for the zero-return baseline."),
    bullet("The forecasting result does not show a material improvement over the simple baseline."),
])

# Portfolio and recommendation
story.extend(section("5. Portfolio and Recommendation Results"))
story.extend([
    Paragraph("Portfolio comparison", styles["Subsection"]),
    table([
        ["Strategy", "Annual return", "Annual volatility", "Sharpe", "Max drawdown"],
        ["Equal weight", "1.67%", "16.92%", "-0.26", "-25.89%"],
        ["Minimum variance", "2.08%", "17.01%", "-0.23", "-25.70%"],
        ["Risk adjusted", "8.18%", "15.94%", "0.14", "-17.49%"],
        ["NIFTY 50 benchmark", "4.41%", "13.92%", "-0.11", "-15.56%"],
    ], [1.55 * inch, 1.15 * inch, 1.3 * inch, 0.75 * inch, 1.35 * inch]),
    Spacer(1, 8),
    p("The risk-adjusted portfolio had the strongest result among the implemented strategies in this run. The result is historical and depends on the selected universe, dates, assumptions, and data. It should not be interpreted as a forecast of future returns."),
    Paragraph("Recommendation engine", styles["Subsection"]),
    p("The recommendation engine ranks stocks using model probability, volatility, drawdown, and momentum. It supports conservative, balanced, and growth-style research profiles and explains whether a stock passed or failed the risk filters. The current balanced ranking was HDFCBANK.NS, RELIANCE.NS, INFY.NS, ICICIBANK.NS, and TCS.NS."),
    Paragraph("Agent workflow and human oversight", styles["Subsection"]),
    p("The optional workflow contains data acquisition, indicator engineering, market prediction, explainability, forecasting, portfolio, recommendation, and supervisor roles. The supervisor output was `ready_for_human_review` with no failed agents. This is deterministic orchestration, not an autonomous trading agent."),
])

# Dashboard and evidence
story.extend(section("6. Dashboard and Evidence"))
story.extend([
    p("The Streamlit dashboard is a read-only research interface. Its controls allow a reviewer to change the investor profile, stock, chart lookback, probability threshold, portfolio strategy, and SHAP feature count. It also provides filtered watchlist and prediction-history downloads."),
    Paragraph("Generated evidence included in the submission", styles["Subsection"]),
    bullet("Clean data and data-quality report under `data/processed/` and `data/reports/`."),
    bullet("Exploration charts for each selected stock."),
    bullet("Model metrics, predictions, confusion matrix, ROC curve, tuning results, and SHAP outputs."),
    bullet("ARIMA forecasts and baseline comparison."),
    bullet("Portfolio weights, portfolio metrics, benchmark summary, and recommendations."),
    bullet("Agent workflow report and reproducible test suite."),
    chart(ROOT / "data/reports/charts/RELIANCE.NS_analysis.png", width=6.5 * inch, max_height=2.8 * inch),
    Paragraph("Figure 3. Example stock analysis chart generated during exploration.", styles["Small"]),
])

# Limitations / reproducibility
story.extend(section("7. Limitations, Ethics, and Reproducibility"))
story.extend([
    Paragraph("Limitations", styles["Subsection"]),
    bullet("The universe contains five stocks, so the results should not be generalised to all equities."),
    bullet("Predictive performance is close to random on the held-out period."),
    bullet("The forecasting module contains ARIMA only and uses a fixed chronological holdout rather than rolling-origin forecasts."),
    bullet("The final classifier uses 45 features; a compact feature-selection stage should be frozen before a future final test."),
    bullet("The portfolio optimiser holds training-period estimates through the test period rather than refitting at every rebalance."),
    bullet("The dashboard does not place live orders and the agent workflow does not connect to a broker."),
    Paragraph("Ethical use", styles["Subsection"]),
    p("This is an educational research prototype. Forecasts are uncertain, and historical performance does not guarantee future results. Any use beyond study should include independent validation, appropriate risk controls, monitoring, and professional advice where applicable."),
    Paragraph("How to reproduce", styles["Subsection"]),
    p("From the repository root, create a virtual environment, install `requirements.txt`, and run the pipeline commands listed in the README. To open the dashboard after the generated artifacts are present, run `streamlit run app.py`. Tests can be run with `python -m pytest -q`."),
    Paragraph("Submission files", styles["Subsection"]),
    table([
        ["File or folder", "Purpose"],
        ["app.py", "Interactive Streamlit dashboard"],
        ["src/", "Data, features, models, forecasting, portfolio, recommendation, and agent modules"],
        ["data/", "Raw and processed data plus generated evidence"],
        ["reports/", "Written report and presentation outline"],
        ["tests/", "Automated tests for portfolio and transaction-cost logic"],
        ["README.md and DEPLOYMENT.md", "Setup, run, scope, and deployment instructions"],
    ], [2.2 * inch, 4.3 * inch]),
])

doc = SimpleDocTemplate(
    str(OUTPUT), pagesize=A4, rightMargin=0.65 * inch, leftMargin=0.65 * inch,
    topMargin=0.65 * inch, bottomMargin=0.7 * inch, title="NSE Stock Market Intelligence Capstone Report",
    author="Nidhi Chintamani",
)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUTPUT)
