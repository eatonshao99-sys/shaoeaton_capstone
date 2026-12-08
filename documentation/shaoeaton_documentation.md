# Capstone Documentation — Eaton Shao

FA550 · Data Story · [submission date] · Page: [GitHub Pages URL] · Repository: https://github.com/eatonshao99-sys/shaoeaton_capstone

> Target 4 to 6 pages. Each section below says what the spec requires and where the material already exists in this repository. Delete these notes as you write.

## 1. The question, in final form

> Required: the question, what would show it wrong, and what moved since the proposal.
> Material: check-in Section 2 ("The test came back", "Still falsifiable", "Regions"). Say the
> regions are 1 × 1 degree grid cells, not metro areas, and that the shifted-grid check is how you
> tested whether that matters. State both lines: the proposal's test (interval excludes zero, 30+ of
> 40 positive) and the check-in's (density-held link above +0.10), with results.

## 2. The data

> Required: sources, sizes, coverage, join keys, how it was collected.
> Material: README "Where each file came from" and "ACS join check"; scripts/06_join.R output.
> Cover: EPA SLD v3 (2019; NATWALKIND rebuilt without transit as WALK_NOTR; D1B density), CDC
> PLACES 2025 (LPA, a modelled estimate: say how it is modelled), ACS 2020–2024 B08301 (33,772
> ZCTAs). Join on ZCTA: 27,999 of 28,001 matched, 27,712 usable, 3,128 with walk-count CV ≤ 0.30.
> Collection notes: ACS margins of error; the pandemic years in the commuting window; the lost
> count_b08301.R and its rewrite; the three proposal figures computed on the wrong base.

## 3. What I did to it

> Required: enough detail to rebuild the analysis-ready data.
> Material: README "How to reproduce". List the scripts in order (01 to 06), what each reads and
> writes, and the R/Python split: R produces every number, Python draws the charts and runs the
> independent checks.

## 4. The design decisions

> Required: for every view, one sentence on why that encoding and not the alternative. Highest-value
> section, and your probe preparation. Write the most challengeable one first.

- **Chart 2, the headline.** [Why plot each region's two correlations against each other, rather than e.g. two side-by-side distributions of r? This is the hardest chart for a general reader: defend it.]
- **Chart 3, the 40 large regions.** [Why a forest plot with each region's interval, rather than a bar per region or a map?]
- **The density chart.** [Why a dumbbell (alone vs held constant), rather than a table or two bars?]
- **The limits chart.** [Why one dot-and-interval row per check on a shared axis, with New York in a second colour, rather than a table of results?]
- **Colour and styling.** [Blue for the main result, orange only for New York, grey for small regions: why.]
- **The page.** [Why a single scrolling essay at ~1,200 words, rather than a dashboard: the Data Story track.]

## 5. What I found

> Required: claims, not a tour. Each one specific and backed by a chart.
> Draft the three or four claims, each with its number: the link with walking to work and its
> contrast with inactivity; its survival at half strength with density held; its survival on a
> shifted grid; New York as the one large exception, with both explanations ruled out.

## 6. Limitations

> Required: your three biggest, including one thing the artifact could mislead a reader about and what
> you did to reduce it. Reason through the direction of each bias, and quantify where you can.
> Candidates: (1) the misleading one — a reader taking "walkable places have more walkers" as a
> health or causal claim, or the 2019 index against 2020–2024 commuting; (2) New York unexplained;
> (3) the urban lean of reliable ZCTAs, or grid cells standing in for metros. Others: walkers to
> transit counted as transit elsewhere; Pennsylvania.

## 7. The falsifiability line

> Required: the specific, checkable finding that would overturn the central claim, and its result.
> One or two sentences: the interval and the 30-of-40 test from the proposal, and the +0.10
> density-held bar, each with what came back.
