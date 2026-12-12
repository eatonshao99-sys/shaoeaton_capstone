# Capstone Documentation — Eaton Shao

FA550 · Data Story · [submission date] · Page: [GitHub Pages URL] · Repository: https://github.com/eatonshao99-sys/shaoeaton_capstone

## 1. The question, in final form

Do neighborhoods (ZCTAs) with higher walkability scores have higher rates of walking to work within the same region? Does that relationship remain after holding population density constant? Regions are defined as 1 × 1 degree grid cells with at least 20 usable ZCTAs, and a shifted-grid test checks whether the results depend on that choice.

**What moved since the proposal.** The question stayed the same, but three details changed. The headline result uses ZCTA-count weighting rather than commuter weighting, although both give similar results. The inactivity comparison is now treated as a limit of the measure because PLACES models inactivity from demographics and measures only leisure-time activity. Pennsylvania and Kentucky are both listed as data gaps because many inactivity estimates are unavailable.

## 2. The data

The analysis combines three sources, joined on the ZIP Code Tabulation Area (ZCTA). Walkability comes from the EPA National Walkability Index (Smart Location Database v3, 2019 conditions), using the version with the transit component removed: WALK_NOTR = (D3B rank/3 + D2B rank/6 + D2A rank/6) × 1.5, averaged from 220,740 block groups to ZCTAs by population × land share through the 2020 crosswalk. Density is D1B. Walking-to-work rates come from the ACS 2020–2024 five-year estimates, table B08301 (33,772 ZCTAs): walk share = walked ÷ workers who did not work from home. Physical inactivity comes from CDC PLACES 2025 (below).

**Coverage.** 28,001 ZCTAs have walkability and an inactivity estimate; ACS matches 27,999; 27,712 have a usable walk share; 3,128 have a walk-count CV of 0.30 or below. Regions with 20+ usable ZCTAs leave 437 regions and 23,912 ZCTAs. Pennsylvania and most of Kentucky are missing from the analysis because PLACES does not provide 2023 BRFSS-based inactivity estimates for those states.

**How it was collected.** ACS figures are survey estimates, and walk counts in small ZCTAs are imprecise; hence the reliability check. Each worker reports one mode, the one used for most of the distance, so walking to a train counts as transit. The commuting window includes the pandemic years.

**Two things that went wrong.** The script that first pulled the ACS file was lost; I rewrote it as `01_get_acs.R`, and it matched the existing file in every cell. Three proposal figures were computed over all 33,640 ACS ZCTAs instead of my analysis set, and the proposal's +0.29 used the full index, not the transit-free one.

**How the inactivity measure is made (confirmed 9 Dec 2026).** PLACES estimates "no leisure-time
physical activity" from the 2023 BRFSS question on activity outside work, so walking to work does not
count toward it. Each ZCTA's figure comes from a multilevel regression and poststratification model
whose inputs are age, sex, race/ethnicity, education, county poverty, and state and county effects;
no built-environment variable (density, street layout, transit access, walkability) is among them.
Kentucky and Pennsylvania have no 2023-BRFSS estimates because neither collected enough months of
the survey; 1,717 Pennsylvania and 710 of 713 Kentucky ZCTAs therefore lack LPA and drop out of the
analysis, which requires it. Sources: cdc.gov/places/methodology, cdc.gov/places/measure-definitions,
cdc.gov/places/current-release-notes (accessed 9 Dec 2026).

## 3. The pipeline

The pipeline begins by joining the walkability, commuting, and PLACES data at the ZCTA level and assigning each ZCTA to a 1 × 1 degree grid cell (latitude and longitude rounded down). Every number comes from R, run from the capstone folder in this order:

1. `01_get_acs.R` (optional): pulls the ACS table and compares it with the included file.
2. `02_falsification_test.R`: rebuilds WALK_NOTR, computes walk share, and takes the Spearman correlation inside each region of 20+ ZCTAs, combined by ZCTA count, with intervals from 2,000 resamples of whole regions; reruns on reliable ZCTAs only.
3. `03_robustness.R`: each large region's own interval, and density held constant as a rank partial correlation (walkability and walk share each regressed on density's rank within the region; residuals correlated).
4. `04_shifted_grid.R`: every boundary moved half a degree.
5. `05_new_york.R`: the New York checks, walk-plus-transit nationally, and the New York region split by ZIP prefix (New York City, Long Island, lower Westchester, New Jersey).
6. `06_join.R`: reproduces the join figures.

The outputs are written to `output/` and read directly by the charts and the page build. Python independently recomputes every number (README, "Python route").

