# a3_decision_checks.R -- tests three A3 cleaning decisions against the A4 headline
# (Spearman of NATWALKIND with LPA, overall and within 20 density bins).
#
#     setwd("C:/Users/eaton/Documents/a3_rerun_fixed")
#     source("C:/Users/eaton/Documents/shaoeaton_A4/pipeline/analysis/a3_decision_checks.R")
#
# Decision 25: population x land-share weights      -> re-aggregate with other weights
# Decision 24: -99999 set to NA in D4A               -> how NATWALKIND itself treats "no transit data"
# Decision 27/32: 2020 crosswalk on 2019 block groups -> does the headline vary with state crosswalk loss?

for (f in c("00_config", "utils", "04_resolve_key")) source(file.path("pipeline", paste0(f, ".R")))
sld <- as.data.frame(readRDS("pipeline/output/stage2_sld_clean.rds"))
fin <- as.data.frame(readRDS("pipeline/output/stage5_final.rds"))
xw  <- read_crosswalk(cfg)$data
xw  <- xw[!is.na(xw$ZCTA) & !is.na(xw$SHARE), ]

num <- function(v) suppressWarnings(as.numeric(v))
keep <- c("GEOID_BG", "STATEFP", "TOTPOP", "NATWALKIND", "D2A_RANKED", "D2B_RANKED",
          "D3B_RANKED", "D4A_RANKED", "NO_TRANSIT_D4A")
b <- sld[, keep]
for (v in c("TOTPOP", "NATWALKIND", "D2A_RANKED", "D2B_RANKED", "D3B_RANKED", "D4A_RANKED")) b[[v]] <- num(b[[v]])
pc <- merge(b, xw[, c("BG", "ZCTA", "SHARE")], by.x = "GEOID_BG", by.y = "BG")
# The walkability index with its transit third removed, rescaled to roughly the same 1-20 range.
pc$WALK_NOTR <- (pc$D3B_RANKED / 3 + pc$D2B_RANKED / 6 + pc$D2A_RANKED / 6) * 1.5

# ZCTA-level weighted mean, with the same area fallback as 05_aggregate_join.R.
agg <- function(w, v) {
  w[is.na(w)] <- 0
  zero <- names(which(tapply(w, pc$ZCTA, sum) == 0))
  w[pc$ZCTA %in% zero] <- pc$SHARE[pc$ZCTA %in% zero]
  ok <- !is.na(pc[[v]])
  tapply(w[ok] * pc[[v]][ok], pc$ZCTA[ok], sum) / tapply(w[ok], pc$ZCTA[ok], sum)
}

s <- fin[fin$HAS_OUTCOME & !is.na(fin$LPA) & !is.na(fin$NATWALKIND) & fin$NATWALKIND_COV >= 0.5, ]
sp <- function(a, b) cor(a, b, method = "spearman", use = "complete.obs")
within20 <- function(x, y, dens) {
  ok <- !is.na(x) & !is.na(y) & !is.na(dens)
  bin <- cut(rank(dens[ok], ties.method = "first"), 20, labels = FALSE)
  r <- tapply(seq_along(bin), bin, function(i) sp(x[ok][i], y[ok][i]))
  n <- tabulate(bin, 20)
  sum(r * n, na.rm = TRUE) / sum(n[!is.na(r)])
}
row <- function(label, w) cat(sprintf("  %-34s overall %+.3f | within density %+.3f\n",
                                      label, sp(w, s$LPA), within20(w, s$LPA, s$D1B)))

walk_pop <- agg(pc$TOTPOP * pc$SHARE, "NATWALKIND")[s$ZCTA]
cat("Replication: largest |re-aggregated - pipeline NATWALKIND| =",
    signif(max(abs(walk_pop - s$NATWALKIND), na.rm = TRUE), 3), "(should be ~0)\n")

cat("\n--- Decision 25: weighting\n")
row("population x land share (A3)", walk_pop)
row("land share only", agg(pc$SHARE, "NATWALKIND")[s$ZCTA])
row("unweighted pieces", agg(rep(1, nrow(pc)), "NATWALKIND")[s$ZCTA])

cat("\n--- Decision 24: the -99999 code inside NATWALKIND\n")
nt <- sld$NO_TRANSIT_D4A %in% TRUE
cat("  D4A_RANKED among no-transit block groups:\n"); print(head(sort(table(num(sld$D4A_RANKED[nt])), decreasing = TRUE), 3))
cat(sprintf("  mean NATWALKIND: no-transit %.2f | with transit %.2f\n",
            mean(num(sld$NATWALKIND[nt])), mean(num(sld$NATWALKIND[!nt]))))
row("index without transit term", agg(pc$TOTPOP * pc$SHARE, "WALK_NOTR")[s$ZCTA])
x <- s[s$SHARE_NO_TRANSIT >= 0.99, ]
cat(sprintf("  ZCTAs with no transit data at all (n = %d): overall %+.3f | within density %+.3f\n",
            nrow(x), sp(x$NATWALKIND, x$LPA), within20(x$NATWALKIND, x$LPA, x$D1B)))

cat("\n--- Decision 27/32: crosswalk loss by state\n")
placed <- sld$GEOID_BG %in% xw$BG
pop <- num(sld$TOTPOP)
loss <- tapply(pop * !placed, sld$STATEFP, sum) / tapply(pop, sld$STATEFP, sum)
cat("  states losing the most population:\n"); print(round(head(sort(loss, decreasing = TRUE), 8), 3))
# Each ZCTA's state = the state of its most populous block-group piece.
pc <- pc[order(pc$ZCTA, -pc$TOTPOP), ]
zstate <- pc$STATEFP[!duplicated(pc$ZCTA)]; names(zstate) <- pc$ZCTA[!duplicated(pc$ZCTA)]
s$LOSS <- loss[as.character(zstate[s$ZCTA])]
for (g in list(c(0, .15), c(.15, .30), c(.30, 1.01))) {
  x <- s[!is.na(s$LOSS) & s$LOSS >= g[1] & s$LOSS < g[2], ]
  cat(sprintf("  states losing %2.0f-%3.0f%% of population: n = %5d ZCTAs | overall %+.3f | within density %+.3f\n",
              100 * g[1], min(100, 100 * g[2]), nrow(x), sp(x$NATWALKIND, x$LPA), within20(x$NATWALKIND, x$LPA, x$D1B)))
}
