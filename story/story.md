# What a walkability score can and can't see

*Neighborhoods with higher walkability scores send more people to work on foot. Federal inactivity estimates were not designed to answer whether those neighborhoods are more physically active overall.*

The original question behind this project was whether more walkable neighborhoods have more physically active residents. The most obvious measure available was the CDC's estimate of physical inactivity, but that measure counts only leisure-time activity, so a walk to work does not count, and it is modelled from who lives in a place rather than how the place is built. This project asks a more direct question: within the same region, do neighborhoods with higher walkability scores have more people walking to work? The answer is yes. Combined across all regions, the relationship is +0.28, and it is positive in 39 of the 40 largest regions. By contrast, the inactivity estimate changes little with walkability (−0.09), which is what would be expected from a measure that does not describe the built environment.

[[places_diagram]]

## What this is not

Some conclusions are beyond what these data can support. The first is a causal one: that walkable neighborhoods cause people to walk to work. People who prefer walking may also be more likely to live in places where walking is easier, and this analysis cannot separate those effects.

The second concerns timing. The walkability scores describe neighborhoods as they existed in 2019, while the commuting data come from 2020 to 2024, when the pandemic changed how many people travelled to work. In the typical neighborhood in this study, roughly one in ten workers worked from home. Because the walk-share measure only includes people who commuted, those workers are excluded from the calculation entirely.

The claim here is therefore narrower, but more defensible: within the same region, neighborhoods with higher walkability scores tend to have higher rates of walking to work.

## The test, as set in advance {: data-short="The test" }

Before the within-region test was run, the proposal defined what would count as failure. The relationship would be rejected if the combined 95% interval included zero, or if fewer than 30 of the 40 largest regions showed a positive association.

The result cleared those thresholds comfortably. The combined rank correlation was +0.284, with a 95% interval from +0.258 to +0.307. Thirty-nine of the 40 large regions were positive. By the standard set before the analysis began, the finding passed.

Each region's result counts in proportion to its number of neighborhoods, so every neighborhood carries equal weight in the national summary. The proposal planned to weight neighborhoods by how many people commute from them instead; that version gives +0.289 (95% +0.226 to +0.337), with 38 of the 40 regions positive, and passes the same test. I lead with neighborhood counts because the density, shifted-grid and New York checks below treat every neighborhood the same way, so their results can be compared directly with this one.

The comparison is also narrower than a national ranking. "Within a region" means comparing neighborhoods to nearby neighborhoods, not comparing New York to rural Kansas. The regions are grid squares one degree on a side, roughly 70 miles across. The question is whether places that score as more walkable than their neighbors also send more people to work on foot.

The chart below shows every region. Each dot is one region, sized by how many neighborhoods it holds. The vertical axis shows how strongly walkability tracks walking to work inside that region; the horizontal axis shows how strongly it tracks physical inactivity in the same neighborhoods. Hovering over a dot reveals the region and both numbers. Nearly all the dots sit above zero, so the pattern appears almost everywhere rather than in a few exceptional places, while they scatter on both sides of the vertical line for inactivity.

[[chart2_interactive]]

## Region by region

A national average can hide regional differences, so the next chart examines the 40 largest regions separately, with a 95% interval for each. These intervals come from resampling neighborhoods (ZCTAs) within each region. Thirty-nine of the 40 regions have positive estimates. In 35, the entire interval lies above zero; in four more, the estimate is positive but the interval still includes zero. The median estimate is +0.33, and the strongest exceed +0.6.

Only one region shows a clear negative relationship: −0.37 (95% interval −0.47 to −0.26). This is not a small or noisy case. The region contains New York City, Long Island and lower Westchester, includes 309 neighborhoods, and has a relatively narrow interval. Because the estimate is both large and precise, it deserves closer examination in a later section.

![In 39 of 40 large regions, walking to work rises with walkability](charts/chart3_compact.png)

<details class="more"><summary>Show all 40 regions</summary>
<img src="charts/chart3_large_regions.png" alt="All 40 large regions, each with its 95% interval">
</details>

## The density objection {: data-short="Density" }

A common objection is that walkability is really just density by another name. The two are closely related: across all neighborhoods in the dataset, their correlation is +0.78. Dense areas place homes, jobs, and services closer together, so a link between walkability and walking could simply reflect population density.

