# 02_falsification_test.R -- the test named in the proposal (11 Nov):
#
#   "I would know I was wrong if the combined within-region rank correlation between
#    walkability and walk share had a 95% interval (resampling whole regions) that
#    includes zero, or were positive in fewer than 30 of the 40 regions with 100+ ZCTAs."
#
# Run from the capstone folder (needs 01_get_acs.R's CSV and stage2/stage5 outputs):
#     setwd("C:/Users/eaton/Documents/shaoeaton_capstone")
#     source("scripts/02_falsification_test.R")
#
# Choices, all carried over from the proposal or from A4/A5:
#   Walkability  the National Walkability Index without its transit third (WALK_NOTR),
#                built exactly as in A4's a3_decision_checks.R, aggregated to ZCTAs with
#                the pipeline's population x land-share weights.
#   Walk share   B08301_019E / (B08301_001E - B08301_021E): walkers over commuters who did
#                not work from home. ZCTAs with no such commuters have no walk share.
#   Regions      A5's 1 x 1 degree grid cells, here kept if they hold 20+ ZCTAs with a
#                usable walk share (so every region has 20+ points in the test).
#   Combining    each region's Spearman r, averaged with ZCTA counts as weights (A5's
#                method); and a commuter-weighted version (weighted rank correlation inside
#                each region, regions weighted by commuters), which the proposal names as
#                the plan ("weighted by commuters").
#   Interval     2,000 resamples of whole regions.
#   Reliability  rerun on ZCTAs whose walk count has CV <= 0.30, CV = (MOE / 1.645) / est.
#
# Reference result from an independent Python run on the same files (scripts/checks/
# ftest.py, 1 Dec). Counts and point estimates should match exactly; intervals can differ
# in the third decimal because the random resamples differ:
#   usable ZCTAs 27,712 | regions 437 (23,912 ZCTAs)
#   combined r +0.284 (95% +0.258 to +0.306) | commuter-weighted +0.289 (+0.225 to +0.337)
#   inactivity on the same ZCTAs -0.086 | regions with 100+ ZCTAs: 40, positive 39 (38 weighted)
#   regions with 20+ reliable ZCTAs: 27 | reliable-only combined r +0.234 (+0.036 to +0.395)
#
# Writes output/walkshare_zcta.csv (one row per usable ZCTA) and output/regions_walkshare.csv
# (one row per region: both within-region links, for the headline chart).

for (f in c("00_config", "utils", "04_resolve_key")) source(file.path("pipeline", paste0(f, ".R")))
dir.create("output", showWarnings = FALSE)

# ---- 1. Transit-free walkability by ZCTA (A4 a3_decision_checks.R, lines 11-33) ----
sld <- as.data.frame(readRDS("pipeline/output/stage2_sld_clean.rds"))
fin <- as.data.frame(readRDS("pipeline/output/stage5_final.rds"))
xw  <- read_crosswalk(cfg)$data
xw  <- xw[!is.na(xw$ZCTA) & !is.na(xw$SHARE), ]

num <- function(v) suppressWarnings(as.numeric(v))
b <- sld[, c("GEOID_BG", "TOTPOP", "NATWALKIND", "D2A_RANKED", "D2B_RANKED", "D3B_RANKED")]
for (v in names(b)[-1]) b[[v]] <- num(b[[v]])
pc <- merge(b, xw[, c("BG", "ZCTA", "SHARE")], by.x = "GEOID_BG", by.y = "BG")
pc$WALK_NOTR <- (pc$D3B_RANKED / 3 + pc$D2B_RANKED / 6 + pc$D2A_RANKED / 6) * 1.5

agg <- function(w, v) {
  w[is.na(w)] <- 0
  zero <- names(which(tapply(w, pc$ZCTA, sum) == 0))
  w[pc$ZCTA %in% zero] <- pc$SHARE[pc$ZCTA %in% zero]
  ok <- !is.na(pc[[v]])
  tapply(w[ok] * pc[[v]][ok], pc$ZCTA[ok], sum) / tapply(w[ok], pc$ZCTA[ok], sum)
}

s <- fin[fin$HAS_OUTCOME & !is.na(fin$LPA) & !is.na(fin$NATWALKIND) & fin$NATWALKIND_COV >= 0.5, ]
rep_diff <- max(abs(as.numeric(agg(pc$TOTPOP * pc$SHARE, "NATWALKIND")[s$ZCTA]) - s$NATWALKIND), na.rm = TRUE)
cat(sprintf("Replication: largest |re-aggregated - pipeline NATWALKIND| = %.2g (should be ~0)\n", rep_diff))
s$WALK_NOTR <- as.numeric(agg(pc$TOTPOP * pc$SHARE, "WALK_NOTR")[s$ZCTA])

