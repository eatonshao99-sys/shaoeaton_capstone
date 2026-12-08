# 06_join.R -- the ACS join in R (the README's "Missing" list: the join was checked in Python only).
#
# Joins ACS 2020-2024 B08301 to the analysis ZCTAs and reproduces every join figure in the
# proposal and the README table. Port of scripts/checks/verify_acs.py, line for line.
#
# Run from the capstone folder (needs stage5_final.rds and the ACS file; no other script first):
#     source("scripts/06_join.R")
#
# Definitions (as in 02): walk share = _019E / (_001E - _021E); walk-count CV = (_019M / 1.645) / _019E;
# work from home = _021E / _001E. Analysis ZCTAs = stage 5 rows with an outcome, LPA, NATWALKIND,
# and NATWALKIND coverage of 0.5 or more.
#
# Expected (Python, 1 Dec; README "ACS join check"): ACS rows 33,772, in 50 states + DC 33,640;
# analysis ZCTAs 28,001, matched 27,999; usable walk share 27,712; Spearman NATWALKIND vs walk
# share +0.290; walk-count CV <= 0.30: 3,128; on the usable set median walk share 1.33%, ZCTAs
# with no walkers 6,538 (6,825 on the matched set); median work from home on the matched set 9.90%. No resampling: every
# figure should match exactly.

fin <- as.data.frame(readRDS("pipeline/output/stage5_final.rds"))
s   <- fin[fin$HAS_OUTCOME & !is.na(fin$LPA) & !is.na(fin$NATWALKIND) & fin$NATWALKIND_COV >= 0.5, ]
acs <- read.csv("data/acs2024_b08301_zcta.csv", colClasses = c(ZCTA = "character"))

st <- as.integer(substr(acs$ZCTA, 1, 3))
cat(sprintf("ACS rows: %d | in 50 states + DC (excluding Puerto Rico, 006-009): %d\n",
            nrow(acs), sum(!(st >= 6 & st <= 9))))

acs$DENOM <- acs$B08301_001E - acs$B08301_021E
acs$WS    <- ifelse(acs$DENOM > 0, acs$B08301_019E / acs$DENOM, NA)
acs$CV    <- ifelse(acs$B08301_019E > 0, (acs$B08301_019M / 1.645) / acs$B08301_019E, NA)
acs$WFH   <- ifelse(acs$B08301_001E > 0, acs$B08301_021E / acs$B08301_001E, NA)

m <- merge(s[, c("ZCTA", "NATWALKIND")], acs, by = "ZCTA", all.x = TRUE)
matched <- !is.na(m$B08301_001E)
u <- m[!is.na(m$WS), ]
cat(sprintf("Analysis ZCTAs: %d | matched: %d | usable walk share: %d\n", nrow(s), sum(matched), nrow(u)))
cat(sprintf("Spearman, NATWALKIND vs walk share: %+.3f\n", cor(u$NATWALKIND, u$WS, method = "spearman")))
cat(sprintf("Median walk share (usable): %.2f%%\n", 100 * median(u$WS)))
cat(sprintf("ZCTAs with no walkers: usable %d | matched %d\n",
            sum(u$B08301_019E == 0), sum(m$B08301_019E[matched] == 0)))
cat(sprintf("Walk-count CV <= 0.30: %d\n", sum(u$CV <= 0.30, na.rm = TRUE)))
cat(sprintf("Median work from home (matched): %.2f%%\n", 100 * median(m$WFH, na.rm = TRUE)))