**Weighting.** Inside each region the rank correlation treats every ZCTA equally; regions are combined
with ZCTA counts as weights, so every neighborhood carries equal weight in the national summary
(+0.284, 95% +0.258 to +0.307, 39 of 40 positive). The proposal planned commuter weighting (a weighted
rank correlation inside each region, regions combined by commuters): +0.289 (+0.226 to +0.337), 38 of
40 positive; it passes the same test and is computed in 02 and 04. The essay leads with ZCTA counts
because the density-held, shifted-grid and New York results use the same weighting, so all of them
can be compared directly. The commuter-weighted row appears on the limits chart.

## 4. The design decisions

**Chart 2, the headline (interactive scatter).** Each region is one dot, positioned by its walkability-walking relationship and its walkability-inactivity relationship. The alternative was two histograms. I chose the scatter because the argument depends on comparing both measures within the same region, which separate histograms cannot show. Dot size reflects ZCTA count, and hover labels prevent clutter.

**Chart 3, the 40 large regions (forest plot).** Each region is shown as a point estimate with a 95% interval, sorted from lowest to highest. The alternative was a map. I chose the forest plot because position is easier to compare than colour and because it can display uncertainty directly. The page shows a compact version: the 5 strongest and 5 weakest regions plus New York, with one shaded row for the other 29 (all positive, all clear of zero); a button opens all 40. The alternative was all 40 rows at once, which took more than a screen to say what 11 rows say.

**The density chart (two dumbbells).** Each dumbbell connects a relationship before and after the other variable is held constant. The alternative was a table of correlations. I chose the dumbbell chart because the size of each change is visible as distance on a common scale.

**The limits chart (one row per check).** Each robustness check appears as a point estimate and interval on a shared axis. The alternative was a table. I chose the chart because it allows every check to be compared against the same benchmark at a glance.

**Colour.** Blue marks the main results, grey marks uncertain or smaller results, and orange is reserved for New York. Using one colour for the exception makes it easy to follow across multiple charts.

**The page.** I chose a scrolling essay rather than a dashboard. The goal was to build an argument in sequence: the claim, the test, the objections, the limits, and the exception.

## 5. What I found

1. More walkable neighborhoods have more people walking to work within the same region. The combined estimate is +0.284 (95% +0.258 to +0.307), and 39 of the 40 largest regions are positive.
2. Part of that relationship is density, but not all of it. Holding density constant reduces the estimate to +0.142 (95% +0.124 to +0.159), and 37 of 40 large regions remain positive. Walkability retains about 50% of its original relationship when density is held constant, while density retains about 33% when walkability is held constant.
3. The result is not sensitive to the grid boundaries. Shifting every boundary half a degree gives +0.279, with 36 of 37 large regions positive and +0.141 after holding density constant.
4. The inactivity estimate does not answer the original question. Its relationship with walkability is near zero (−0.086), but the measure is modelled from demographics and counts only leisure-time activity.
5. The one exception is New York City itself, and it remains unexplained. The region holding it is −0.367 across 309 ZCTAs. Split by ZIP prefix, New York City is −0.363 (95% −0.498 to −0.225; 164 ZCTAs), while Long Island, in the same region, is +0.215 (95% −0.010 to +0.422; 105 ZCTAs); the difference, −0.578 (95% −0.811 to −0.325), excludes zero. Walkability runs against density in New York City (−0.471) but with it on Long Island (+0.653). Tests based on transit commuting and score ceilings, run on the whole region, do not explain the result.

## 6. Limitations

1. **The results could be misread as evidence about health or causation.** A reader could interpret the near-zero inactivity result as evidence that walkability does not affect activity, or the positive walking result as proof that walkable design causes walking. To reduce this risk, the essay explains the inactivity measure before presenting results, avoids causal language, and labels the inactivity estimate as modelled.
2. **The datasets come from different years.** The walkability index describes 2019 conditions, while the commuting data span 2020–2024. This mismatch may introduce measurement error if neighborhood conditions changed over time. I did not test the size or direction of any resulting bias, so its effect on the estimates is unknown.
3. **Two states are largely missing from the analysis.** Most ZCTAs in Pennsylvania and Kentucky do not have PLACES inactivity estimates and therefore drop out of every test, because the analysis keeps only ZCTAs with an inactivity estimate. The direction of any resulting bias is unknown. The most direct test would be to rerun the walk-share analysis with those states included, since it does not require inactivity estimates.

**Other limitations.** The reliability check uses 1,230 ZCTAs that are mostly urban, so it says less about rural areas. In addition, commuters who walk to transit are counted as transit users, although walkability remains positively related to walking and transit combined nationally (+0.328, 95% +0.299 to +0.354, positive in 39 of 40 large regions; `05_new_york.R`).

## 7. The falsifiability line

The claim would fail if the 95% interval of the combined within-region estimate included zero or if fewer than 30 of the 40 largest regions were positive. Both conditions were set in the proposal. The result is +0.284 (95% +0.258 to +0.307), with 39 of 40 regions positive.

A second test, added at the check-in stage, required the density-controlled estimate to remain above +0.10. The result is +0.142 (95% +0.124 to +0.159), clearing that threshold.
