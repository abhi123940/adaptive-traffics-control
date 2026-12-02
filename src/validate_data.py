"""Data-quality checker used in Step 1 and Step 2.

Usage:
    python src/validate_data.py [path/to/file.csv] [--expect-rows N]

Prints STEP 1 DATA CHECK PASSED (exit code 0) or STEP 1 DATA CHECK FAILED
with the list of problems (exit code 1).
"""
import argparse
import re
import sys

import pandas as pd

COLUMNS = [
    "record_id", "hour", "queue_ns", "queue_ew",
    "arrival_ns", "arrival_ew", "ped_call", "rain", "green_ns_s",
]
RANGES = {
    "hour": (0, 23),
    "queue_ns": (0, 60),
    "queue_ew": (0, 60),
    "arrival_ns": (0, 30),
    "arrival_ew": (0, 30),
    "ped_call": (0, 1),
    "rain": (0, 1),
    "green_ns_s": (10, 80),
}
ID_PATTERN = re.compile(r"^TRF-\d{3,}$")


def validate(df, expect_rows=None):
    """Return a list of human-readable problems (empty list = clean)."""
    problems = []
    missing_cols = [c for c in COLUMNS if c not in df.columns]
    if missing_cols:
        return [f"missing columns: {missing_cols}"]
    if list(df.columns) != COLUMNS:
        problems.append(f"column order/extra columns differ from {COLUMNS}")
    if expect_rows is not None and len(df) != expect_rows:
        problems.append(f"expected {expect_rows} rows but found {len(df)}")

    for col in COLUMNS:
        n_missing = int(df[col].isna().sum())
        if n_missing:
            problems.append(f"{col}: {n_missing} missing value(s)")

    dup = df["record_id"][df["record_id"].duplicated()].tolist()
    if dup:
        problems.append(f"duplicate record_id: {dup}")
    bad_ids = [r for r in df["record_id"].astype(str) if not ID_PATTERN.match(r)]
    if bad_ids:
        problems.append(f"record_id with bad format: {bad_ids[:5]}")

    for col, (lo, hi) in RANGES.items():
        series = pd.to_numeric(df[col], errors="coerce")
        non_numeric = df[col][series.isna() & df[col].notna()]
        if len(non_numeric):
            problems.append(f"{col}: non-numeric values at rows {non_numeric.index.tolist()}")
        bad = df.loc[(series < lo) | (series > hi), ["record_id", col]]
        for _, r in bad.iterrows():
            problems.append(f"{r['record_id']}: {col}={r[col]} outside [{lo}, {hi}]")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", default="data/sample_input.csv")
    ap.add_argument("--expect-rows", type=int, default=None)
    args = ap.parse_args(argv)

    df = pd.read_csv(args.path)
    problems = validate(df, args.expect_rows)
    print(f"Checked {args.path}: {len(df)} rows, {len(df.columns)} columns")
    if problems:
        print("STEP 1 DATA CHECK FAILED")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("STEP 1 DATA CHECK PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
