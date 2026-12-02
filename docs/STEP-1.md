# STEP 1 - Problem, Team Responsibilities and Starter Data

## 1. Problem statement

Many junctions run **fixed-time signals**: every cycle gives the same green time to each road, whatever the traffic is. When one approach is jammed and the other is empty, vehicles queue for no reason, fuel is wasted and delays grow.

**Our project builds an adaptive controller** that looks at the current traffic state at a four-way junction and recommends how many seconds of green the **North-South (NS)** phase should get in the next cycle. The East-West (EW) phase receives the remaining cycle time.

| Item | Description |
|------|-------------|
| Users | Traffic operators / a junction controller unit |
| Input | Queue length and arrival rate on both roads, hour of day, pedestrian call, rain flag |
| Output | Recommended NS green time in seconds (10 to 80 s) |
| Technique | Artificial Neural Network (regression), compared with a fixed-time baseline |
| Safety rule | Output is always clamped to 10-80 s so a bad prediction can never starve a road |

## 2. Data source (Step 2 cited source)

Real junction counts were not supplied for this project, so the data is **synthetic**, created by `src/generate_data.py`.

- Label rule: a Webster-inspired proportional split - the road with more demand (`queue + 2 x arrival rate`) gets a larger share of a 60 s splittable cycle on top of a 10 s minimum.
- Extra terms: +5 s if a pedestrian call is active, and a small rain adjustment toward the busier road.
- Gaussian noise (sd 1.5 s) is added so the problem is not perfectly deterministic.
- Peak hours (07-10 and 16-19) have heavier arrivals, night hours (00-05) lighter.

Reference ideas: F. V. Webster, *Traffic Signal Settings*, Road Research Technical Paper No. 39 (1958); Highway Capacity Manual saturation-flow concept.

> If your course provides a real dataset, swap it in. The columns and validator are written so only `generate_data.py` needs replacing.

## 3. Team responsibilities

> Replace the placeholder names with your real team members before submitting.

| Member | Role | Responsibilities |
|--------|------|------------------|
| Member A | Data lead | Dataset, data dictionary, `validate_data.py`, Step 2 notebook |
| Member B | Model lead | ANN training (`train_ann.py`), Step 3 documentation |
| Member C | Evaluation lead | Baseline, `compare_baseline.py`, comparison figure, Step 4 |
| Member D | Product and test lead | Application (Step 5), test plan and report (Step 6) |
| All | Version control | Branches, meaningful commits, push, portal submissions |

## 4. Success criteria

1. Data passes `validate_data.py` with no problems.
2. The ANN beats the fixed-time baseline on **both** validation and test MAE/RMSE.
3. The application rejects invalid input and never outputs a green time outside 10-80 s.

## 5. Risks and limitations

- Labels come from a formula, so a high ANN score proves the pipeline works, not that it would work on a real junction.
- No driver behaviour, turning movements, yellow/all-red time or multi-junction coordination is modelled.
- Real deployment would require validation against field data and traffic-engineering sign-off.

## 6. Step 1 evidence checklist

| Evidence row | File |
|--------------|------|
| Problem + team responsibilities | `docs/STEP-1.md` (this file) |
| Field definitions | `README.md` - Data Dictionary |
| Starter data | `data/sample_input.csv` (20 rows, TRF-005 corrected) |
| Baseline plan | `docs/baseline-pseudocode.md` |
| Data-quality proof | `src/validate_data.py`, logs in `docs/evidence/` |
| Version-control proof | Git history (`git log --oneline --all`) |
| Product-thinking proof | `docs/product-v1-sketch.png` |
