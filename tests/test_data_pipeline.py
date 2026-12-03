"""the Step 2 dataset and splits."""
import pandas as pd
import pytest

from conftest import ROOT
from generate_data import MAX_GREEN, MIN_GREEN, generate, optimal_green
from validate_data import validate

P = ROOT / "data" / "processed"


@pytest.fixture(scope="module")
def splits():
    return {n: pd.read_csv(P / f"{n}.csv") for n in ("train", "validation", "test")}


def test_split_sizes(splits):
    assert {k: len(v) for k, v in splits.items()} == {"train": 2100, "validation": 450, "test": 450}


def test_every_split_passes_validator(splits):
    for name, df in splits.items():
        assert validate(df) == [], name


def test_splits_do_not_overlap(splits):
    ids = [set(df["record_id"]) for df in splits.values()]
    assert not (ids[0] & ids[1]) and not (ids[0] & ids[2]) and not (ids[1] & ids[2])


def test_generation_is_repeatable():
    pd.testing.assert_frame_equal(generate(50, seed=1), generate(50, seed=1))
    assert not generate(50, seed=1).equals(generate(50, seed=2))


def test_generated_target_always_in_safe_range():
    df = generate(500, seed=3)
    assert df["green_ns_s"].between(MIN_GREEN, MAX_GREEN).all()


def test_label_rule_gives_busier_road_more_green():
    ns_heavy = optimal_green(40, 5, 20, 3, 0, 0)
    ew_heavy = optimal_green(5, 40, 3, 20, 0, 0)
    assert ns_heavy > ew_heavy
