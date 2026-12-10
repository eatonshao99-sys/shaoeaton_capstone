# 05_new_york.R -- the New York check in R (must-have from the check-in, 6 Dec).
#
# The cell covering New York City and northern New Jersey ("40 -74", 309 ZCTAs) is the one large
# region where walkability and walk share go the wrong way (-0.37). This ports the Python check
# (scripts/checks/density_nyc.py) to R and adds a test of the check-in's explanation.
#
# Run after 02_falsification_test.R, which writes output/walkshare_zcta.csv. From the capstone folder:
#     source("scripts/05_new_york.R")
#
# 1. Inside the New York cell, walkability (no transit) against walk share, transit share,
#    walk-plus-transit share and density. Tests the first guess: walkers to transit counted as
#    transit. Transit share = B08301_010E over the same denominator as walk share.
# 2. How bunched the index is there: its spread (interquartile range) as a share of the national
#    spread, and the share of ZCTAs in the top band (within 1 point of the national 95th percentile).
# 3. NEW, 7 Dec: a test of the check-in's reading that the index "runs out of range" in New York.
#    If it did, (a) the link inside the New York cell should recover among ZCTAs below the top
#    band, and (b) in other large regions the link should fade among ZCTAs in the top band.
# 4. NEW, 9 Dec: the same question nationally. Outside New York, walkers to transit are also
#    counted as transit. Combined within-region link between walkability and walk-plus-transit
#    share, across all regions with 20+ ZCTAs (weighted by ZCTA count, 2,000 resamples of whole
#    regions, seed 1), as in 03. Port of the walk+transit line of density_nyc.py.
#
# Python reference. Parts 1-2 (density_nyc.py, clean clone, 6 Dec): walk share -0.367, transit
# share -0.309, walk-plus-transit -0.350; spread 0.50 of national; 45% in the top band.
# Part 3 (scripts/checks/new_york_ceiling.py, 7 Dec): top band = WALK_NOTR >= 12.43;
# (a) below the band -0.293 (170 ZCTAs), in the band -0.155 (139); (b) 20 other large regions
# with 20+ top-band ZCTAs, link in the band positive in 19, median +0.353 (below the band +0.283).
# So the reading fails both ways: New York is negative even where the index has room, and the
# index does not stop working at the top anywhere else. No resampling here: every figure should
# match exactly.
# Part 4 (density_nyc.py, 9 Dec): 437 regions, 23,912 ZCTAs; walkability ~ walk-plus-transit share
# +0.328 (95% +0.300 to +0.353), positive in 39 of 40 large regions. The point estimate and counts
# should match exactly; the interval can differ in the third decimal (different random resamples).
#
# Writes output/new_york.csv (the part 1 links), output/top_band_regions.csv (part 3b) and
# output/walk_transit_national.csv (part 4).

u   <- read.csv("output/walkshare_zcta.csv", colClasses = c(ZCTA = "character"))
u   <- u[!is.na(u$WALK_NOTR) & !is.na(u$WS), ]
acs <- read.csv("data/acs2024_b08301_zcta.csv", colClasses = c(ZCTA = "character"))
acs$TS <- ifelse(acs$B08301_001E - acs$B08301_021E > 0,
                 acs$B08301_010E / (acs$B08301_001E - acs$B08301_021E), NA)
u <- merge(u, acs[, c("ZCTA", "TS")], by = "ZCTA")
u$WTS <- u$WS + u$TS

sp <- function(a, b) suppressWarnings(cor(a, b, method = "spearman", use = "complete.obs"))
ny <- u[u$CELL == "40 -74", ]

# ---- 1. What walkability tracks inside the New York cell ----
N <- data.frame(outcome = c("walk share", "transit share", "walk-plus-transit share", "density (D1B)"),
                r = c(sp(ny$WALK_NOTR, ny$WS), sp(ny$WALK_NOTR, ny$TS),
                      sp(ny$WALK_NOTR, ny$WTS), sp(ny$WALK_NOTR, ny$D1B)))
