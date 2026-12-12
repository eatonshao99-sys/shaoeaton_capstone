"""make_page.py -- redraws the four charts from output/ and rebuilds the page in docs/.

Run from the capstone folder, after run_all.R:
    python make_page.py
Needs the packages in requirements.txt (python -m pip install -r requirements.txt).
Then commit and push docs/ so GitHub Pages shows the new version.
"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
STEPS = [
    ("chart 2, the headline", ["chart_code/chart2_headline.py", "output/regions_walkshare.csv", "charts/chart2_headline.png"]),
    ("chart 3, the 40 large regions", ["chart_code/chart3_large_regions.py", "output/large_regions_ci.csv", "charts/chart3_large_regions.png"]),
    ("chart 3, compact (shown on the page)", ["chart_code/chart3_large_regions.py", "output/large_regions_ci.csv", "charts/chart3_compact.png", "--compact"]),
    ("the density chart", ["chart_code/chart_density.py", "output/density_check.csv", "charts/chart_density.png"]),
    ("the limits chart", ["chart_code/chart_limits.py", "output", "charts/chart_limits.png"]),
    ("the page", ["story/build.py"]),
]

missing = [f for f in ["output/regions_walkshare.csv", "output/large_regions_ci.csv", "output/density_check.csv",
                       "output/shifted_grid.csv"] if not (ROOT / f).exists()]
if missing:
    sys.exit("Missing R output: " + ", ".join(missing) + ". Run source(\"run_all.R\") in R first.")

for i, (label, cmd) in enumerate(STEPS, 1):
    print(f"[{i}/{len(STEPS)}] {label}")
    done = subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True)
    if done.returncode != 0:
        print(done.stdout + done.stderr)
        sys.exit(f"Stopped: {label} failed (see the message above).")
    print("      " + (done.stdout.strip().splitlines() or ["ok"])[-1])

print("\nDone. Open docs/index.html to check it, then commit and push docs/ (GitHub Desktop: Commit to main, Push origin).")
