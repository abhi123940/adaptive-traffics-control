# STEP 3 - Build and Train an ANN

## Task

Predict `green_ns_s` (recommended North-South green time in seconds) from the seven input fields described in the README Data Dictionary.

## Model

| Item | Value |
|------|-------|
| Pipeline | `StandardScaler` then `MLPRegressor` |
| Hidden layers | 32 and 16 neurons, ReLU |
| Optimiser | Adam, max 800 iterations (converged after 621) |
| Random seed | 42 |
| Scaling | Fitted on training rows only (no leakage) |
| Safety | Predictions clamped to 10-80 s |

## Files

| File | Purpose |
|------|---------|
| `src/train_ann.py` | Repeatable training script |
| `notebooks/02_ann_model.ipynb` | Executed notebook with figures and sanity checks |
| `models/ann_model.joblib` | Saved model |
| `results/ann_predictions_validation.csv`, `results/ann_predictions_test.csv` | `record_id, y_true, y_pred` |
| `results/ann_metrics.json` | MAE, RMSE, R2 |
| `results/ann_loss_curve.png`, `results/ann_actual_vs_predicted.png` | Figures |

## Results (actual values from the saved run)

| Split | MAE (s) | RMSE (s) | R2 |
|-------|---------|----------|----|
| Validation | 1.4708 | 1.9330 | 0.9703 |
| Test | 1.4216 | 1.8763 | 0.9745 |

The labels contain Gaussian noise with standard deviation 1.5 s, so an RMSE near 1.9 s is close to the best any model could do on this data.

## Sanity check

A heavy NS queue (35 vehicles NS, 4 EW) gave about 64 s of NS green; the mirrored situation gave about 17 s. The ANN has learned adaptive behaviour.

## Limitations

- Synthetic labels from a formula: the ANN is learning that formula, not real driver behaviour.
- Test set was used only once for the final report, not for tuning.
- No hyper-parameter search was done; one architecture was chosen up front.

## Member contributions

| Member | Contribution |
|--------|--------------|
| Pranshu | `train_ann.py`, architecture choice |
| Sagar | Notebook figures and sanity checks |
| Team Leader | Prediction-file format and review |
| Prem | This documentation |

> Contributions are a draft assignment; the team should confirm them before submitting.

## Git actions for this step

```
git checkout -b step-3-ann-model
git add src/train_ann.py notebooks/02_ann_model.ipynb models results docs/STEP-3.md
git commit -m "Step 3: train ANN, save model, predictions and metrics"
git push -u origin step-3-ann-model
```
