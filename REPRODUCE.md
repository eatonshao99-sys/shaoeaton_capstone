# Reproducing the analysis

Three commands reproduce everything. Each one checks its own results and tells you if anything
is off.

## Before you start (once)

1. Install **R** (version 4.5 or later) and, in R, run `install.packages("jsonlite")`.
2. Install **Python 3**, then in a terminal in this folder run:
   `python -m pip install -r requirements.txt`
3. Download this repository (green **Code** button, then **Download ZIP**, or clone it) and unzip it.

## Run it

**1. The analysis, in R.** Open RStudio, choose *File → New Project → Existing Directory*, and pick
this folder. Then in the console:

```r
source("run_all.R")
```

This takes a few minutes. It runs every analysis script in order and ends with a table of nine
headline numbers. You should see **"All 9 checks passed."**

**2. The charts and the page, in a terminal in this folder:**

```
python make_page.py
```

This redraws the four charts and rebuilds `docs/index.html`. Open that file in a browser to see the story.

**3. Optional: check every number without R.**

```
python scripts/checks/run_all_checks.py
```

This is an independent Python version of the whole analysis, so it takes about a minute. You
should see **"All 6 Python checks passed."**

## If something goes wrong

| What you see | What to do |
|---|---|
| `cannot open file 'scripts/...': No such file or directory` | R is not in this folder. Open the folder as an RStudio project, or run `setwd()` with the folder's path. |
| `No module named pandas` (or `scipy`, `matplotlib`, `markdown`) | Run `python -m pip install -r requirements.txt`. |
| `Missing R output` from `make_page.py` | Run `source("run_all.R")` in R first. |
| A **FAIL** row | Check that the files in `data/` and `pipeline/output/` are complete (`stage2_sld_clean.rds` is about 100 MB). The detail below lists what each step should print. |
| The live page shows an old version | Run `python make_page.py`, then commit and push `docs/`. |

Re-downloading the census file is optional and needs a free Census API key; see
`scripts/01_get_acs.R`. The prepared walkability and CDC files in `pipeline/output/` come from my
A3 pipeline and are included, because the raw downloads are about 1.5 GB.

## Reference

Click a section to open it.

<details>
<summary><strong>Steps, with expected output</strong></summary>

1. **Software.** R (tested on 4.5) with the `jsonlite` package; `data.table` is optional and
   only speeds up reading. Python 3 with `pandas`, `numpy`, `scipy` and `matplotlib`:
   `python -m pip install -r requirements.txt` (the clean-clone test found them missing on a
   fresh Python, so install them first).
2. **Open R in this folder** (or `setwd()` to it). Every script uses paths relative to here.
3. **ACS data (optional).** `data/acs2024_b08301_zcta.csv` is included. To re-pull it, put
   `CENSUS_API_KEY=your_key` in your `.Renviron` (never commit it), restart R, and run
   `source("scripts/01_get_acs.R")`. It compares with the included file and never overwrites it.
4. **The test.** `source("scripts/02_falsification_test.R")`. Expected: 437 regions, combined
   within-region r +0.284, 39 of 40 large regions positive. Writes `output/`.
5. **Chart 2.** `python chart_code/chart2_headline.py output/regions_walkshare.csv charts/chart2_headline.png`
5b. **Robustness.** `source("scripts/03_robustness.R")`: each large region's own interval, and the
   density check in R. Expected: 39 of 40 positive, 35 with intervals clear of zero (R run, 6 Dec;
   36 in the Python reference, as three regions sit within 0.01 of zero); density held constant
   +0.142 (95% +0.124 to +0.159). Writes `output/large_regions_ci.csv` and `output/density_check.csv`. Then:
   `python chart_code/chart3_large_regions.py output/large_regions_ci.csv charts/chart3_large_regions.png`
   `python chart_code/chart_density.py output/density_check.csv charts/chart_density.png`
