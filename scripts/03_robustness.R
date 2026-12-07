# 03_robustness.R -- the numbers behind chart 3 (the 40 large regions) and the density chart.
#
# Run after 02_falsification_test.R, which writes output/walkshare_zcta.csv. From the capstone folder:
#     source("scripts/03_robustness.R")
#
# 1. Large regions: for each region with 100+ usable ZCTAs, the within-region Spearman r between
#    walkability (no transit) and walk share, with a 95% interval from resampling ZCTAs inside
#    that region (2,000 resamples), and the same link with density (D1B) held constant.
# 2. Density: across all regions with 20+ ZCTAs, four combined links (regions weighted by ZCTA
#    count, as in 02): walkability ~ walk share, and the same with density held constant;
#    density ~ walk share, and the same with walkability held constant. Intervals from 2,000
#    resamples of whole regions. "Held constant" = rank partial correlation: rank all three
#    variables inside the region, remove the straight-line effect of the third from the other
#    two, and correlate what is left.
#
# Python reference (scripts/checks/density_nyc.py, run from a clean clone on 6 Dec): density held
# constant +0.142 (95% +0.123 to +0.160), 37 of 40 large regions positive; density alone +0.273,
# with walkability held constant +0.090. Point estimates and counts should match; intervals can
# differ in the third decimal because the random resamples differ.
#
# Writes output/large_regions_ci.csv and output/density_check.csv.

u <- read.csv("output/walkshare_zcta.csv", colClasses = c(ZCTA = "character"))
u <- u[!is.na(u$WALK_NOTR) & !is.na(u$WS) & !is.na(u$D1B), ]

sp <- function(a, b) suppressWarnings(cor(a, b, method = "spearman"))
pcor <- function(x, y, z) {                  # rank partial correlation of x and y, z held constant
  rx <- rank(x); ry <- rank(y); rz <- rank(z)
  suppressWarnings(cor(resid(lm(rx ~ rz)), resid(lm(ry ~ rz))))
}

nc <- table(u$CELL)
k  <- u[u$CELL %in% names(nc)[nc >= 20], ]
R  <- do.call(rbind, lapply(split(k, k$CELL), function(z) data.frame(
  CELL = z$CELL[1], n = nrow(z),
  r_walk      = sp(z$WALK_NOTR, z$WS),
  r_walk_dens = pcor(z$WALK_NOTR, z$WS, z$D1B),
  r_dens      = sp(z$D1B, z$WS),
  r_dens_walk = pcor(z$D1B, z$WS, z$WALK_NOTR))))
R <- R[complete.cases(R), ]
cat(sprintf("Regions with 20+ ZCTAs: %d (%d ZCTAs)\n", nrow(R), sum(R$n)))

# ---- 1. Large regions, each with its own interval ----
set.seed(1)
big <- R[R$n >= 100, ]
ci <- t(vapply(big$CELL, function(cl) {
  z <- k[k$CELL == cl, ]
  b <- replicate(2000, { i <- sample(nrow(z), replace = TRUE); sp(z$WALK_NOTR[i], z$WS[i]) })
  quantile(b, c(.025, .975), na.rm = TRUE)
}, numeric(2)))
big$lo <- ci[, 1]; big$hi <- ci[, 2]
big <- big[order(big$r_walk), c("CELL", "n", "r_walk", "lo", "hi", "r_walk_dens")]
write.csv(big, "output/large_regions_ci.csv", row.names = FALSE)
cat(sprintf("Large regions: %d | positive %d | interval clear of zero %d | positive with density held %d\n",
            nrow(big), sum(big$r_walk > 0), sum(big$lo > 0), sum(big$r_walk_dens > 0)))

# ---- 2. Density, combined across regions ----
comb <- function(r, w) sum(r * w) / sum(w)
cols <- c("r_walk", "r_walk_dens", "r_dens", "r_dens_walk")
set.seed(1)
bt <- replicate(2000, { z <- R[sample(nrow(R), replace = TRUE), ]
                        vapply(cols, function(cn) comb(z[[cn]], z$n), numeric(1)) })
D <- data.frame(
  measure = c("walkability ~ walk share", "walkability ~ walk share, density held constant",
              "density ~ walk share", "density ~ walk share, walkability held constant"),
  r  = vapply(cols, function(cn) comb(R[[cn]], R$n), numeric(1)),
  lo = apply(bt, 1, quantile, .025), hi = apply(bt, 1, quantile, .975),
  positive_large = vapply(cols, function(cn) sum(R[[cn]][R$n >= 100] > 0), integer(1)),
  row.names = NULL)
write.csv(D, "output/density_check.csv", row.names = FALSE)
cat("\nCombined within-region links (95% interval, resampling regions):\n")
for (i in seq_len(nrow(D)))
  cat(sprintf("  %-50s %+.3f  %+.3f to %+.3f  | positive in %d of %d large\n",
              D$measure[i], D$r[i], D$lo[i], D$hi[i], D$positive_large[i], nrow(big)))
cat(sprintf("\nCheck-in test: density-held link above +0.10: %s\n", D$lo[2] > 0.10))
