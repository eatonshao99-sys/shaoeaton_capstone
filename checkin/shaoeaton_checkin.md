# Capstone Check-in — Eaton Shao

FA550 · 6 December 2026 · **Track: Data Story** · Proposal: due 11 November, submitted late on 1 December

## Section 1: What exists

Repository (public): https://github.com/eatonshao99-sys/shaoeaton_capstone. I set the project
up on 1 December; before that the capstone had no folder, and the reused A3–A5 pieces and the
ACS file sat in older folders.

**Working.**

1. **The base data.** The A3 pipeline output loads and reproduces A5's numbers exactly (28,001
   ZCTAs, 441 cells, slopes −0.478 and −0.008). Evidence: `scripts/checks/verify_stage5.py`.
2. **The ACS pull.** `scripts/01_get_acs.R` pulls B08301 for every ZCTA and matches my existing
   file cell for cell:
   ```
   Pulled 33772 ZCTAs x 42 variables (ACS 2020-2024 5-year, B08301)
   Matches the existing data/acs2024_b08301_zcta.csv in every cell. File left as it was.
   ```
3. **The join.** Every join figure in the proposal reproduces: 27,999 of 28,001 ZCTAs match,
   27,712 have a usable walk share, 3,128 have a walk-count CV ≤ 0.30. Evidence:
   `scripts/checks/verify_acs.py`, and 3,128 recomputed in R.
4. **The falsification test.** `scripts/02_falsification_test.R` runs end to end, rebuilding the
   transit-free index (check against the pipeline: difference 0). An independent Python run
   (`scripts/checks/ftest.py`) gives the same counts and estimates. R output:
   ```
   [all usable ZCTAs, regions with 20+] regions: 437, ZCTAs: 23912
     combined within-region r, walk share, by ZCTA count: +0.284  95% +0.258 to +0.307
     combined within-region r, inactivity (same ZCTAs): -0.086
     regions with 100+ ZCTAs: 40 | positive: 39 (commuter-weighted: 38)
     Proposal test: interval excludes zero: TRUE | positive in 30+ of the 40: TRUE
   ```
5. **Chart 2, the headline.** One dot per region, both within-region links, near-default styling,
   drawn from item 4's output. Evidence: below, `chart_code/chart2_headline.py`.
6. **A copy that runs from a clean clone.** On 6 December I cloned the repository to a new
   folder and ran every step in the README: the R test, chart 2 and both Python checks give
   output identical to the originals. The test found one gap, a fresh Python without pandas,
   now covered by `requirements.txt`. Evidence: the README's clean-clone notes.

7. **The density check, in R.** `scripts/03_robustness.R` gives density held constant +0.142
   (95% +0.124 to +0.159), matching the Python check. It also gives each large region its own
   interval: 35 of 40 clear zero. Evidence: `output/density_check.csv`, `output/large_regions_ci.csv`.
8. **Chart 3 and the density chart.** Both drawn from item 7's R output with
   `chart_code/chart3_large_regions.py` and `chart_code/chart_density.py`. Evidence: below.

![Chart 2: the headline](../charts/chart2_headline.png){width=72%}

![Chart 3: the 40 large regions](../charts/chart3_large_regions.png){width=58%}

![The density chart](../charts/chart_density.png){width=85%}

**Started and not working.**

9. **The New York check.** Python only (`scripts/checks/density_nyc.py`), not yet in R.
10. **Chart 1.** Not started; A5's chart code is copied in but not pointed at walk share.
11. **The essay and the scrolling page.** None of the 2,000 words exist; the page does not exist.

## Section 2: What changed since the proposal

**The test came back, and the claim survives.** *Was:* I would be wrong if the combined
within-region rank correlation between walkability and walk share had a 95% interval including
zero, or were positive in fewer than 30 of the 40 regions with 100+ ZCTAs. *Now:* +0.284
(+0.258 to +0.307), positive in 39 of 40. By the test I set in the proposal, the claim holds. On the
same ZCTAs the A5 link with inactivity is −0.086, and that contrast is what the essay is about.
*What forced it:* running the test.

**Still falsifiable, and tested once more.** The obvious threat is density: walkability and
density correlate at +0.78 nationally. My new line was that the claim fails if the
within-region link drops below +0.10 with density held constant. In R it is **+0.142**
(+0.124 to +0.159), positive in 37 of 40 large regions. The claim survives that too, but at
half strength: about half the raw link is shared with density, and the essay will say so.

