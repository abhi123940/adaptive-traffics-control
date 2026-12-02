# Baseline plan (pseudocode)

## Question both methods answer

> Given the traffic state, how many seconds of NS green should the next cycle use?

Both the ANN and the baseline are scored on the **same validation and test rows** with the **same measures** (MAE, RMSE, R2).

## Baseline: fixed-time signal plan

A fixed-time controller ignores traffic and always gives the same green. We fit that single number on the **training split only**.

```
LOAD train.csv
fixed_green  <- MEAN(train.green_ns_s)          # no test labels used

FOR each row in validation.csv and test.csv:
    prediction <- fixed_green

COMPUTE MAE, RMSE, R2 against the true green_ns_s
SAVE metrics, paired predictions, comparison figure
```

Tie rule: not needed (regression). Rounding: none, values kept as floats.

## ANN plan (Step 3)

```
LOAD train.csv, validation.csv, test.csv
FIT StandardScaler on train features only
TRAIN MLPRegressor(hidden=(32, 16)) on scaled train features
PREDICT validation and test rows
CLAMP predictions to [10, 80] seconds
SAVE model, predictions, metrics
```

## Fairness checks

1. Row `record_id` order in each prediction file must match the source CSV row-by-row.
2. Baseline statistic is computed from the training split only.
3. The ANN is not retrained inside the comparison script.
