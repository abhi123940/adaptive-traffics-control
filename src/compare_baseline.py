"""Step 4: compare the Step 3 ANN with a fixed-time baseline.

Run from the repository root:
    python src/compare_baseline.py

Fairness rules enforced here
    1. Each saved ANN prediction file must match the Step 2 CSV row by row
       (same record_id order and same true label) BEFORE any score is computed.
    2. The baseline value is computed from the TRAINING split only.
    3. The ANN is not retrained and test labels are never used to pick the baseline.
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_data import TARGET  # noqa: E402
from train_ann import metrics  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def check_alignment(source, pred, name):
    if len(source) != len(pred):
        raise ValueError(f"{name}: {len(source)} source rows vs {len(pred)} prediction rows")
    if not (source["record_id"].values == pred["record_id"].values).all():
        raise ValueError(f"{name}: record_id order differs from the Step 2 CSV")
    if not np.allclose(source[TARGET].values, pred["y_true"].values):
        raise ValueError(f"{name}: y_true does not match the Step 2 labels")


def main():
    data = ROOT / "data" / "processed"
    res = ROOT / "results"
    train = pd.read_csv(data / "train.csv")

    fixed_green = float(train[TARGET].mean())  # training split only
    rows, figure_data = [], {}
    for split in ["validation", "test"]:
        source = pd.read_csv(data / f"{split}.csv")
        ann = pd.read_csv(res / f"ann_predictions_{split}.csv")
        check_alignment(source, ann, split)

        paired = pd.DataFrame({
            "record_id": source["record_id"],
            "y_true": source[TARGET],
            "ann_pred": ann["y_pred"],
            "baseline_pred": round(fixed_green, 3),
        })
        paired["ann_abs_error"] = (paired.y_true - paired.ann_pred).abs().round(3)
        paired["baseline_abs_error"] = (paired.y_true - paired.baseline_pred).abs().round(3)
        paired.to_csv(res / f"paired_predictions_{split}.csv", index=False)
        figure_data[split] = paired

        for method, col in [("Fixed-time baseline", "baseline_pred"), ("ANN", "ann_pred")]:
            m = metrics(paired.y_true, paired[col])
            rows.append({"split": split, "method": method, **m})

    comparison = pd.DataFrame(rows)
    comparison.to_csv(res / "comparison.csv", index=False)

    out = {"baseline": "fixed green = mean of training labels",
           "fixed_green_s": round(fixed_green, 3), "rows": rows}
    # relative improvement on the test split
    t = comparison[comparison.split == "test"].set_index("method")
    out["test_mae_improvement_pct"] = round(
        100 * (t.loc["Fixed-time baseline", "mae"] - t.loc["ANN", "mae"])
        / t.loc["Fixed-time baseline", "mae"], 1)
    (res / "baseline_metrics.json").write_text(json.dumps(out, indent=2))

    # one comparison figure: MAE and RMSE for both methods on both splits
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    for ax, measure in zip(axes, ["mae", "rmse"]):
        pivot = comparison.pivot(index="split", columns="method", values=measure)
        pivot.plot.bar(ax=ax, rot=0)
        ax.set_ylabel(f"{measure.upper()} (seconds)")
        ax.set_title(f"{measure.upper()} - lower is better")
        ax.set_xlabel("")
        ax.set_ylim(0, pivot.values.max() * 1.4)  # headroom so the legend never covers bars
        ax.legend(loc="upper right", fontsize=8, title=None)
    fig.suptitle("Fixed-time baseline vs ANN (same rows, same measures)")
    fig.tight_layout()
    fig.savefig(res / "comparison_figure.png", dpi=130)

    print("STEP 4 BASELINE COMPARISON DONE")
    print(f"Fixed green (training mean): {fixed_green:.2f} s")
    print(comparison.to_string(index=False))
    print(f"Test MAE improvement of ANN over baseline: {out['test_mae_improvement_pct']} %")
    return 0


if __name__ == "__main__":
    sys.exit(main())
