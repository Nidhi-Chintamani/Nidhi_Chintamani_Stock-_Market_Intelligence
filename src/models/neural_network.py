import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, roc_auc_score
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data/processed/modeling"
REPORT_DIR = ROOT / "data/reports/modeling"
MODEL_DIR = ROOT / "data/processed/models"
TARGET = "Target_1D"

REPORT_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def run() -> dict:
    train = pd.read_csv(DATA_DIR / "train_dataset.csv")
    test = pd.read_csv(DATA_DIR / "test_dataset.csv")
    feature_columns = json.loads((REPORT_DIR / "final_model_metrics.json").read_text())["feature_columns"]

    X_train = train[feature_columns].replace([np.inf, -np.inf], np.nan)
    X_test = test[feature_columns].replace([np.inf, -np.inf], np.nan)
    y_train = train[TARGET].astype(int)
    y_test = test[TARGET].astype(int)

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("mlp", MLPClassifier(
            hidden_layer_sizes=(64, 32),
            activation="relu",
            alpha=0.001,
            learning_rate_init=0.001,
            batch_size=64,
            max_iter=250,
            early_stopping=True,
            validation_fraction=0.2,
            n_iter_no_change=15,
            random_state=42,
        )),
    ])
    model.fit(X_train, y_train)
    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = (probabilities >= 0.5).astype(int)
    metrics = {
        "model": "MLP Neural Network",
        "accuracy": float(accuracy_score(y_test, predictions)),
        "balanced_accuracy": float(balanced_accuracy_score(y_test, predictions)),
        "f1_score": float(f1_score(y_test, predictions, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_test, probabilities)),
        "feature_count": len(feature_columns),
        "hidden_layer_sizes": [64, 32],
        "early_stopping": True,
    }
    joblib.dump(model, MODEL_DIR / "mlp_model.joblib")
    output = test[["Date", "Ticker", TARGET]].copy()
    output["Predicted_Target"] = predictions
    output["Predicted_Probability_Up"] = probabilities
    output.to_csv(REPORT_DIR / "mlp_predictions.csv", index=False)
    (REPORT_DIR / "mlp_metrics.json").write_text(json.dumps(metrics, indent=2))
    return metrics


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
