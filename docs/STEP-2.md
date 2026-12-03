# STEP 2 - Cited, Clean, Validated and Reproducible Data Pipeline

**Goal:** prepare a data pipeline that anyone can re-run and get the same files. Step 2 does not train the final ANN.

## Data source and citation

- Source: synthetic generator `src/generate_data.py` (seed 42, 3000 rows).
- Label logic: Webster-inspired proportional green split (F. V. Webster, *Traffic Signal Settings*, Road Research Technical Paper No. 39, 1958), see `docs/STEP-1.md`.
- Synthetic origin is declared openly; no real junction data is claimed.

## Pipeline

```
generate (seed 42) -> validate_data.validate -> save data/raw/traffic_full.csv
                   -> split 70 / 15 / 15 (seed 42)
                   -> data/processed/train.csv, validation.csv, test.csv
```

Run: `python src/prepare_data.py`

| Output file | Rows |
|-------------|------|
| `data/processed/train.csv` | 2100 |
| `data/processed/validation.csv` | 450 |
| `data/processed/test.csv` | 450 |

The split is reproducible (fixed seed) and the validator must report no problems before any file is saved.

## Evidence

- Executed notebook: `notebooks/01_data_pipeline.ipynb` (outputs saved inside).
- Validator logs: `docs/evidence/step1_validate_fail.txt` and `step1_validate_pass.txt`.
- Split summary: `data/processed/split_summary.json`.

## Limitations

- Synthetic data, one junction, no seasonal effects.
- Features are independent draws plus peak-hour scaling, so real data will be messier.

## Member contributions

| Member | Contribution |
|--------|--------------|
| Team Leader | Generator and validator |
| Pranshu | Split design and leakage checks |
| Sagar | Notebook and summary statistics |
| Prem | Documentation |

> Contributions are a draft assignment; the team should confirm them before submitting.
