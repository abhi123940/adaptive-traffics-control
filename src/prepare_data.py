"""Step 2 data pipeline: generate -> validate -> split -> save.

Run from the repository root:
    python src/prepare_data.py
"""
import json
import sys
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_data import generate  # noqa: E402
from validate_data import validate  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SEED = 42
N_ROWS = 3000


def main():
    raw_dir = ROOT / "data" / "raw"
    out_dir = ROOT / "data" / "processed"
    raw_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = generate(N_ROWS, seed=SEED)
    problems = validate(df, expect_rows=N_ROWS)
    if problems:
        print("DATA CHECK FAILED")
        for p in problems:
            print(" -", p)
        return 1
    df.to_csv(raw_dir / "traffic_full.csv", index=False)

    # 70 % train, 15 % validation, 15 % test (fixed seed -> reproducible)
    train, rest = train_test_split(df, test_size=0.30, random_state=SEED)
    val, test = train_test_split(rest, test_size=0.50, random_state=SEED)
    for name, part in [("train", train), ("validation", val), ("test", test)]:
        part.reset_index(drop=True).to_csv(out_dir / f"{name}.csv", index=False)

    summary = {
        "seed": SEED,
        "rows_total": len(df),
        "rows_train": len(train),
        "rows_validation": len(val),
        "rows_test": len(test),
        "target_mean_train": round(float(train["green_ns_s"].mean()), 3),
        "target_std_train": round(float(train["green_ns_s"].std()), 3),
    }
    (out_dir / "split_summary.json").write_text(json.dumps(summary, indent=2))
    print("STEP 2 DATA PIPELINE DONE")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
