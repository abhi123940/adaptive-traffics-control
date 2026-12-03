# STEP 5 - Product V1: Working Application

Continues from the Step 4 branch. The saved ANN (`models/ann_model.joblib`) is connected to an interface a user can operate.

## What the product does

`src/app.py` is a command-line controller. A user enters the current traffic state and receives the recommended signal plan.

| | |
|---|---|
| **Inputs** | `hour`, `queue_ns`, `queue_ew`, `arrival_ns`, `arrival_ew`, `ped_call`, `rain` |
| **Output** | NS green time, EW green time (cycle always 90 s), reason, fixed-time plan for comparison |
| **Safety** | NS green is clamped to 10-80 s, so EW always gets between 10 and 80 s as well |

## Three ways to run it

```bash
# 1. flags
python src/app.py --queue-ns 35 --queue-ew 4 --arrival-ns 18 --arrival-ew 3 --hour 8

# 2. interactive prompts (no arguments)
python src/app.py

# 3. batch CSV (columns: the seven inputs)
python src/app.py --csv my_states.csv --out recommendations.csv
```

Example output:

```
=== Recommended signal plan ===
North-South green : 63.7 s
East-West green   : 26.3 s
Cycle total       : 90 s
Reason            : North-South is busier
Fixed-time plan   : 41.2 s NS (for comparison)
```

## Error handling

| Situation | Behaviour | Exit code |
|-----------|-----------|-----------|
| Value missing, not a number, out of range, or a decimal where a whole number is needed | Clear message per field, nothing predicted | 2 |
| Batch row invalid | Row flagged in an `error` column, other rows still processed | 0 |
| Batch input file not found | Message, no crash | 2 |
| Model file missing or unreadable | Message telling the user to run `train_ann.py` | 3 |
| Interactive prompt invalid | Message and the same question is asked again | - |

## Evidence

- Source: `src/app.py`
- Run log: `docs/evidence/step5_app_runs.txt` (normal NS-heavy, EW-heavy with pedestrian call, and invalid input)
- Design sketch from Step 1: `docs/product-v1-sketch.png`

## Limitations

- Command line only; a web or touch interface is future work.
- The recommendation is for one junction and one cycle at a time, with no yellow/all-red time, turning lanes or coordination with neighbouring junctions.
- Input would have to come from sensors or detectors in real use; here it is typed in.
- Synthetic training data (see Step 1-4).

## Member contributions

| Member | Contribution |
|--------|--------------|
| Prem | `app.py` design and input validation |
| Pranshu | Model loading and prediction path |
| Team Leader | Batch CSV mode |
| Sagar | Run evidence and documentation |

> Contributions are a draft assignment; the team should confirm them before submitting.

## Git actions

```
git checkout -b step-5-product-v1        # from step-4-baseline
git add src/app.py docs/STEP-5.md docs/evidence/step5_app_runs.txt
git commit -m "Step 5: Product V1 command-line application"
git push -u origin step-5-product-v1
```

Portal deadline in the guide: **8 November 2026, 11:59:59 PM IST**.
