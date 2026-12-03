"""Product V1 - Adaptive Traffic Signal Controller (command line).

Three ways to use it, from the repository root:

1. Flags (one junction state):
     python src/app.py --queue-ns 25 --queue-ew 5 --arrival-ns 15 --arrival-ew 4 --hour 8
2. Interactive prompts (just run it with no arguments):
     python src/app.py
3. Batch CSV (many junction states):
     python src/app.py --csv input.csv --out recommendations.csv

Exit codes: 0 ok, 2 invalid input or unusable input file, 3 model file missing or unreadable.
"""
import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_data import FEATURES, MAX_GREEN, MIN_GREEN  # noqa: E402
from validate_data import RANGES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "ann_model.joblib"
BASELINE_PATH = ROOT / "results" / "baseline_metrics.json"
CYCLE_S = MIN_GREEN + MAX_GREEN  # 90 s: NS and EW green always add up to this
INTEGER_FIELDS = {"hour", "queue_ns", "queue_ew", "ped_call", "rain"}

PROMPTS = {
    "hour": "Hour of day (0-23)",
    "queue_ns": "Vehicles waiting North-South (0-60)",
    "queue_ew": "Vehicles waiting East-West (0-60)",
    "arrival_ns": "Arrival rate North-South, vehicles/min (0-30)",
    "arrival_ew": "Arrival rate East-West, vehicles/min (0-30)",
    "ped_call": "Pedestrian call? (0 = no, 1 = yes)",
    "rain": "Raining? (0 = no, 1 = yes)",
}


class ModelMissingError(Exception):
    pass


def load_model(path=MODEL_PATH):
    path = Path(path)
    if not path.exists():
        raise ModelMissingError(
            f"Model file not found: {path}. Run 'python src/train_ann.py' first.")
    try:
        return joblib.load(path)
    except Exception as exc:  # corrupt or incompatible file
        raise ModelMissingError(f"Model file could not be read ({exc}).") from exc


def clean_inputs(raw):
    """Convert raw values to numbers and range-check them.

    Returns (values, errors). `values` is only usable when `errors` is empty.
    """
    values, errors = {}, []
    for field in FEATURES:
        if field not in raw or raw[field] is None or str(raw[field]).strip() == "":
            errors.append(f"{field}: value is missing")
            continue
        try:
            number = float(raw[field])
        except (TypeError, ValueError):
            errors.append(f"{field}: '{raw[field]}' is not a number")
            continue
        if not np.isfinite(number):
            errors.append(f"{field}: value must be finite")
            continue
        lo, hi = RANGES[field]
        if number < lo or number > hi:
            errors.append(f"{field}: {number:g} is outside the allowed range {lo}-{hi}")
            continue
        if field in INTEGER_FIELDS and number != int(number):
            errors.append(f"{field}: {number:g} must be a whole number")
            continue
        values[field] = int(number) if field in INTEGER_FIELDS else number
    return values, errors


def fixed_time_reference():
    try:
        return float(json.loads(BASELINE_PATH.read_text())["fixed_green_s"])
    except Exception:
        return None


def recommend(model, values):
    """Return the signal plan for one validated traffic state."""
    frame = pd.DataFrame([values])[FEATURES]
    ns = float(np.clip(model.predict(frame)[0], MIN_GREEN, MAX_GREEN))
    d_ns = values["queue_ns"] + 2 * values["arrival_ns"]
    d_ew = values["queue_ew"] + 2 * values["arrival_ew"]
    if d_ns > 1.1 * d_ew:
        reason = "North-South is busier"
    elif d_ew > 1.1 * d_ns:
        reason = "East-West is busier"
    else:
        reason = "Both roads have similar demand"
    return {
        "ns_green_s": round(ns, 1),
        "ew_green_s": round(CYCLE_S - ns, 1),
        "cycle_s": CYCLE_S,
        "fixed_time_ns_green_s": fixed_time_reference(),
        "reason": reason,
    }


