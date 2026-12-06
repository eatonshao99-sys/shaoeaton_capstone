# Capstone Check-in — Eaton Shao

FA550 · 2 December 2026 · **Track: Data Story** · Proposal: 11 November

> DRAFT. Items marked **[DECIDE]** need my call before submitting. Delete this box.

## Section 1: What exists

Everything below is in `Documents/shaoeaton_capstone/`, which I set up on 1 December. Before
that, the capstone had no folder of its own: the reused A3–A5 pieces and the ACS file were
spread across older folders.

**Working.**

1. **The base data.** The A3 pipeline output (`stage5_final.rds`) loads and reproduces A5's
   numbers exactly: 28,001 analysis ZCTAs, 441 cells, slopes −0.478 and −0.008. Evidence:
   `scripts/checks/verify_stage5.py`, README.
2. **The ACS pull.** `scripts/01_get_acs.R` pulls B08301 for all ZCTAs from the Census API and
   matches my existing file in every cell. Evidence, the run on 1 December:
   ```
   Pulled 33772 ZCTAs x 42 variables (ACS 2020-2024 5-year, B08301)
   Matches the existing data/acs2024_b08301_zcta.csv in every cell. File left as it was.
   ```
3. **The join.** Every join figure in the proposal reproduces: 27,999 of 28,001 analysis ZCTAs
   match, 27,712 have a usable walk share, national Spearman +0.29, 3,128 have a walk-count
   CV ≤ 0.30. Evidence: `scripts/checks/verify_acs.py`, and the same 3,128 recomputed in R.
4. **The transit-free index.** Rebuilt by ZCTA exactly as in A4. Rebuilding the full index the
   same way matches the pipeline to a difference of 0. Evidence: first line of item 5's output.
5. **The falsification test.** `scripts/02_falsification_test.R` runs end to end and writes
   `output/walkshare_zcta.csv` and `output/regions_walkshare.csv`. An independent Python run
   (`scripts/checks/ftest.py`) gives the same counts and point estimates. Output:
   ```
   [all usable ZCTAs, regions with 20+] regions: 437, ZCTAs: 23912
     combined within-region r, walk share, by ZCTA count: +0.284  95% +0.258 to +0.307
     combined, commuter-weighted:                       +0.289  95% +0.226 to +0.337
     combined within-region r, inactivity (same ZCTAs): -0.086
     regions with 100+ ZCTAs: 40 | positive: 39 (commuter-weighted: 38)
     Proposal test: interval excludes zero: TRUE | positive in 30+ of the 40: TRUE
   ```
6. **Chart 2, the headline.** One dot per region, both within-region links, default-level
   styling. It renders from item 5's output. Evidence: below, and `chart_code/chart2_headline.py`.

![Chart 2](../charts/chart2_headline.png)

**Started and not working.**

7. **Charts 1 and 3.** Not started. A5's chart code is copied in but has not been pointed at
   walk share.
8. **The essay.** None of the 2,000 words are written.
9. **The scrolling page.** Does not exist.
10. **A reachable copy.** The folder is on my laptop only. No repository or link. **[DECIDE]**

## Section 2: What changed since the proposal

**The test came back, and the claim survives.**

*What it was:* I said I would be wrong if the combined within-region rank correlation between
walkability and walk share had a 95% interval including zero, or were positive in fewer than
30 of the 40 regions with 100+ ZCTAs.

*What it is now:* +0.284, interval +0.258 to +0.307, positive in 39 of the 40. By the test I set
in November, the claim holds. On the same ZCTAs and regions, the A5 link with inactivity is
−0.086. The within-region walk-share link is about as strong as the national one (+0.28),
which is the contrast the essay is built on.

*What forced it:* running the test (item 5).

**Is it still falsifiable?** The question is unchanged, so the November test stays. The
obvious threat to the new result is density, which I named in the proposal as circularity:
walkable ZCTAs are dense, and dense ZCTAs may have more walkers for reasons the index does not
measure. The new falsifiable line: if the combined within-region correlation fell below +0.10
once density (D1B) is held constant inside each region, the link is density rather than
walkability, and the essay's claim is wrong. I have not run that yet. It is the first thing I
do after this check-in.

