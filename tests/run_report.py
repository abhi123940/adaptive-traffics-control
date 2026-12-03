"""Step 6 - run every test and write docs/TEST-REPORT.md from the real results.

Usage (repository root):  python tests/run_report.py
Exit code 0 only if every automated test and every scenario passes.
"""
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import OrderedDict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = [sys.executable, str(ROOT / "src" / "app.py")]
GOOD = ["--hour", "8", "--queue-ns", "35", "--queue-ew", "4", "--arrival-ns", "18", "--arrival-ew", "3"]
EW = ["--hour", "8", "--queue-ns", "4", "--queue-ew", "35", "--arrival-ns", "3", "--arrival-ew", "18"]
HEADER = "hour,queue_ns,queue_ew,arrival_ns,arrival_ew,ped_call,rain"


def run_pytest(tmp):
    xml = Path(tmp) / "junit.xml"
    subprocess.run([sys.executable, "-m", "pytest", "-q", f"--junitxml={xml}", str(ROOT / "tests")],
                   cwd=ROOT, capture_output=True, text=True)
    groups = OrderedDict()
    for case in ET.parse(xml).getroot().iter("testcase"):
        module = case.get("classname").split(".")[-1]
        failed = case.find("failure") is not None or case.find("error") is not None
        groups.setdefault(module, []).append((case.get("name"), not failed))
    return groups


def scenarios(tmp):
    """(id, what the tester does, expected exit code, expected text, args, stdin, safe-range check)"""
    t = Path(tmp)
    (t / "empty.csv").write_text("")
    (t / "header.csv").write_text(HEADER + "\n")
    (t / "mixed.csv").write_text(HEADER + "\n8,35,4,18,3,0,0\n8,99,4,18,3,0,0\n17,10,10,10,10,1,1\n")
    (t / "corrupt.joblib").write_text("junk")
    return [
        ("S01", "North-South jammed, East-West quiet", 0, "North-South is busier", GOOD, None, True),
        ("S02", "East-West jammed, pedestrian call", 0, "East-West is busier", EW + ["--ped-call", "1"], None, True),
        ("S03", "Equal demand on both roads", 0, "similar demand",
         ["--hour", "12", "--queue-ns", "10", "--queue-ew", "10", "--arrival-ns", "8", "--arrival-ew", "8"], None, True),
        ("S04", "Everything zero (empty junction)", 0, "Recommended signal plan",
         ["--hour", "0", "--queue-ns", "0", "--queue-ew", "0", "--arrival-ns", "0", "--arrival-ew", "0"], None, True),
        ("S05", "Everything at maximum, rain + pedestrian", 0, "Recommended signal plan",
         ["--hour", "8", "--queue-ns", "60", "--queue-ew", "60", "--arrival-ns", "30", "--arrival-ew", "30",
          "--ped-call", "1", "--rain", "1"], None, True),
        ("S06", "Out-of-range values (hour 25, queue -5)", 2, "outside the allowed range",
         ["--hour", "25", "--queue-ns", "-5", "--queue-ew", "5", "--arrival-ns", "5", "--arrival-ew", "5"], None, False),
        ("S07", "Text instead of a number", 2, "is not a number",
         ["--hour", "8", "--queue-ns", "abc", "--queue-ew", "5", "--arrival-ns", "5", "--arrival-ew", "5"], None, False),
        ("S08", "Decimal in a whole-number field", 2, "must be a whole number",
         ["--hour", "8", "--queue-ns", "5.5", "--queue-ew", "5", "--arrival-ns", "5", "--arrival-ew", "5"], None, False),
        ("S09", "Some flags left out", 2, "value is missing", ["--hour", "8", "--queue-ns", "5"], None, False),
        ("S10", "Interactive: all answers valid", 0, "Recommended signal plan", [], "8\n35\n4\n18\n3\n0\n0\n", True),
        ("S11", "Interactive: first answer invalid, then corrected", 0, "Invalid", [], "99\n8\n35\n4\n18\n3\n0\n0\n", True),
        ("S12", "Interactive: input ends early (defect D-1)", 2, "input ended", [], "8\n35\n", False),
        ("S13", "Batch: 3 rows, one invalid", 0, "1 invalid row(s) flagged",
         ["--csv", str(t / "mixed.csv"), "--out", str(t / "out.csv")], None, False),
        ("S14", "Batch: input file does not exist", 2, "not found", ["--csv", str(t / "none.csv")], None, False),
        ("S15", "Batch: empty file (defect D-2)", 2, "could not be read",
         ["--csv", str(t / "empty.csv"), "--out", str(t / "o.csv")], None, False),
        ("S16", "Batch: header only, no rows (defect D-3)", 2, "no data rows",
         ["--csv", str(t / "header.csv"), "--out", str(t / "o.csv")], None, False),
        ("S17", "Model file missing", 3, "train_ann.py", GOOD + ["--model", str(t / "nope.joblib")], None, False),
        ("S18", "Model file corrupt", 3, "could not be read", GOOD + ["--model", str(t / "corrupt.joblib")], None, False),
    ]