5c. **The check-in's must-haves, in R.** `source("scripts/04_shifted_grid.R")` (regions moved half a
   degree; confirmed in R 7 Dec: 424 regions, +0.279, 36 of 37 large positive, density held
   +0.141) and `source("scripts/05_new_york.R")` (New York cell links, a test of the "index runs out
   of range" reading, and walk-plus-transit nationally: +0.328, 39 of 40). `source("scripts/06_join.R")` reproduces the ACS join figures below in R. Each
   script's header lists the figures it should print. Writes `output/shifted_grid.csv`,
   `regions_shifted.csv`, `new_york.csv`, `top_band_regions.csv`, `walk_transit_national.csv` and `new_york_parts.csv`. Then:
   `python chart_code/chart_limits.py output charts/chart_limits.png`
5d. **The page.** `python story/build.py` turns `story/story.md` and the charts into `docs/index.html`,
   which GitHub Pages serves (Settings -> Pages -> main, /docs). Rebuild and commit after every edit.
6. **Independent checks (optional).** `scripts/checks/`, Python; usage at the top of each file. To
   reproduce every number without R, see "Python route" below.

Start R in this folder (in RStudio, open the folder as a project), or `setwd()` to wherever you
cloned it. Every script uses paths relative to this folder.

**Clean-clone test, 6 Dec 2026:** cloned https://github.com/eatonshao99-sys/shaoeaton_capstone
to a new folder (`Desktop/capstone_test`), restarted R, ran `02_falsification_test.R`: 437 regions,
+0.284 (95% +0.258 to +0.307), 39 of 40 large regions positive. Identical to the original run.
Then, after installing `requirements.txt` (a fresh Python lacked pandas), `chart2_headline.py`
redrew chart 2 from the clone's output: 437 regions, inactivity -0.086, walk share +0.284.
The Python checks also reproduce from the clone (pandas 3.1.2): `walk_notr.py` (NATWALKIND
rebuild max difference 7e-15, 28,001 ZCTAs) and `density_nyc.py` (density held constant
+0.142, 95% +0.123 to +0.160, 37 of 40; New York cell -0.367; index spread 0.50, 45% near top).
Every step in "How to reproduce" except the optional ACS re-pull has now run from a clean clone.

`pipeline/output/stage2_sld_clean.rds` and `stage5_final.rds` are outputs of the A3 pipeline
(EPA Smart Location Database v3 + CDC PLACES 2025 + Census 2020 crosswalk), rerun in A4 with
byte-identical results. They are included rather than rebuilt here, because the raw inputs
are about 1.5 GB.

</details>

<details>
<summary><strong>Python route (no R needed)</strong></summary>

Every number in the essay can be reproduced without R. R is the official run (steps 4-5c above);
these Python scripts are an independent second implementation, and they agree with it: same
counts and point estimates, intervals within the third decimal (different random resamples).
Tested from scratch on 9 Dec 2026: the Python ZCTA table matches R's `output/walkshare_zcta.csv`
on all 27,712 rows (largest difference about 1e-13).

Install once with `python -m pip install -r requirements.txt`, then run from the capstone folder,
in this order. Steps 1-2 write `walk_notr_py.csv`, `walkshare_zcta_py.csv` and `regions_py.csv`
into the folder you run from; they are scratch files and are not committed.

| Step | Command | Reproduces | Should print |
|---|---|---|---|
| 1 | `python scripts/checks/walk_notr.py chart_code pipeline/output/stage2_sld_clean.rds data/zcta_blkgrp_pieces.txt pipeline/output/stage5_final.rds` | the transit-free index (`WALK_NOTR`); R: `02` | NATWALKIND rebuild max difference ~7e-15; 28,001 ZCTAs |
| 2 | `python scripts/checks/ftest.py chart_code pipeline/output/stage5_final.rds data/acs2024_b08301_zcta.csv walk_notr_py.csv` | the falsification test and reliable-only check; R: `02` | 437 regions, +0.284; commuter-weighted +0.289; 39 of 40 positive; reliable only 27 regions, 1,230 ZCTAs |
| 3 | `python scripts/checks/density_nyc.py chart_code pipeline/output/stage5_final.rds data/acs2024_b08301_zcta.csv walk_notr_py.csv` | density held constant and the New York links; R: `03`, `05` | density held +0.142; New York -0.367, transit -0.309 |
| 4 | `python scripts/checks/shifted_grid.py walkshare_zcta_py.csv` | the shifted grid; R: `04` | 424 regions, +0.279, 36 of 37 positive, density held +0.141 |
| 5 | `python scripts/checks/new_york_ceiling.py walkshare_zcta_py.csv` | the "index runs out of range" test; R: `05` | New York below the top band -0.293; 19 of 20 other regions positive in the band |
| 6 | `python scripts/checks/verify_acs.py chart_code pipeline/output/stage5_final.rds data/acs2024_b08301_zcta.csv` | the ACS join figures; R: `06` | 27,999 of 28,001 matched; 27,712 usable; +0.290 |

What the Python route does not cover:

- **The ACS download.** `scripts/01_get_acs.R` is R only. The downloaded file is included in `data/`,
  so neither route needs to re-pull it.
- **Reading `.rds` files.** Python reads the two stage files through `chart_code/read_rds.py`, a
  hand-written reader from A5, not a published package. Step 1's 7e-15 match against R's stored
  NATWALKIND is the check that the reader works.
- **Rebuilding the stage files.** `stage2_sld_clean.rds` and `stage5_final.rds` come from the A3
  pipeline (see "Where each file came from"); neither route rebuilds them from the raw EPA and CDC files.
- **The charts** read the R outputs committed in `output/`, not the Python scratch files.

</details>

<details>
<summary><strong>Where each file came from</strong></summary>

| File | Copied from | Why |
|---|---|---|
| `pipeline/output/stage5_final.rds` | `Documents/a3/pipeline/pipeline/output/` | ZCTA walkability (NATWALKIND, D1B, TOTPOP) + PLACES LPA |
| `pipeline/output/stage2_sld_clean.rds` | same | block-group SLD, needed to rebuild the transit-free index |
| `data/zcta_blkgrp_pieces.txt` | `Documents/a3/pipeline/data/` | 2020 crosswalk pieces (stage 4 input) |
| `pipeline/00_config.R`, `utils.R`, `04_resolve_key.R` | `Documents/shaoeaton_A4/pipeline/` | needed by `read_crosswalk()` |
| `scripts/slope_check.R` | `Documents/shaoeaton_A5/` | within-region resampling, to adapt for walk share |
| `scripts/from_A4/a3_decision_checks.R` | `Documents/shaoeaton_A4/pipeline/analysis/` | where the transit-free index (`WALK_NOTR`) is computed (line 24); not saved anywhere as data |
| `chart_code/*` | `Documents/shaoeaton_A5/chart_code/` | A5 chart code and `.rds` reader |

Check on copy (1 Dec): `stage5_final.rds` reproduces `slope_check_output.txt`:
28,001 analysis ZCTAs, 441 cells with 20+ ZCTAs (24,205 ZCTAs), national slope -0.478,
within-cell slope -0.008. Copied from `a3`, not `a3_rerun_fixed` (A4 Finding 0: byte-identical).

| `data/acs2024_b08301_zcta.csv` | `Documents/` (top level) | ACS 2020-2024 B08301, 33,772 ZCTAs, all 21 lines with MOEs |
| `scripts/checks/verify_stage5.py`, `verify_acs.py` | new | check the copied data (Python; uses `chart_code/read_rds.py`) |

</details>

<details>
<summary><strong>ACS join check (1 Dec, `scripts/checks/verify_acs.py`)</strong></summary>

Walk share = `_019E / (_001E - _021E)`; walk-count CV = `(_019M / 1.645) / _019E`.
Every join figure in the proposal reproduces:

| Figure | Proposal | Reproduced | Base |
|---|---|---|---|
| ACS ZCTAs / in 50 states + DC | 33,772 / 33,640 | 33,772 / 33,640 | ACS file |
| Analysis ZCTAs matched | 27,999 of 28,001 | 27,999 | analysis set |
| Usable walk share | 27,712 | 27,712 | analysis set |
| Spearman, NATWALKIND vs walk share | +0.29 | +0.290 | analysis set |
| Walk-count CV <= 0.30 | 3,128 | 3,128 | analysis set |
| Median walk share | 1.24% | 1.24% | **33,640 ACS ZCTAs** (1.33% on the analysis set) |
| ZCTAs with no walkers | 9,758 | 9,758 | **33,640 ACS ZCTAs** (6,538 on the analysis set) |
| Median work from home | 9.71% | 9.71% | **33,640 ACS ZCTAs** (9.90% on the analysis set) |

The +0.29 uses the full NATWALKIND, not the transit-free index the proposal says it uses.

</details>

<details>
<summary><strong>Falsification test (`scripts/02_falsification_test.R`, run in R 1 Dec, 21:26)</strong></summary>

Official result is the R run below. An independent Python run (`scripts/checks/walk_notr.py` +
`ftest.py`) gives identical counts and point estimates; intervals differ only through the random
resamples (Python: +0.258 to +0.306, and +0.036 to +0.395 reliable-only). R replication check:
re-aggregated NATWALKIND matches the pipeline exactly (max difference 0).

| | All usable ZCTAs | Reliable only (CV <= 0.30) |
|---|---|---|
| Regions (1x1 degree cells, 20+ ZCTAs) / ZCTAs | 437 / 23,912 | 27 / 1,230 |
| Combined within-region r, walkability (no transit) vs walk share | +0.284 (95% +0.258 to +0.307) | +0.234 (+0.051 to +0.398) |
| Commuter-weighted | +0.289 (+0.226 to +0.337) | +0.240 (+0.055 to +0.431) |
| Same ZCTAs, walkability vs inactivity (the A5 link) | -0.086 | -0.178 |
| Regions with 100+ ZCTAs, positive | 39 of 40 (38 weighted) | n/a (1 region) |

By the proposal's test the claim survives: the interval excludes zero and 39 of 40 large
regions are positive (threshold 30).

Chart 2 (`chart_code/chart2_headline.py` -> `charts/chart2_headline.png`) is drawn from the R
run's `output/regions_walkshare.csv`. The largest negative region is cell 40 -74 (New York City /
Long Island and lower Westchester, 309 ZCTAs), walk-share r -0.37; `05_new_york.R` tests and rules out two explanations.

Check-in: `checkin/shaoeaton_checkin.md`.

</details>

<details>
<summary><strong>The lost download script</strong></summary>

`count_b08301.R`, the script that first pulled the ACS file (run from `a3_rerun_fixed` per its
`.Rhistory`), was not saved. It was replaced by `scripts/01_get_acs.R`. Run 1 Dec, 21:19: "Pulled
33772 ZCTAs x 42 variables (ACS 2020-2024 5-year, B08301) / Matches the existing
data/acs2024_b08301_zcta.csv in every cell." The download step reproduces; 3,128 reliable ZCTAs
were also confirmed in R the same evening.

</details>
