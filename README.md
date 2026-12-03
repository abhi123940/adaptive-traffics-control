# Adaptive Traffic Signal Control

An ANN-based controller that recommends how long the North-South phase of a four-way junction should stay green, compared fairly against a fixed-time signal plan.

Built step by step following the GitHub Capstone guides (Steps 1-6).

## Team

| Member | Role |
|--------|------|
| Team Leader | Leader |
| Pranshu | Member |
| Sagar | Member |
| Prem | Member |

Per-step contributions are listed at the end of each `docs/STEP-N.md`.

## Project steps

| Step | Branch | What it adds |
|------|--------|--------------|
| 1 | `step-1-foundation` | Problem statement, data dictionary, 20-row starter data, validator, baseline plan, product sketch |
| 2 | `step-2-data-pipeline` | Cited synthetic dataset, train/validation/test split, executed notebook |
| 3 | `step-3-ann-model` | ANN training script, saved model, predictions, metrics |
| 4 | `step-4-baseline` | Fixed-time baseline, comparison CSV, figure, executed notebook |
| 5 | `step-5-product-v1` | Command-line application using the saved model |
| 6 | `step-6-testing` | Automated tests and test report |

## Quick start

```bash
pip install -r requirements.txt
python src/prepare_data.py          # Step 2: build and split data
python src/train_ann.py             # Step 3: train ANN
python src/compare_baseline.py      # Step 4: ANN vs fixed-time baseline
python src/app.py --queue-ns 25 --queue-ew 5 --arrival-ns 15 --arrival-ew 4 --hour 8
python tests/run_report.py          # Step 6: regenerate docs/TEST-REPORT.md
python -m pytest -q                 # Step 6: unit tests
```

## Data Dictionary

File: `data/sample_input.csv` (20-row starter) and `data/processed/*.csv` (full splits). All files share the same columns.

| Field | Type | Unit | Allowed range | Description |
|-------|------|------|---------------|-------------|
| `record_id` | text | - | `TRF-###` | Unique row identifier |
| `hour` | integer | hour | 0 - 23 | Hour of day when the observation was taken |
| `queue_ns` | integer | vehicles | 0 - 60 | Vehicles waiting on the North-South road |
| `queue_ew` | integer | vehicles | 0 - 60 | Vehicles waiting on the East-West road |
| `arrival_ns` | float | vehicles/min | 0 - 30 | Arrival rate on the North-South road |
| `arrival_ew` | float | vehicles/min | 0 - 30 | Arrival rate on the East-West road |
| `ped_call` | integer | flag | 0 or 1 | 1 if a pedestrian crossing was requested |
| `rain` | integer | flag | 0 or 1 | 1 if it is raining |
| `green_ns_s` | float | seconds | 10 - 80 | **Target**: recommended NS green time |

No field may be empty. `record_id` must be unique.

## Repository layout

```
data/            sample_input.csv, raw/, processed/ (train, validation, test)
docs/            STEP-1 ... STEP-6, baseline-pseudocode.md, product-v1-sketch.png, evidence/
notebooks/       executed Jupyter notebooks for Steps 2-4
src/             generate_data, validate_data, prepare_data, train_ann, compare_baseline, app
models/          saved ANN (joblib)
results/         metrics, predictions, comparison figure
tests/           pytest tests and report generator
```

## Honest limitation

Data is synthetic and the label comes from a formula. Scores show the pipeline works, not real-world accuracy.