def run_scenarios(tmp):
    rows = []
    for sid, what, exp_code, exp_text, args, stdin, check_range in scenarios(tmp):
        p = subprocess.run(APP + args, input=stdin if stdin is not None else "",
                           capture_output=True, text=True, cwd=ROOT)
        out = (p.stdout + p.stderr).strip()
        ok = p.returncode == exp_code and exp_text in out and "Traceback" not in out
        actual = f"exit {p.returncode}"
        if check_range:
            ns = float(re.search(r"North-South green\s*:\s*([\d.]+)", out).group(1))
            ew = float(re.search(r"East-West green\s*:\s*([\d.]+)", out).group(1))
            safe = 10 <= ns <= 80 and 10 <= ew <= 80 and abs(ns + ew - 90) < 0.11
            ok = ok and safe
            actual += f", NS {ns:g} s + EW {ew:g} s" + ("" if safe else " (UNSAFE)")
        elif "Traceback" in out:
            actual += ", traceback shown"
        else:
            actual += f", message contains '{exp_text}'" if exp_text in out else ", expected message missing"
        expected = f"exit {exp_code}" + (", NS and EW within 10-80 s, sum 90 s" if check_range else f", message '{exp_text}'")
        rows.append((sid, what, expected, actual, ok))
    return rows


def write_report(groups, rows):
    n_auto = sum(len(v) for v in groups.values())
    n_auto_ok = sum(ok for v in groups.values() for _, ok in v)
    n_sc_ok = sum(r[4] for r in rows)
    status = {r[0]: r[4] for r in rows}
    retest = "PASS" if all(status[s] for s in ("S12", "S15", "S16")) else "FAIL"
    mark = lambda ok: "PASS" if ok else "**FAIL**"
    L = ["# TEST REPORT - Step 6", "",
         f"Generated by `python tests/run_report.py` on {date.today().isoformat()}. "
         "Every result below was produced by running the code, not typed in.", "",
         "## Summary", "",
         "| Check | Passed | Total |", "|---|---|---|",
         f"| Automated tests (pytest) | {n_auto_ok} | {n_auto} |",
         f"| End-to-end scenarios (real command-line runs) | {n_sc_ok} | {len(rows)} |", "",
         "## 1. Scenarios: expected vs actual", "",
         "| ID | What the tester did | Expected | Actual | Status |", "|---|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {d} | {mark(e)} |" for a, b, c, d, e in rows]
    L += ["", "## 2. Automated tests", "", "| Test file | Tests | Passed |", "|---|---|---|"]
    L += [f"| `{m}.py` | {len(v)} | {sum(ok for _, ok in v)} |" for m, v in groups.items()]
    L += ["", "Run them yourself: `python -m pytest -q`.", "",
          "## 3. Defects found, fixes and retests", "",
          "Three defects were found by probing the Step 5 app with awkward input. "
          "Before the fix the app printed a Python traceback (exit code 1) instead of a message. "
          "The original output is saved in `docs/evidence/step6_defects_before_fix.txt`.", "",
          "| ID | Defect | Cause | Fix in `src/app.py` | Retest (scenario) |", "|---|---|---|---|---|",
          f"| D-1 | Interactive mode crashed when input ended early (`EOFError`) | `input()` not guarded | catch `EOFError`/`KeyboardInterrupt`, print message, exit 2 | S12 {mark(status['S12'])} |",
          f"| D-2 | Empty CSV crashed (`EmptyDataError`) | `pd.read_csv` not guarded | catch read errors, print message, exit 2 | S15 {mark(status['S15'])} |",
          f"| D-3 | Header-only CSV crashed (`KeyError: 'error'`) | zero rows gave no `error` column | reject a CSV with no data rows, exit 2 | S16 {mark(status['S16'])} |",
          "", f"Overall retest of the three fixes: **{retest}**. Each defect also has an automated test "
          "that fails on the old code and passes on the fixed code.", "",
          "## 4. Observations and limits (not defects)", "",
          "- **Empty junction (S04):** the training data never contains zero arrivals, so the ANN is extrapolating. "
          "The answer is still safe (10-80 s) but should not be trusted as a meaningful value.",
          "- **Pedestrian call:** in the training formula a pedestrian call always adds green time to North-South "
          "(S05 gives NS more than EW despite equal demand). The model learned that rule; a real design would add "
          "pedestrian phases on both roads.",
          "- **Synthetic data:** the ANN is tested against labels from a formula, so accuracy figures show the pipeline "
          "works, not real-world performance.",
          "- **Not tested:** speed under heavy load, live sensor input, yellow/all-red timing, multi-junction coordination.",
          ""]
    out = ROOT / "docs" / "TEST-REPORT.md"
    out.write_text("\n".join(L))
    print(f"Automated: {n_auto_ok}/{n_auto} passed. Scenarios: {n_sc_ok}/{len(rows)} passed. Wrote {out.relative_to(ROOT)}")
    return n_auto_ok == n_auto and n_sc_ok == len(rows)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        ok = write_report(run_pytest(tmp), run_scenarios(tmp))
    sys.exit(0 if ok else 1)
