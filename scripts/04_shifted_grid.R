# 04_shifted_grid.R -- does cutting cities in two matter? (must-have from the check-in, 6 Dec)
#
# The regions are A5's 1 x 1 degree grid cells, not metro areas, so a grid line can split a city.
# This moves every boundary half a degree north and east (a ZCTA at 40.7 N, -74.0 E goes from
# cell "40 -74" to cell "41 -74"), so a city split in the main test sits inside one region here,
# and reruns the falsification test and the density check on the new regions.
#
# Run after 02_falsification_test.R, which writes output/walkshare_zcta.csv. From the capstone folder:
#     source("scripts/04_shifted_grid.R")
#
# Same rules as 02 and 03: regions keep 20+ usable ZCTAs; each region's Spearman r, combined with
# ZCTA counts as weights (and a commuter-weighted version); density held constant = rank partial
# correlation inside each region; intervals from 2,000 resamples of whole regions (seed 1).
#
# The claim survives the shift if, on the shifted grid, the combined interval still excludes zero
# and the density-held link stays above +0.10 (the check-in's bar).
#
# Python reference (scripts/checks/shifted_grid.py, 7 Dec). On the original grid it reproduces
# 02 and 03 exactly. On the shifted grid: 424 regions, 23,688 ZCTAs; combined r +0.279
# (95% +0.255 to +0.300); commuter-weighted +0.284 (+0.219 to +0.336); inactivity -0.080;
# density held constant +0.141 (+0.117 to +0.162); 37 regions with 100+ ZCTAs, 36 positive
# (35 weighted), 32 positive with density held. Point estimates and counts should match exactly;
# intervals can differ in the third decimal because the random resamples differ.
#
# Writes output/regions_shifted.csv (one row per shifted region) and output/shifted_grid.csv
# (the combined links on both grids, for the limits chart).

u <- read.csv("output/walkshare_zcta.csv", colClasses = c(ZCTA = "character"))
u <- u[!is.na(u$WALK_NOTR) & !is.na(u$WS), ]

sp <- function(a, b) suppressWarnings(cor(a, b, method = "spearman"))
wsp <- function(x, y, w) {                 # rank correlation with weights on each point (as in 02)
  rx <- rank(x); ry <- rank(y); mx <- sum(w * rx) / sum(w); my <- sum(w * ry) / sum(w)
  sum(w * (rx - mx) * (ry - my)) / sqrt(sum(w * (rx - mx)^2) * sum(w * (ry - my)^2))
}
pcor <- function(x, y, z) {                # rank partial correlation (as in 03)
  ok <- !is.na(z); x <- x[ok]; y <- y[ok]; z <- z[ok]
  rx <- rank(x); ry <- rank(y); rz <- rank(z)
  suppressWarnings(cor(resid(lm(rx ~ rz)), resid(lm(ry ~ rz))))
}
comb <- function(r, w) { ok <- !is.na(r); sum(r[ok] * w[ok]) / sum(w[ok]) }

regions <- function(cell) {
  u$G <- cell
  nc <- table(u$G); k <- u[u$G %in% names(nc)[nc >= 20], ]
  R <- do.call(rbind, lapply(split(k, k$G), function(z) data.frame(
    CELL = z$G[1], n = nrow(z), commuters = sum(z$DENOM),
    r_ws = sp(z$WALK_NOTR, z$WS), r_ws_w = wsp(z$WALK_NOTR, z$WS, z$DENOM),
    r_lpa = sp(z$WALK_NOTR, z$LPA), r_walk_dens = pcor(z$WALK_NOTR, z$WS, z$D1B))))
  R[!is.na(R$r_ws) & !is.na(R$r_ws_w), ]
}

summarise <- function(R, grid, B = 2000) {
  set.seed(1)
  bt <- replicate(B, { z <- R[sample(nrow(R), replace = TRUE), ]
                       c(comb(z$r_ws, z$n), comb(z$r_ws_w, z$commuters), comb(z$r_walk_dens, z$n)) })
  big <- R[R$n >= 100, ]
  S <- data.frame(
    grid = grid,
    measure = c("walkability ~ walk share", "walkability ~ walk share, commuter-weighted",
                "walkability ~ walk share, density held constant"),
    r  = c(comb(R$r_ws, R$n), comb(R$r_ws_w, R$commuters), comb(R$r_walk_dens, R$n)),
    lo = apply(bt, 1, quantile, .025), hi = apply(bt, 1, quantile, .975),
    regions = nrow(R), zctas = sum(R$n), large = nrow(big),
    positive_large = c(sum(big$r_ws > 0), sum(big$r_ws_w > 0), sum(big$r_walk_dens > 0, na.rm = TRUE)))
  cat(sprintf("\n[%s] regions: %d, ZCTAs: %d, regions with 100+ ZCTAs: %d\n", grid, nrow(R), sum(R$n), nrow(big)))
  for (i in seq_len(nrow(S)))
    cat(sprintf("  %-50s %+.3f  95%% %+.3f to %+.3f  | positive in %d of %d large\n",
                S$measure[i], S$r[i], S$lo[i], S$hi[i], S$positive_large[i], nrow(big)))
  cat(sprintf("  inactivity, same ZCTAs: %+.3f\n", comb(R$r_lpa, R$n)))
  S
}

orig  <- regions(paste(floor(u$LAT), floor(u$LON)))
shift <- regions(paste(floor(u$LAT + 0.5), floor(u$LON + 0.5)))
S <- rbind(summarise(orig, "original"), summarise(shift, "shifted half a degree"))

write.csv(shift, "output/regions_shifted.csv", row.names = FALSE)
write.csv(S, "output/shifted_grid.csv", row.names = FALSE)

s <- S[S$grid != "original", ]
cat(sprintf("\nShifted grid: interval excludes zero: %s | density-held link above +0.10: %s\n",
            s$lo[1] > 0 && s$lo[2] > 0, s$lo[3] > 0.10))
cat("\nShifted regions holding New York City:\n")
print(shift[shift$CELL %in% c("40 -74", "41 -74"), c("CELL", "n", "r_ws")], row.names = FALSE)
