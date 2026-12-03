# STEP 6 - Test and Validate the Application

Starts from the working Step 5 application (`src/app.py`). The goal is to check what it does with good data, with mistakes and with missing files, and to record what we expected and what we actually saw.

## Test plan

| Area | What we change | Why | What we expect |
|------|----------------|-----|----------------|
| Normal traffic | NS jammed / EW jammed / equal demand | The busier road should get more green | Plan within 10-80 s per road, cycle total 90 s |
| Extreme traffic | All zero, all at maximum | Safety clamp must hold | Never below 10 s or above 80 s for either road |
| Bad values | Out of range, text, decimals, missing flags | Users make mistakes | One clear message per field, exit code 2, no traceback |
| Interactive mode | Invalid answer, then valid; input ends early | Typing mistakes, closed terminals | Question repeated; clean exit 2 |
| Batch mode | One bad row; missing, empty, header-only file | Real files are messy | Bad row flagged, others processed; unusable file gives exit 2 |
| Missing files | Model absent or corrupt | Deployment mistakes | Message telling the user to run `train_ann.py`, exit 3 |
| Data and baseline | Validator rules, split sizes, no overlap, row alignment | Step 1-4 guarantees should keep holding | Violations are detected |

## How to run

```bash
python -m pytest -q            # 54 automated tests
python tests/run_report.py     # runs everything and rewrites docs/TEST-REPORT.md
```

## Results

| Check | Result |
|-------|--------|
| Automated tests (`tests/`) | 54 of 54 passed |
| End-to-end scenarios S01-S18 | 18 of 18 passed |

Full expected-versus-actual table: **`docs/TEST-REPORT.md`** (generated from the real runs).

## Defects found, fixed and retested

| ID | Defect | Fix | Retest |
|----|--------|-----|--------|
| D-1 | Interactive mode crashed with a traceback when input ended early | Catch `EOFError`, message, exit 2 | S12 passed |
| D-2 | Empty CSV crashed with `EmptyDataError` | Catch read errors, message, exit 2 | S15 passed |
| D-3 | Header-only CSV crashed with `KeyError: 'error'` | Reject files with no data rows, exit 2 | S16 passed |

The behaviour before the fix is saved in `docs/evidence/step6_defects_before_fix.txt`. The three automated tests for these defects were confirmed to **fail on the old code** and pass on the fixed code.

## Evidence

- Tests: `tests/test_validate.py`, `tests/test_data_pipeline.py`, `tests/test_baseline.py`, `tests/test_app.py`
- Report generator: `tests/run_report.py`
- Report: `docs/TEST-REPORT.md`
- Defect evidence: `docs/evidence/step6_defects_before_fix.txt`
- Fix: `src/app.py`

## Limitations

- Tests use the synthetic dataset; they prove the pipeline and application behave correctly, not that the controller works on a real junction.
- Empty-junction input (all zeros) is outside the training data, so the ANN output there is safe but not meaningful.
- A pedestrian call always adds green time to North-South because that is the rule in the training formula.
- Not tested: heavy load, live sensors, yellow/all-red timing, several junctions.

## Member contributions

| Member | Contribution |
|--------|--------------|
| Team Leader | Test plan, scenarios S01-S09 |
| Pranshu | Automated tests for data and baseline |
| Sagar | Interactive and batch tests, defect fixes |
| Prem | Report generator and this documentation |

> Contributions are a draft assignment; the team should confirm them before submitting.

## Git actions

```
git checkout -b step-6-testing           # from step-5-product-v1
git add src/app.py tests docs/STEP-6.md docs/TEST-REPORT.md docs/evidence/step6_defects_before_fix.txt
git commit -m "Step 6: tests, test report and fixes for three input-handling defects"
git push -u origin step-6-testing
```

Then submit the repository URL, the branch name (`step-6-testing`) and the evidence paths above in the portal completion note.
