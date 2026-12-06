# 00_config.R -- every choice that a reader might want to change lives here.
# Edit the lines marked EDIT; leave the rest unless you know why.

cfg <- list(

  paths = list(
    sld     = "data/EPA_SmartLocationDatabase_V3_Jan_2021_Final.csv",
    places  = "data/PLACES__Local_Data_for_Better_Health,_ZCTA_Data,_2025_release_20261007.csv",
    xwalk   = "data/zcta_blkgrp_pieces.txt",   # made by pipeline/shrink_crosswalk.R
    out_dir = "pipeline/output"
  ),

  # Read only the first N rows of each file while developing; Inf = everything.
  nrows = Inf,

  # SLD codes "no data" as this number in transit and D5 fields (profile.md: the -99999 code).
  sentinel = -99999,

  # State FIPS codes for the 50 states + DC. Anything else in SLD is a territory
  # (profile.md: PLACES excludes the territories): PR 72, GU 66, VI 78, MP 69, AS 60.
  states_50_dc = c(1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20,
                   21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35,
                   36, 37, 38, 39, 40, 41, 42, 44, 45, 46, 47, 48, 49, 50, 51,
                   53, 54, 55, 56),

  # SLD columns that are identifiers or labels and must stay text.
  sld_id_cols = c("GEOID10", "GEOID20", "STATEFP", "COUNTYFP", "TRACTCE",
                  "BLKGRPCE", "CSA", "CSA_NAME", "CBSA", "CBSA_NAME"),

  # SLD indicators to carry to the ZCTA table.   EDIT: placeholders, choose yours.
  sld_vars   = c("NATWALKIND", "D1B", "D2A_EPHHM", "D3B", "D4A", "D4C", "D5AR"),
  weight_var = "TOTPOP",       # population used to weight block groups into a ZCTA

  # PLACES measures to carry.   EDIT: placeholders. NULL = all 40.
  places_measures = c("OBESITY", "DIABETES", "CASTHMA", "MHLTH", "LPA", "BPHIGH"),

  # The seven social-needs measures that are absent for ~19% of ZCTAs (profile.md: social-needs gap).
  hrsn_measures = c("EMOTIONSPT", "FOODINSECU", "FOODSTAMP", "HOUSINSECU",
                    "LACKTRPT", "LONELINESS", "SHUTUTILITY"),

  # Crosswalk. The Census 2020 ZCTA-to-tabulation-block file is too large to work with
  # directly, so pipeline/shrink_crosswalk.R collapses it to block group x ZCTA pieces
  # (data/zcta_blkgrp_pieces.txt), which is what stage 4 reads by default.
  # To read the full block file instead, set paths$xwalk to it, bg = "GEOID_TABBLOCK_20"
  # and bg_is_block = TRUE.
  xwalk = list(
    sep         = "|",
    zcta        = "GEOID_ZCTA5_20",
    bg          = "GEOID_BLKGRP_20",
    bg_is_block = FALSE,            # TRUE if the file holds 15-digit block IDs
    area_part   = "AREALAND_PART",  # land area of the ZCTA/block-group overlap
    weight_col  = NULL              # or a column that is already a 0-1 share
  )
)