To test this, I set a bar at the check-in: the claim would fail if the relationship fell below +0.10 after holding density constant. In plain terms, this means comparing neighborhoods within the same region that are similarly dense and asking whether the more walkable ones still have higher rates of walking to work.

They do, although the relationship is weaker. The estimate falls from +0.28 to +0.14 (95% interval +0.12 to +0.16) and remains positive in 37 of the 40 largest regions. It clears the bar, but at roughly half strength. Density explains part of the connection, but not all of it. What accounts for the remainder cannot be determined from these data alone.

![Holding density constant halves the walkability link, but does not erase it](charts/chart_density.png)

## Where the claim stops {: data-short="Limits" }

The regions in this study are grid squares rather than metropolitan areas, so some cities are split by a boundary. To test whether that matters, I shifted every boundary half a degree north and east and repeated the analysis. The result changed little: +0.279 instead of +0.284, positive in 36 of 37 large regions. With density held constant, the estimate was +0.141, still above the bar set at the check-in.

A second check keeps only the 1,230 neighborhoods whose walking estimates are precise enough to stand on their own, spread across 27 regions. The relationship remains positive (+0.234), although the interval is wider (+0.051 to +0.398). Because these neighborhoods are disproportionately urban, this check says less about rural areas.

The chart below summarizes every national robustness test. All of them remain above the bar. The only major exception appears within a single large region, not in the national results. Two states are missing almost entirely: Pennsylvania and Kentucky collected too little of the 2023 health survey used to estimate inactivity, leaving roughly 2,400 neighborhoods outside the analysis. Whether including them would strengthen or weaken the relationship is unknown.

![The link holds under every whole-country check, and fails in New York](charts/chart_limits.png)

## New York

One large region stands out from the rest. In the region containing New York City, Long Island and lower Westchester, the relationship is negative rather than positive: −0.37 across 309 neighborhoods. I tested two possible explanations, and neither fit the data.

Splitting the region by ZIP code shows where the exception lives. In New York City itself (164 neighborhoods), the relationship is −0.36 (95% interval −0.50 to −0.23). On Long Island (105 neighborhoods), in the same region, it is +0.22 (−0.01 to +0.42): the same direction as the rest of the country. The gap between the two, −0.58 (95% interval −0.81 to −0.33), excludes zero, so they genuinely differ. Lower Westchester and the sliver of New Jersey in the region are too small to read on their own. The two explanations below were tested on the whole region.

One possibility is that residents who walk to train stations are counted as transit commuters rather than walkers. If so, walkability should be positively related to transit use instead. It is not. The relationship is negative for transit commuting alone (−0.31) and for walking and transit combined (−0.35).

A second possibility is that the index reaches a ceiling in New York, where nearly half of neighborhoods score near the national maximum. If that were the explanation, the relationship should become positive once the highest-scoring neighborhoods are removed. It does not: the estimate remains negative (−0.29), and 19 of the 20 other large regions with enough top-scoring neighborhoods to test stay positive even at the top of the scale.

I do not know why New York City differs from the national pattern. One clue is that within New York City, walkability and density move in opposite directions (−0.47), while on Long Island they rise together (+0.65), as they do nationally (+0.78). The next step would be to examine which components of the walkability index drive that difference.

## What the score is good for {: data-short="Conclusion" }

A walkability score appears to do one job reasonably well. Within the same region, neighborhoods with higher scores tend to have higher rates of walking to work. That relationship survived the proposal's test, remained positive after density was held constant, and changed little when the map boundaries were shifted.

The score does not answer every question about health. The inactivity measures used here are based on who lives in a neighborhood, not how it is laid out, and they do not show the same consistent pattern. Answering whether walkability changes how active people are would require activity data that are directly observed rather than modelled.

[Sources: EPA Smart Location Database v3 (walkability without its transit component; density D1B); CDC PLACES 2025 (no leisure-time physical activity, 2023 BRFSS; modelled by multilevel regression and poststratification — [methodology](https://www.cdc.gov/places/methodology), [release notes](https://www.cdc.gov/places/current-release-notes/), accessed 9 December 2026); ACS 2020–2024 five-year estimates, table B08301 (means of transport to work).]
