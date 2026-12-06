# slope_check.R -- A5 steelman point 4: are the national and within-cell links
# comparable as effects, not just as correlations?
#
#     setwd("C:/Users/eaton/Documents/a3_rerun_fixed")
#     source("C:/Users/eaton/Documents/shaoeaton_A5/slope_check.R")
#
# Uses the same analysis set and the same 1x1-degree cells (>= 20 ZCTAs) as
# adversarial_checks.R. Slopes are in percentage points of inactivity per
# 1 point of the National Walkability Index (scale 1-20), from least squares.

fin <- as.data.frame(readRDS("pipeline/output/stage5_final.rds"))
s <- fin[fin$HAS_OUTCOME & !is.na(fin$LPA) & !is.na(fin$NATWALKIND) & fin$NATWALKIND_COV >= 0.5, ]
s$CELL <- paste(floor(s$LAT), floor(s$LON))
nc <- table(s$CELL)
k  <- s[s$CELL %in% names(nc)[nc >= 20], ]          # the 441 cells used for -0.04
cat(sprintf("Analysis set: %d ZCTAs | in cells with >= 20 ZCTAs: %d ZCTAs, %d cells\n",
            nrow(s), nrow(k), length(unique(k$CELL))))

# Least-squares slope; with `fe`, the slope within groups (same as fixed effects,
# computed by demeaning so the bootstrap stays fast).
slope <- function(x, fe = NULL) {
  y <- x$LPA; w <- x$NATWALKIND
  if (!is.null(fe)) { g <- x[[fe]]; y <- y - ave(y, g); w <- w - ave(w, g) }
  else { y <- y - mean(y); w <- w - mean(w) }
  sum(w * y) / sum(w * w)
}
s$DBIN <- cut(rank(s$D1B, ties.method = "first"), 20, labels = FALSE)
k$DBIN <- s$DBIN[match(rownames(k), rownames(s))]

cat("\n--- Slopes (pp inactivity per walkability point)\n")
cat(sprintf("  national, all ZCTAs:                      %+.3f\n", slope(s)))
cat(sprintf("  national, within 20 density bins:         %+.3f\n", slope(s, "DBIN")))
cat(sprintf("  same subset as cells, no cell control:    %+.3f\n", slope(k)))
cat(sprintf("  within cells (cell fixed effects):        %+.3f\n", slope(k, "CELL")))
cat(sprintf("  within cells and density bins:            %+.3f\n",
            unname(coef(lm(LPA ~ NATWALKIND + factor(CELL) + factor(DBIN), data = k))["NATWALKIND"])))

cat("\n--- How much each variable varies (steelman point 4: restricted range)\n")
wsd <- function(v, g) sd(v - ave(v, g))
cat(sprintf("  SD of LPA:        overall %.2f | within cells %.2f\n", sd(k$LPA), wsd(k$LPA, k$CELL)))
cat(sprintf("  SD of NATWALKIND: overall %.2f | within cells %.2f\n", sd(k$NATWALKIND), wsd(k$NATWALKIND, k$CELL)))

cat("\n--- 95% interval for the within-cell slope, resampling whole cells\n")
set.seed(1)
by_cell <- split(k, k$CELL); cells <- names(by_cell)
b <- replicate(300, {
  x <- do.call(rbind, lapply(seq_along(cells), function(i) {
    z <- by_cell[[sample(cells, 1)]]; z$CELL <- paste0("r", i); z }))
  slope(x, "CELL")
})
cat(sprintf("  within-cell slope: %+.3f to %+.3f (300 resamples)\n",
            quantile(b, .025), quantile(b, .975)))

# Reading the result (limits.md, steelman point 4):
#  - within-cell slope near the national slope -> the two scales differ in
#    correlation, not effect; the story must drop the comparison between scales.
#  - within-cell slope near zero, interval covering 0 -> point 4 falls; keep the
#    "weaker correlation" wording and report both slopes.
#  - in between -> report both slopes with intervals and describe it as smaller,
#    not absent.
