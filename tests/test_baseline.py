"""the Step 4 baseline is fair and the alignment check works."""
import json

import pandas as pd
import pytest

from conftest import ROOT
from compare_baseline import check_alignment

R = ROOT / "results"
P = ROOT / "data" / "processed"


@pytest.fixture
def pair():
    src = pd.read_csv(P / "test.csv")
    pred = pd.read_csv(R / "ann_predictions_test.csv")
    return src, pred


def test_baseline_value_is_training_mean_only():
    train = pd.read_csv(P / "train.csv")["green_ns_s"].mean()
    saved = json.loads((R / "baseline_metrics.json").read_text())["fixed_green_s"]
    assert saved == pytest.approx(train, abs=0.001)


def test_saved_predictions_are_aligned(pair):
    check_alignment(*pair, "test")  # must not raise


def test_alignment_rejects_wrong_length(pair):
    src, pred = pair
    with pytest.raises(ValueError, match="rows"):
        check_alignment(src, pred.iloc[:-1], "test")


def test_alignment_rejects_shuffled_rows(pair):
    src, pred = pair
    with pytest.raises(ValueError, match="record_id order"):
        check_alignment(src, pred.sample(frac=1, random_state=0), "test")


def test_alignment_rejects_changed_labels(pair):
    src, pred = pair
    pred = pred.copy()
    pred.loc[0, "y_true"] += 5
    with pytest.raises(ValueError, match="y_true"):
        check_alignment(src, pred, "test")


def test_ann_beats_baseline_on_test():
    rows = json.loads((R / "baseline_metrics.json").read_text())["rows"]
    mae = {r["method"]: r["mae"] for r in rows if r["split"] == "test"}
    assert mae["ANN"] < mae["Fixed-time baseline"]
