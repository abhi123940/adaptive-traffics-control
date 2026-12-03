"""the Step 5 application - good data, mistakes, missing files."""
import pandas as pd
import pytest

import app
from generate_data import FEATURES, MAX_GREEN, MIN_GREEN

GOOD = dict(hour=8, queue_ns=35, queue_ew=4, arrival_ns=18, arrival_ew=3, ped_call=0, rain=0)
FLAGS = ["--hour", "8", "--queue-ns", "35", "--queue-ew", "4",
         "--arrival-ns", "18", "--arrival-ew", "3"]


@pytest.fixture(scope="module")
def model():
    return app.load_model()


# ---- input checking -------------------------------------------------------
def test_good_input_accepted():
    values, errors = app.clean_inputs(GOOD)
    assert errors == [] and set(values) == set(FEATURES)


@pytest.mark.parametrize("field,bad,fragment", [
    ("hour", 24, "outside"), ("hour", -1, "outside"), ("queue_ns", 61, "outside"),
    ("arrival_ew", 30.5, "outside"), ("rain", 2, "outside"),
    ("queue_ew", "abc", "not a number"), ("hour", "nan", "finite"),
    ("queue_ns", "inf", "finite"), ("queue_ew", 3.5, "whole number"),
    ("ped_call", 0.5, "whole number"), ("hour", "", "missing"), ("hour", None, "missing"),
])
def test_bad_input_rejected(field, bad, fragment):
    _, errors = app.clean_inputs({**GOOD, field: bad})
    assert len(errors) == 1 and fragment in errors[0] and errors[0].startswith(field)


def test_all_errors_reported_together():
    _, errors = app.clean_inputs({**GOOD, "hour": 99, "queue_ns": -5})
    assert len(errors) == 2


def test_boundary_values_accepted():
    low = dict(hour=0, queue_ns=0, queue_ew=0, arrival_ns=0, arrival_ew=0, ped_call=0, rain=0)
    high = dict(hour=23, queue_ns=60, queue_ew=60, arrival_ns=30, arrival_ew=30, ped_call=1, rain=1)
    assert app.clean_inputs(low)[1] == [] and app.clean_inputs(high)[1] == []


# ---- recommendation -------------------------------------------------------
def test_plan_is_safe_and_adds_to_cycle(model):
    plan = app.recommend(model, app.clean_inputs(GOOD)[0])
    assert MIN_GREEN <= plan["ns_green_s"] <= MAX_GREEN
    assert MIN_GREEN <= plan["ew_green_s"] <= MAX_GREEN
    assert plan["ns_green_s"] + plan["ew_green_s"] == pytest.approx(app.CYCLE_S)


def test_busier_road_gets_more_green(model):
    ns = app.recommend(model, app.clean_inputs(GOOD)[0])
    ew_vals = dict(hour=8, queue_ns=4, queue_ew=35, arrival_ns=3, arrival_ew=18, ped_call=0, rain=0)
    ew = app.recommend(model, app.clean_inputs(ew_vals)[0])
    assert ns["ns_green_s"] > ew["ns_green_s"]
    assert ns["reason"] == "North-South is busier" and ew["reason"] == "East-West is busier"


def test_extreme_states_stay_in_safe_range(model):
    for q, a in [(0, 0), (60, 30), (60, 0), (0, 30)]:
        for q2, a2 in [(0, 0), (60, 30), (60, 0), (0, 30)]:
            v = dict(hour=8, queue_ns=q, queue_ew=q2, arrival_ns=a, arrival_ew=a2, ped_call=1, rain=1)
            plan = app.recommend(model, v)
            assert MIN_GREEN <= plan["ns_green_s"] <= MAX_GREEN
            assert plan["ns_green_s"] + plan["ew_green_s"] == pytest.approx(app.CYCLE_S)


# ---- command line behaviour (exit codes) ----------------------------------
def test_cli_good_run(capsys):
    assert app.main(FLAGS) == 0
    assert "Recommended signal plan" in capsys.readouterr().out


def test_cli_invalid_input_exit_2(capsys):
    assert app.main(["--hour", "25", "--queue-ns", "-5", "--queue-ew", "abc",
                     "--arrival-ns", "1", "--arrival-ew", "1"]) == 2
    assert "ERROR: invalid input" in capsys.readouterr().out


def test_cli_partial_flags_exit_2(capsys):
    assert app.main(["--hour", "8", "--queue-ns", "5"]) == 2
    assert "missing" in capsys.readouterr().out


def test_cli_missing_model_exit_3(tmp_path, capsys):
    assert app.main(FLAGS + ["--model", str(tmp_path / "nope.joblib")]) == 3
    assert "train_ann.py" in capsys.readouterr().out


def test_cli_corrupt_model_exit_3(tmp_path, capsys):
    bad = tmp_path / "bad.joblib"
    bad.write_text("junk")
    assert app.main(FLAGS + ["--model", str(bad)]) == 3


# ---- interactive mode -----------------------------------------------------
def test_interactive_reprompts_after_invalid(monkeypatch, capsys):
    answers = iter(["99", "8", "35", "4", "18", "3", "0", "0"])  # first answer invalid
    monkeypatch.setattr("builtins.input", lambda _="": next(answers))
    assert app.main([]) == 0
    out = capsys.readouterr().out
    assert "Invalid" in out and "Recommended signal plan" in out


def test_interactive_input_ending_early_exit_2(monkeypatch, capsys):  # defect D-1
    def eof(_=""):
        raise EOFError
    monkeypatch.setattr("builtins.input", eof)
    assert app.main([]) == 2
    assert "input ended" in capsys.readouterr().out


# ---- batch mode -----------------------------------------------------------
def test_batch_flags_bad_row_but_keeps_going(tmp_path, capsys):
    src = tmp_path / "in.csv"
    pd.DataFrame([GOOD, {**GOOD, "queue_ns": 99}, {**GOOD, "hour": 17}]).to_csv(src, index=False)
    out = tmp_path / "out.csv"
    assert app.main(["--csv", str(src), "--out", str(out)]) == 0
    res = pd.read_csv(out).fillna("")
    assert len(res) == 3
    assert res.loc[0, "error"] == "" and res.loc[2, "error"] == ""
    assert "queue_ns" in res.loc[1, "error"] and res.loc[1, "ns_green_s"] == ""


def test_batch_missing_file_exit_2(tmp_path, capsys):
    assert app.main(["--csv", str(tmp_path / "none.csv")]) == 2
    assert "not found" in capsys.readouterr().out


def test_batch_empty_file_exit_2(tmp_path, capsys):  # defect D-2
    f = tmp_path / "empty.csv"
    f.write_text("")
    assert app.main(["--csv", str(f), "--out", str(tmp_path / "o.csv")]) == 2
    assert "could not be read" in capsys.readouterr().out


def test_batch_header_only_exit_2(tmp_path, capsys):  # defect D-3
    f = tmp_path / "h.csv"
    f.write_text(",".join(FEATURES) + "\n")
    assert app.main(["--csv", str(f), "--out", str(tmp_path / "o.csv")]) == 2
    assert "no data rows" in capsys.readouterr().out


def test_batch_missing_column_flags_every_row(tmp_path):
    f = tmp_path / "m.csv"
    pd.DataFrame([GOOD]).drop(columns=["rain"]).to_csv(f, index=False)
    out = tmp_path / "o.csv"
    assert app.main(["--csv", str(f), "--out", str(out)]) == 0
    assert "rain: value is missing" in pd.read_csv(out)["error"].iloc[0]
