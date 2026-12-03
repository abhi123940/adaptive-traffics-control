"""the data validator (Step 1) catches each kind of bad row."""
import pandas as pd
import pytest

from conftest import ROOT
from validate_data import validate


@pytest.fixture
def sample():
    return pd.read_csv(ROOT / "data" / "sample_input.csv")


def test_sample_is_clean(sample):
    assert validate(sample, expect_rows=20) == []


def test_negative_queue_detected(sample):
    sample.loc[4, "queue_ns"] = -3  # the planned TRF-005 failure
    problems = validate(sample)
    assert any("TRF-005" in p and "queue_ns" in p for p in problems)


def test_missing_value_detected(sample):
    sample.loc[2, "arrival_ew"] = None
    assert any("arrival_ew: 1 missing" in p for p in validate(sample))


def test_duplicate_id_detected(sample):
    sample.loc[1, "record_id"] = sample.loc[0, "record_id"]
    assert any("duplicate record_id" in p for p in validate(sample))


def test_bad_id_format_detected(sample):
    sample.loc[0, "record_id"] = "ROW-1"
    assert any("bad format" in p for p in validate(sample))


def test_non_numeric_detected(sample):
    sample["queue_ew"] = sample["queue_ew"].astype(object)
    sample.loc[3, "queue_ew"] = "abc"
    assert any("non-numeric" in p for p in validate(sample))


def test_missing_column_detected(sample):
    assert any("missing columns" in p for p in validate(sample.drop(columns=["rain"])))


def test_row_count_mismatch(sample):
    assert any("expected 25 rows" in p for p in validate(sample, expect_rows=25))


@pytest.mark.parametrize("value,ok", [(0, True), (60, True), (-1, False), (61, False)])
def test_queue_boundaries(sample, value, ok):
    sample.loc[0, "queue_ns"] = value
    assert (validate(sample) == []) is ok
