# STEP 4 - Build a Fair Baseline

## What the baseline is

A **fixed-time signal plan**: every cycle uses the same NS green time. That single value is the **mean of the training labels (41.17 s)**. It answers the same question as the ANN (how many seconds of NS green?) on the same validation and test rows, scored with the same measures.

Why it is a fair baseline:

1. Computed from the **training split only** - no validation or test labels used.
2. ANN prediction files are checked **row by row** against the Step 2 CSVs (same `record_id` order, same true labels) before any score is computed.
3. The ANN is **not retrained** in the comparison script.

## Evidence files

| Evidence | File |
|----------|------|
| Repeatable script | `src/compare_baseline.py` |
| Executed notebook | `notebooks/03_baseline_comparison.ipynb` |
| Metrics | `results/baseline_metrics.json` |
| Comparison table | `results/comparison.csv` |
| Row-aligned paired predictions | `results/paired_predictions_validation.csv`, `results/paired_predictions_test.csv` |
| Comparison figure | `results/comparison_figure.png` |

## Actual results

| Split | Method | MAE (s) | RMSE (s) | R2 |
|-------|--------|---------|----------|----|
| Validation | Fixed-time baseline | 9.1316 | 11.2084 | -0.0000 |
| Validation | ANN | 1.4708 | 1.9330 | 0.9703 |
| Test | Fixed-time baseline | 9.5800 | 11.7588 | -0.0002 |
| Test | ANN | 1.4217 | 1.8763 | 0.9745 |

- The ANN cuts test MAE by **85.2 %** against the fixed-time plan.
- On the test split the ANN has a smaller error than the baseline on **415 of 450** rows.
- Test MAE is 1.4217 here versus 1.4216 in Step 3 because the saved prediction file stores values rounded to 3 decimals.

## Limitations

- The data is synthetic and the label is a formula of the inputs, so the large gap partly reflects that. It shows the pipeline works, not a guaranteed real-world gain.
- The error is in seconds of recommended green time. It is **not** measured vehicle delay; a traffic simulator would be needed for that.
- The baseline is deliberately very simple. A stronger one (for example, a rule that gives more green to the longer queue) could be added later.

## This is not Product V1

Step 4 only establishes a fair benchmark. Step 5 connects the model to an input/output application.

## Member contributions

| Member | Contribution |
|--------|--------------|
| Sagar | `compare_baseline.py`, figure |
| Pranshu | Alignment checks, review of ANN files |
| Team Leader | Notebook |
| Prem | This documentation, portal submission |

> Contributions are a draft assignment; the team should confirm them before submitting.

## Git actions

```
git checkout -b step-4-baseline          # created from step-3-ann-model
git add src/compare_baseline.py notebooks/03_baseline_comparison.ipynb results docs/STEP-4.md
git commit -m "Step 4: fixed-time baseline, comparison metrics, figure and notebook"
git push -u origin step-4-baseline
```

Portal deadline in the guide: **20 October 2026, 11:59 PM IST**. Late submissions are recorded for grading.
