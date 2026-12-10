# run_all.R -- runs the whole analysis, then checks the headline numbers.
#
# Start R in the capstone folder (in RStudio: open the folder as a project), then:
#     source("run_all.R")
# Takes a few minutes. Runs scripts 02-06 in order, then compares nine headline numbers in output/
# with the published ones and prints PASS or FAIL for each. To redraw the charts and rebuild the
# page afterwards:  python make_page.py
#
# 01_get_acs.R (re-downloading the ACS file) is not run: the file is included in data/ and the
# download needs a Census API key.

if (!file.exists("scripts/02_falsification_test.R"))
  stop("Start R in the capstone folder (the one holding run_all.R), or setwd() to it, then try again.")

steps <- c("02_falsification_test.R", "03_robustness.R", "04_shifted_grid.R", "05_new_york.R", "06_join.R")
for (s in steps) {
  cat("\n================", s, "================\n")
  source(file.path("scripts", s))
}

# ---- Check the headline numbers against the published ones ----
R <- read.csv("output/regions_walkshare.csv")
D <- read.csv("output/density_check.csv")
S <- read.csv("output/shifted_grid.csv")
N <- read.csv("output/new_york.csv")
W <- read.csv("output/walk_transit_national.csv")
sh <- S[S$grid != "original" & S$measure == "walkability ~ walk share", ]

checks <- list(
  list("Regions with 20+ ZCTAs",                    nrow(R),                                    437),
  list("Combined link, walkability ~ walk share",   sum(R$r_ws * R$n) / sum(R$n),               0.284),
  list("Large regions positive (of 40)",            sum(R$n >= 100 & R$r_ws > 0),               39),
  list("Density held constant",                     D$r[D$measure == "walkability ~ walk share, density held constant"], 0.142),
  list("Shifted grid, combined link",               sh$r,                                       0.279),
  list("Shifted grid, large regions positive",      sh$positive_large,                          36),
  list("New York cell, walk share",                 N$r[N$outcome == "walk share"],             -0.367),
  list("Walk-plus-transit, nationally",             W$r,                                        0.328),
  list("Walk-plus-transit, large regions positive", W$positive_large,                           39)
)

cat("\n================ Headline numbers ================\n")
fails <- 0
for (ch in checks) {
  got <- round(ch[[2]], 3); ok <- isTRUE(all.equal(got, ch[[3]]))
  if (!ok) fails <- fails + 1
  cat(sprintf("  %-4s %-44s got %8s   expected %8s\n", if (ok) "PASS" else "FAIL", ch[[1]],
              format(got), format(ch[[3]])))
}
cat(if (fails == 0) sprintf("\nAll %d checks passed. Next: python make_page.py\n", length(checks))
    else sprintf("\n%d of %d checks FAILED. See REPRODUCE.md, 'If something goes wrong'.\n", fails, length(checks)))
