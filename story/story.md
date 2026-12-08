# [Title: the claim in a few words]

> WRITE: a one-sentence subtitle (dek) under the title. Name the contrast: walkability tracks how people get to work, not whether they are active.

> WRITE: Opening, about 150 words. The claim first, with its number, in the first two sentences. Inside a region, places that score as more walkable have more people walking to work (+0.28, positive in 39 of the 40 largest regions), but on the same places the index says almost nothing about physical inactivity (−0.09). Then why a reader should care: walkability scores are used as a health measure.

> WRITE: What this is not, about 120 words. The skeptical reader is here: someone who reads "walkable places have more walkers" as "walkability makes people healthier", or as "build sidewalks and people will walk". Say plainly the piece shows neither. Name the timing gap here, not at the bottom: the index is from 2019 and the commuting data is 2020–2024, years when about one worker in ten (median 9.9%) worked from home. Before writing the inactivity half, check how CDC PLACES produces its inactivity estimate; if it is modelled mostly from demographics, say so here, because it limits what the −0.09 can mean.

## [Heading: the test, as set in advance]

> WRITE: about 180 words. The test was set in the proposal before the data was joined: the claim fails if the combined interval includes zero or fewer than 30 of the 40 large regions are positive. Result +0.284 (95% +0.258 to +0.307), 39 of 40. Explain "inside a region" in one sentence a non-specialist can follow: comparing neighbourhoods with their neighbours, not New York with rural Kansas. Then point the reader at the chart: one dot per region, how to read the two axes.

![Inside regions, walking to work tracks walkability; modelled inactivity does not](charts/chart2_headline.png)

## [Heading: region by region]

> WRITE: about 150 words. The 40 largest regions, each with its own interval: 35 clear zero, 39 positive. One goes the other way, and it is the most famous walking city in the country. Hand off to the New York section later rather than explaining it here.

![In 39 of 40 large regions, walking to work rises with walkability](charts/chart3_large_regions.png)

## [Heading: the density objection]

> WRITE: about 180 words. The obvious objection: walkable places are dense places (they correlate at +0.78), so maybe the index is just measuring density. The bar set at the check-in: the claim fails if the link falls below +0.10 with density held constant. It is +0.142 (+0.124 to +0.159): it survives, at half strength. Say what "held constant" means in a sentence. Say the honest version: about half of what the index picks up is density.

![Holding density constant halves the walkability link, but does not erase it](charts/chart_density.png)

## [Heading: where the claim stops]

> WRITE: about 200 words, around the limits chart. Two checks the claim passes: moving every region boundary half a degree, so cities cut in two by a grid line are joined up (+0.279, 36 of 37 large regions positive; the density-held link +0.141 — confirm both from the R run of 04_shifted_grid.R before quoting), and restricting to the 1,230 ZCTAs whose walking counts are precise (+0.234, interval +0.051 to +0.398, mostly urban). The grid cells are not metro areas; name that once. Pennsylvania stays a stated gap, as in A5.

![The link holds under every whole-country check, and fails in New York](charts/chart_limits.png)

## [Heading: New York]

> WRITE: about 150 words. The New York City / northern New Jersey cell: −0.37 across 309 ZCTAs. Two explanations tested and both fail. Walkers to transit counted as transit: no, walkability is also negative against transit share (−0.31) and walk-plus-transit share (−0.35). The index running out of range: no, the link is still negative among New York ZCTAs below the top band (−0.29), and in 19 of 20 other large regions the link stays positive among top-band ZCTAs. Confirm all of these from the R run of 05_new_york.R. End on the boundary: "I do not know why New York goes the other way; here is what would find out." Name the next test.

## [Heading: what it means]

> WRITE: about 100 words. Back to the reader. A walkability score is a fair guide to how people get to work in a place, compared with its neighbours. It is a poor stand-in for how active they are. One sentence on what you would do with three more weeks.

[Sources: EPA Smart Location Database v3 (walkability without its transit component; density D1B); CDC PLACES 2025 (physical inactivity); ACS 2020–2024 five-year estimates, table B08301 (means of transport to work).]