**One large region goes the other way.** The cell covering New York City and northern New
Jersey (309 ZCTAs) has a within-region link of −0.37. My proposal predicted this kind of
problem: the ACS records only the main mode, so walking to transit counts as transit, and in
New York the most walkable ZCTAs are the most transit-heavy. That explanation is my best guess
and is untested. It goes in the essay as a named limitation either way.

**The regions.** *Was:* "441 regions" of metro size. *Now:* 437, because each region now needs
20 ZCTAs with a usable walk share, not 20 ZCTAs. They are still A5's 1 × 1 degree grid cells,
not metro areas, though my A5 capstone reflection said grid cells cut cities in two and the
capstone would use metro boundaries. *What forced it:* time; I reused A5's regions to get the
test run. **[DECIDE: switch to metro areas (CBSAs) and rerun, or keep the grid and defend it in
the essay.]**

**The ACS script.** *Was:* `count_b08301.R` pulled the file behind the proposal's join figures.
*Now:* that script is lost; I found the CSV but not the script. **[CHECK: when it last ran; the
CSV is dated 1 December, but the proposal of 11 November already quotes figures from it.]** I rewrote it as `01_get_acs.R`, which reproduces the
file cell for cell (item 2). *What forced it:* setting up the capstone folder and finding the
download step could not be rerun.

**Three proposal figures had the wrong base.** The proposal's median walk share (1.24%), ZCTAs
with no walkers (9,758) and median work from home (9.71%) are over all 33,640 ACS ZCTAs in the
50 states and DC, though I wrote them next to analysis-set figures. On the 27,712 analysis
ZCTAs they are 1.33%, 6,538 and 9.90%. Also, the proposal's +0.29 uses the full index; with
the transit-free index I said I would use, it is +0.284.

**Answered since November.** I had not counted how many regions keep 20 reliable ZCTAs. It is
27 of 437, above the "about 20" I set, so the reliability check runs: +0.234 (95% +0.051 to
+0.398) on 1,230 ZCTAs. It agrees in direction, with a much wider interval, and covers mostly
urban regions, which the essay has to say.

**What did not change:** track, audience, form (about 2,000 words, one scrolling page), and the
three data sources.

## Section 3: What is at risk

**Must-have.**

- The essay, about 2,000 words
- Charts 1 and 3, built on walk share
- The density check, because the central claim depends on it
- The limitations carried on the page, not left to a footnote: walking to transit (and the New
  York cell), the 2019 index against 2020–2024 commuting, and the urban lean of reliable ZCTAs
- A copy someone other than me can open, run from a clean folder
- The regions decision above, carried through every number

**Nice-to-have.**

- Chart 4, the map of reliable ZCTAs
- Styling beyond defaults
- The "find your metro" lookup (cut, below)

**Least confident: the writing.** None of it exists, and on this track the writing is the
work, not the charts. *Fallback:* 1,200 words and three charts (1, 2 and the limitation chart),
keeping the test result, the contrast with inactivity, and the limits. **[DECIDE: confirm the
fallback size.]**

**The cut list, revisited.** Both items are cut as of this check-in. The "find your metro"
lookup was a whole chart and a searchable table. The Pennsylvania repair was up to two days;
Pennsylvania stays a stated limit, as in A5 (0 Pennsylvania ZCTAs in the analysis set). The
list was right, and with both items gone, the next cut if needed is chart 4.

## Section 4: The log

My AMR log runs from A1 through A5, ending at entry 59 on 1 December. It has no capstone
entries before 1 December. The work behind the proposal's figures (the ACS pull and join) was
not logged, and I have not reconstructed those entries. **[CHECK: say what capstone work, if
any, happened between 11 and 30 November.]** Capstone entries start on 1 December with entry 60 (the lost ACS
script) **[add 61 onward for tonight's other decisions]**. From here it is kept as I go.