**New York goes the other way, and my first explanation was wrong.** The cell covering New York
City and northern New Jersey (309 ZCTAs) has a link of −0.37. I guessed that walking to transit
is recorded as transit. The data says no: walkability is also negatively linked to transit share
(−0.31) and to walk-plus-transit share (−0.35) there. What I found instead is that the index
runs out of range in New York: its spread is half the national spread, and 45% of New York
ZCTAs sit near its top. This is my reading, not a tested result, and it goes in the essay as a
limit of the measure.

**Regions.** *Was:* 441. *Now:* 437, because a region now needs 20 ZCTAs with a usable walk
share. *What forced it:* the walk-share data. The test also exposed a mismatch already in the
proposal: the 441 are A5's 1 × 1 degree grid cells, but my question calls them "metro-sized."
I am keeping the grid and will test whether cutting cities in two matters by rerunning on a grid
shifted half a degree.

**Smaller changes.**

- The script that pulled the ACS file (`count_b08301.R`) ran on 1 December, the evening I wrote
  the late proposal, and its figures went straight into it. The script was then lost; I rewrote
  it as `01_get_acs.R`, which reproduces the file exactly.
- Three proposal figures were over all 33,640 ACS ZCTAs, not my analysis set: median walk share
  1.24% (1.33% on the analysis set), ZCTAs with no walkers 9,758 (6,538), median work from home
  9.71% (9.90%). The proposal's +0.29 uses the full index; the transit-free one gives +0.284.
- The proposal had not counted regions keeping 20 reliable ZCTAs. It is 27, above my "about 20,"
  so the reliability check runs: +0.234 (+0.051 to +0.398) on 1,230 mostly urban ZCTAs.

**Scope.** *Was:* five charts (1 the national pattern, 2 the headline, 3 the 40 large regions,
4 a map of reliable ZCTAs, 5 a "find your metro" lookup), plus repairing Pennsylvania. *Now:*
the lookup and the Pennsylvania repair are cut, the map is the next cut, chart 3 became a
forest plot with each region's own interval, and a density chart was added. *What forced it:*
the late start, which left about two weeks for everything, and the density check, which the
essay now has to show rather than mention.

**Tool.** Unchanged: the proposal reused the A3 pipeline and `slope_check.R` (R) and A5's chart
code (Python), and that is what I used. One addition: Git and a GitHub repository, added so that
someone other than me can run the project.

**Unchanged:** track, audience, the form itself (about 2,000 words on one scrolling page), the
three sources.

## Section 3: What is at risk

**Must-have.**

- The essay, about 2,000 words
- One chart carrying the limits
- The New York and shifted-grid checks in R, so every number in the essay is mine
- The limits on the page: density, New York, 2019 index against 2020–2024 commuting, the urban
  lean of reliable ZCTAs, walkers to transit counted as transit elsewhere

**Nice-to-have.**

- Chart 1, the national pattern, which one sentence can carry if it has to; first to drop
- A clean-clone run on a lab machine. The repository is public and already runs from a clean
  clone on my laptop; another machine would rule out anything installed only there
- Chart 4, the map of reliable ZCTAs
- Styling beyond defaults

**Least confident: the writing.** None of it exists, and on this track the writing is the work.
*Fallback:* 1,200 words and the four charts that exist or nearly do (2, 3, density and the
limits chart), dropping chart 1 and keeping the test result, the contrast with inactivity, the
density check and the limits.

**The cut list, revisited.** Both items are cut. The "find your metro" lookup was a whole chart
and a searchable table. The Pennsylvania repair was up to two days; Pennsylvania stays a stated
limit, as in A5. The list was right, and the next cuts if I need them are chart 4, then chart 1.

## Section 4: The log

The capstone log is `amr_log.csv` in the repository: nine entries (60–68), 1 to 6 December,
continuing the numbering of my A1–A5 log, which ends at 59. Six are Accept, two Modify, one
Reject. They were not kept as I went: I wrote them up on 6 December from that week's work, which
is recent enough to record rather than reconstruct. There are no entries before 1 December because
there was no capstone work before then: the proposal was due on 11 November and I submitted it
late, on 1 December, so the proposal, the data pull and everything in this check-in date from
1 to 6 December. The proposal's own work that evening was not logged apart from entry 60, and I
have not filled that in. From here the log is kept as I work.