def format_plan(plan):
    lines = [
        "=== Recommended signal plan ===",
        f"North-South green : {plan['ns_green_s']:.1f} s",
        f"East-West green   : {plan['ew_green_s']:.1f} s",
        f"Cycle total       : {plan['cycle_s']:.0f} s",
        f"Reason            : {plan['reason']}",
    ]
    if plan["fixed_time_ns_green_s"] is not None:
        lines.append(f"Fixed-time plan   : {plan['fixed_time_ns_green_s']:.1f} s NS (for comparison)")
    return "\n".join(lines)


def run_batch(model, csv_path, out_path):
    """Recommend for every row; invalid rows get an error message, not a crash."""
    try:
        df = pd.read_csv(csv_path)
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError) as exc:
        print(f"ERROR: input file could not be read as a CSV table ({exc}).")
        return 2
    if df.empty:
        print(f"ERROR: input file has no data rows: {csv_path}")
        return 2
    results = []
    for _, row in df.iterrows():
        values, errors = clean_inputs(row.to_dict())
        if errors:
            results.append({"ns_green_s": np.nan, "ew_green_s": np.nan,
                            "reason": "", "error": "; ".join(errors)})
        else:
            plan = recommend(model, values)
            results.append({"ns_green_s": plan["ns_green_s"], "ew_green_s": plan["ew_green_s"],
                            "reason": plan["reason"], "error": ""})
    out = pd.concat([df.reset_index(drop=True), pd.DataFrame(results)], axis=1)
    out.to_csv(out_path, index=False)
    n_bad = int((out["error"] != "").sum())
    print(f"Wrote {len(out)} rows to {out_path} ({n_bad} invalid row(s) flagged in the 'error' column).")
    return 0


def prompt_interactive():
    """Ask for every field. Returns None if the input ends before all are answered."""
    print("Adaptive Traffic Signal Controller - enter the current traffic state.")
    values = {}
    for field in FEATURES:
        while True:
            try:
                entered = input(f"{PROMPTS[field]}: ")
            except (EOFError, KeyboardInterrupt):
                print("\nERROR: input ended before all values were entered.")
                return None
            parsed, errors = clean_inputs({**{f: 0 for f in FEATURES}, field: entered})
            if field in parsed and not [e for e in errors if e.startswith(field)]:
                values[field] = parsed[field]
                break
            print("  Invalid:", "; ".join(e for e in errors if e.startswith(field)))
    return values


def build_parser():
    ap = argparse.ArgumentParser(description="Adaptive traffic signal controller (Product V1)")
    ap.add_argument("--hour")
    ap.add_argument("--queue-ns")
    ap.add_argument("--queue-ew")
    ap.add_argument("--arrival-ns")
    ap.add_argument("--arrival-ew")
    ap.add_argument("--ped-call", default="0")
    ap.add_argument("--rain", default="0")
    ap.add_argument("--csv", help="batch mode: input CSV with the seven feature columns")
    ap.add_argument("--out", default="recommendations.csv", help="batch mode output file")
    ap.add_argument("--model", default=str(MODEL_PATH))
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        model = load_model(args.model)
    except ModelMissingError as exc:
        print(f"ERROR: {exc}")
        return 3

    if args.csv:
        if not Path(args.csv).exists():
            print(f"ERROR: input file not found: {args.csv}")
            return 2
        return run_batch(model, args.csv, args.out)

    flag_values = {"hour": args.hour, "queue_ns": args.queue_ns, "queue_ew": args.queue_ew,
                   "arrival_ns": args.arrival_ns, "arrival_ew": args.arrival_ew,
                   "ped_call": args.ped_call, "rain": args.rain}
    if all(v is None for k, v in flag_values.items() if k not in ("ped_call", "rain")):
        values = prompt_interactive()
        if values is None:
            return 2
    else:
        values, errors = clean_inputs(flag_values)
        if errors:
            print("ERROR: invalid input")
            for e in errors:
                print(f"  - {e}")
            return 2
    print(format_plan(recommend(model, values)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
