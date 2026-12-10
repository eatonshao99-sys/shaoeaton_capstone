# What a walkability score can and can't see

Eaton Shao · FA550 Capstone · Data Story track

**Read the story:** https://eatonshao99-sys.github.io/shaoeaton_capstone/
(a single scrolling page; no account needed)

## The idea

Walkability scores are often used as a stand-in for how active people are. This project asks
whether that holds up. The direct question: **within the same region, do neighborhoods that score
as more walkable have more people walking to work?** And does that link survive once population
density is held constant?

## Main finding

Yes, at about half strength once density is accounted for.

- Inside regions, more walkable neighborhoods have more people walking to work:
  **+0.28** (rank correlation, 95% interval +0.26 to +0.31), positive in **39 of the 40** largest regions.
- Holding density constant halves the link to **+0.14** (+0.12 to +0.16). It still clears the +0.10
  bar set at the check-in.
- The result barely changes when the region boundaries are moved (+0.28).
- The CDC's inactivity estimate barely moves with walkability (−0.09), but it cannot test the idea:
  it is modelled from who lives in a place and counts only leisure-time activity.
- **New York** is the one large exception (−0.37). Two explanations were tested and both failed;
  it remains unexplained.

## The data

| Source | What it provides | Coverage |
|---|---|---|
| EPA Smart Location Database v3 (2019) | Walkability index, with its transit component removed; population density | 220,740 block groups, averaged to ZIP code areas (ZCTAs) |
| ACS 2020–2024 five-year, table B08301 | Share of commuters who walk to work | 33,772 ZCTAs |
| CDC PLACES 2025 | Modelled share of adults with no leisure-time physical activity | ZCTAs in all states except Pennsylvania and most of Kentucky |

Joined on ZCTA: 27,712 neighborhoods with usable data, grouped into 437 regions.

## Method

1. Each neighborhood is placed in a 1 × 1 degree grid square ("region"); regions with fewer than
   20 neighborhoods are dropped.
2. Inside each region, walkability is compared with walk-to-work share using a rank (Spearman)
   correlation, so neighborhoods are only compared with their neighbors.
3. Regions are combined into one national figure, weighted by number of neighborhoods, with
   intervals from 2,000 resamples of whole regions.
4. Robustness checks: density held constant (rank partial correlation), grid shifted half a degree,
   precise neighborhoods only, commuter weighting, walk-plus-transit share, and New York tested on its own.

The pass/fail test was set in the proposal before the within-region analysis was run: the claim
fails if the interval includes zero or fewer than 30 of the 40 largest regions are positive.

## Limitations

- **Not a health or causal finding.** The inactivity measure cannot see the built environment, and
  people who like walking may choose walkable places.
- **Different years.** The walkability index describes 2019; commuting data cover 2020–2024,
  including the pandemic, when about one worker in ten worked from home.
- **Two states missing.** Pennsylvania and most of Kentucky have no CDC inactivity estimates and
  drop out of every test.
- **Grid squares, not metro areas.** Moving the boundaries barely changes the result, but the
  regions are not real metropolitan areas.
- **New York is unexplained.**
- **Walkers to transit count as transit** in the census data (one mode per worker).

## Reproduce it

You need R (4.5; package `jsonlite`) and Python 3 (`python -m pip install -r requirements.txt`).
Start R in this folder (in RStudio, open it as a project), then:

```r
source("scripts/02_falsification_test.R")   # main test
source("scripts/03_robustness.R")           # per-region intervals, density check
source("scripts/04_shifted_grid.R")         # boundaries moved half a degree
source("scripts/05_new_york.R")             # New York checks, walk-plus-transit
source("scripts/06_join.R")                 # data join figures
```

Then rebuild the page with `python story/build.py`. Each script's header lists the numbers it
should print. Every number can also be reproduced without R. Expected outputs, chart commands,
file origins and the clean-clone test are in **[REPRODUCE.md](REPRODUCE.md)**.

## What's in the repository

| Folder | Contents |
|---|---|
| `docs/` | The published page (served by GitHub Pages) |
| `story/` | The essay source (`story.md`) and the page build |
| `scripts/` | The R analysis (01–06) and independent Python checks (`checks/`) |
| `chart_code/`, `charts/` | Chart scripts and the charts they draw |
| `output/` | Results written by the R scripts |
| `data/`, `pipeline/output/` | Input data (ACS file, crosswalk, prepared walkability and PLACES files) |
| `documentation/` | The project documentation |
| `amr_log.csv` | Record of every AI-assisted decision and why |