# ---- 2. Walk share from ACS B08301 ----
acs <- read.csv("data/acs2024_b08301_zcta.csv", colClasses = c(ZCTA = "character"))
acs$DENOM <- acs$B08301_001E - acs$B08301_021E
acs$WS    <- ifelse(acs$DENOM > 0, acs$B08301_019E / acs$DENOM, NA)
acs$CV    <- ifelse(acs$B08301_019E > 0, (acs$B08301_019M / 1.645) / acs$B08301_019E, NA)

d <- merge(s, acs[, c("ZCTA", "DENOM", "WS", "CV")], by = "ZCTA")
u <- d[!is.na(d$WS), ]
u$CELL <- paste(floor(u$LAT), floor(u$LON))
sp <- function(a, b) suppressWarnings(cor(a, b, method = "spearman"))
cat(sprintf("Usable ZCTAs: %d | national Spearman, WALK_NOTR vs walk share %+.3f (NATWALKIND %+.3f)\n",
            nrow(u), sp(u$WALK_NOTR, u$WS), sp(u$NATWALKIND, u$WS)))
write.csv(u[, c("ZCTA", "CELL", "LAT", "LON", "WALK_NOTR", "NATWALKIND", "D1B", "LPA", "WS", "DENOM", "CV")],
          "output/walkshare_zcta.csv", row.names = FALSE)

# ---- 3. Within-region links ----
wsp <- function(x, y, w) {                 # rank correlation with weights on each point
  rx <- rank(x); ry <- rank(y); mx <- sum(w * rx) / sum(w); my <- sum(w * ry) / sum(w)
  sum(w * (rx - mx) * (ry - my)) / sqrt(sum(w * (rx - mx)^2) * sum(w * (ry - my)^2))
}
regions <- function(x, minn = 20) {
  nc <- table(x$CELL); k <- x[x$CELL %in% names(nc)[nc >= minn], ]
  do.call(rbind, lapply(split(k, k$CELL), function(z) data.frame(
    CELL = z$CELL[1], n = nrow(z), commuters = sum(z$DENOM),
    r_ws = sp(z$WALK_NOTR, z$WS), r_ws_w = wsp(z$WALK_NOTR, z$WS, z$DENOM),
    r_lpa = sp(z$WALK_NOTR, z$LPA))))
}
report <- function(R, label, B = 2000) {
  R <- R[!is.na(R$r_ws) & !is.na(R$r_ws_w), ]
  comb <- function(r, w) sum(r * w) / sum(w)
  set.seed(1)
  bt <- replicate(B, { z <- R[sample(nrow(R), replace = TRUE), ]
                       c(comb(z$r_ws, z$n), comb(z$r_ws_w, z$commuters)) })
  big <- R[R$n >= 100, ]
  cat(sprintf("\n[%s] regions: %d, ZCTAs: %d\n", label, nrow(R), sum(R$n)))
  cat(sprintf("  combined within-region r, walk share, by ZCTA count: %+.3f  95%% %+.3f to %+.3f\n",
              comb(R$r_ws, R$n), quantile(bt[1, ], .025), quantile(bt[1, ], .975)))
  cat(sprintf("  combined, commuter-weighted:                       %+.3f  95%% %+.3f to %+.3f\n",
              comb(R$r_ws_w, R$commuters), quantile(bt[2, ], .025), quantile(bt[2, ], .975)))
  cat(sprintf("  combined within-region r, inactivity (same ZCTAs): %+.3f\n",
              comb(R$r_lpa[!is.na(R$r_lpa)], R$n[!is.na(R$r_lpa)])))
  cat(sprintf("  regions with 100+ ZCTAs: %d | positive: %d (commuter-weighted: %d)\n",
              nrow(big), sum(big$r_ws > 0), sum(big$r_ws_w > 0)))
  lo <- min(quantile(bt[1, ], .025), quantile(bt[2, ], .025))
  if (nrow(big) >= 40)
    cat(sprintf("  Proposal test: interval excludes zero: %s | positive in 30+ of the 40: %s\n",
                lo > 0, sum(big$r_ws > 0) >= 30 && sum(big$r_ws_w > 0) >= 30))
  invisible(R)
}

R <- report(regions(u), "all usable ZCTAs, regions with 20+")
write.csv(R, "output/regions_walkshare.csv", row.names = FALSE)

rel <- u[!is.na(u$CV) & u$CV <= 0.30, ]
cat(sprintf("\nRegions keeping 20+ reliable ZCTAs: %d of %d\n",
            sum(table(rel$CELL) >= 20), nrow(R)))
if (sum(table(rel$CELL) >= 20) >= 3) report(regions(rel), "reliable ZCTAs only (CV <= 0.30)")