write.csv(N, "output/new_york.csv", row.names = FALSE)
cat(sprintf("New York cell 40 -74: %d ZCTAs\n", nrow(ny)))
for (i in seq_len(nrow(N))) cat(sprintf("  walkability ~ %-25s %+.3f\n", N$outcome[i], N$r[i]))
cat(sprintf("  median transit share: New York %.1f%%, all usable ZCTAs %.1f%%\n",
            100 * median(ny$TS, na.rm = TRUE), 100 * median(u$TS, na.rm = TRUE)))

# ---- 2. How bunched the index is ----
top <- quantile(u$WALK_NOTR, .95) - 1
cat(sprintf("\nIndex spread in New York as a share of national (IQR): %.2f\n", IQR(ny$WALK_NOTR) / IQR(u$WALK_NOTR)))
cat(sprintf("Share of New York ZCTAs in the top band (WALK_NOTR >= %.2f): %.2f\n", top, mean(ny$WALK_NOTR >= top)))

# ---- 3. Does the index run out of range? ----
lo <- ny[ny$WALK_NOTR < top, ]; hi <- ny[ny$WALK_NOTR >= top, ]
cat(sprintf("\n(a) New York, below the top band: %d ZCTAs %+.3f | in the band: %d ZCTAs %+.3f\n",
            nrow(lo), sp(lo$WALK_NOTR, lo$WS), nrow(hi), sp(hi$WALK_NOTR, hi$WS)))

nc  <- table(u$CELL)
big <- setdiff(names(nc)[nc >= 100], "40 -74")
B <- do.call(rbind, lapply(big, function(cl) {
  z <- u[u$CELL == cl, ]; t <- z[z$WALK_NOTR >= top, ]; b <- z[z$WALK_NOTR < top, ]
  if (nrow(t) < 20) return(NULL)
  data.frame(CELL = cl, n_top = nrow(t), r_top = sp(t$WALK_NOTR, t$WS),
             r_below = if (nrow(b) >= 20) sp(b$WALK_NOTR, b$WS) else NA)
}))
B <- B[order(B$r_top), ]
write.csv(B, "output/top_band_regions.csv", row.names = FALSE)
cat(sprintf("(b) Other large regions with 20+ top-band ZCTAs: %d | link in the band positive in %d | median %+.3f (below the band %+.3f)\n",
            nrow(B), sum(B$r_top > 0), median(B$r_top), median(B$r_below, na.rm = TRUE)))
cat(sprintf("\nReading 'the index runs out of range' supported: %s\n",
            sp(lo$WALK_NOTR, lo$WS) > 0 && median(B$r_top) < median(B$r_below, na.rm = TRUE)))

# ---- 4. Walk-plus-transit nationally ----
nc  <- table(u$CELL)
k   <- u[u$CELL %in% names(nc)[nc >= 20], ]
W <- do.call(rbind, lapply(split(k, k$CELL), function(z)
  data.frame(CELL = z$CELL[1], n = nrow(z), r_ws = sp(z$WALK_NOTR, z$WS), r_wts = sp(z$WALK_NOTR, z$WTS))))
W <- W[!is.na(W$r_ws) & !is.na(W$r_wts), ]
comb <- function(r, w) sum(r * w) / sum(w)
set.seed(1)
bt <- replicate(2000, { z <- W[sample(nrow(W), replace = TRUE), ]; comb(z$r_wts, z$n) })
bigW <- W[W$n >= 100, ]
T4 <- data.frame(measure = "walkability ~ walk-plus-transit share", regions = nrow(W), zctas = sum(W$n),
                 r = comb(W$r_wts, W$n), lo = quantile(bt, .025), hi = quantile(bt, .975),
                 large = nrow(bigW), positive_large = sum(bigW$r_wts > 0), row.names = NULL)
write.csv(T4, "output/walk_transit_national.csv", row.names = FALSE)
cat(sprintf("\n4. Nationally, %d regions, %d ZCTAs: walkability ~ walk-plus-transit share %+.3f (95%% %+.3f to %+.3f) | positive in %d of %d large\n",
            T4$regions, T4$zctas, T4$r, T4$lo, T4$hi, T4$positive_large, T4$large))
cat(sprintf("   (walk share alone on the same regions: %+.3f)\n", comb(W$r_ws, W$n)))
