"""Step 3: train the ANN that predicts NS green time.

Run from the repository root:
    python src/train_ann.py

Outputs
    models/ann_model.joblib                    scaler + MLPRegressor pipeline
    results/ann_predictions_validation.csv     record_id, y_true, y_pred
    results/ann_predictions_test.csv
    results/ann_metrics.json
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_data import FEATURES, MAX_GREEN, MIN_GREEN, TARGET  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SEED = 42


def metrics(y_true, y_pred):
    return {
        "mae": round(float(mean_absolute_error(y_true, y_pred)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 4),
        "r2": round(float(r2_score(y_true, y_pred)), 4),
    }


def build_model():
    return Pipeline([
        ("scaler", StandardScaler()),  # fitted on training rows only
        ("ann", MLPRegressor(hidden_layer_sizes=(32, 16), activation="relu",
                             solver="adam", max_iter=800, random_state=SEED)),
    ])


def main():
    data = ROOT / "data" / "processed"
    train = pd.read_csv(data / "train.csv")
    val = pd.read_csv(data / "validation.csv")
    test = pd.read_csv(data / "test.csv")

    model = build_model()
    model.fit(train[FEATURES], train[TARGET])

    (ROOT / "models").mkdir(exist_ok=True)
    (ROOT / "results").mkdir(exist_ok=True)
    joblib.dump(model, ROOT / "models" / "ann_model.joblib")

    report = {"model": "StandardScaler + MLPRegressor(32,16)", "seed": SEED,
              "iterations": int(model.named_steps["ann"].n_iter_)}
    for name, df in [("validation", val), ("test", test)]:
        pred = np.clip(model.predict(df[FEATURES]), MIN_GREEN, MAX_GREEN)
        out = pd.DataFrame({"record_id": df["record_id"],
                            "y_true": df[TARGET],
                            "y_pred": np.round(pred, 3)})
        out.to_csv(ROOT / "results" / f"ann_predictions_{name}.csv", index=False)
        report[name] = metrics(df[TARGET], pred)

    (ROOT / "results" / "ann_metrics.json").write_text(json.dumps(report, indent=2))
    print("STEP 3 ANN TRAINING DONE")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
