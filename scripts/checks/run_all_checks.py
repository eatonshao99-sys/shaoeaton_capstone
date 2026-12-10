"""run_all_checks.py -- reproduces every headline number with Python only (no R), in one command.

From the capstone folder:
    python scripts/checks/run_all_checks.py
Runs the six independent checks in order inside a temporary folder (nothing is written to the
repository), and looks for the expected figures in each one's output. Takes about a minute.
Needs the packages in requirements.txt.
"""
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
C = ROOT / "scripts" / "checks"
RDS5, RDS2 = str(ROOT / "pipeline/output/stage5_final.rds"), str(ROOT / "pipeline/output/stage2_sld_clean.rds")
ACS, XW, CC = str(ROOT / "data/acs2024_b08301_zcta.csv"), str(ROOT / "data/zcta_blkgrp_pieces.txt"), str(ROOT / "chart_code")

STEPS = [  # label, script and arguments, figures that must appear in its output
    ("transit-free walkability index", ["walk_notr.py", CC, RDS2, XW, RDS5], ["WALK_NOTR: n 28001"]),
    ("main test and reliability check", ["ftest.py", CC, RDS5, ACS, "walk_notr_py.csv"],
     ["regions: 437", "+0.284", "+0.289", "positive (unweighted): 39", "ZCTAs: 1230"]),
    ("density and New York", ["density_nyc.py", CC, RDS5, ACS, "walk_notr_py.csv"],
     ["+0.142", "-0.367", "-0.309", "+0.328"]),
    ("shifted grid", ["shifted_grid.py", "walkshare_zcta_py.csv"],
     ["regions: 424", "+0.279", "positive 36", "+0.141"]),
    ("New York top-of-scale test", ["new_york_ceiling.py", "walkshare_zcta_py.csv"],
     ["-0.293", "positive in 19"]),
    ("ACS join", ["verify_acs.py", CC, RDS5, ACS], ["matched: 27999", "usable walk share: 27712", "+0.290"]),
]

fails = 0
with tempfile.TemporaryDirectory() as tmp:
    for i, (label, cmd, expect) in enumerate(STEPS, 1):
        done = subprocess.run([sys.executable, str(C / cmd[0]), *cmd[1:]], cwd=tmp, capture_output=True, text=True)
        missing = [e for e in expect if e not in done.stdout]
        ok = done.returncode == 0 and not missing
        fails += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  [{i}/{len(STEPS)}] {label}")
        if not ok:
            print("        " + (f"did not print: {', '.join(missing)}" if done.returncode == 0
                               else (done.stderr.strip().splitlines() or ["error"])[-1]))
print(f"\nAll {len(STEPS)} Python checks passed: every headline number reproduces without R." if not fails
      else f"\n{fails} of {len(STEPS)} checks failed. See REPRODUCE.md, 'If something goes wrong'.")
sys.exit(1 if fails else 0)
