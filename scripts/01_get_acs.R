# 01_get_acs.R -- pulls ACS 2020-2024 5-year table B08301 (Means of Transportation
# to Work) for every ZCTA from the Census API, and writes data/acs2024_b08301_zcta.csv.
#
# Rewritten 1 Dec 2026 to replace count_b08301.R, which made the original file and
# was not saved. Output format matches that file: ZCTA (5-character text), then
# B08301_001E, B08301_001M, ... B08301_021E, B08301_021M as whole numbers, sorted by ZCTA.
#
# Run once, from the capstone folder:
#     setwd("C:/Users/eaton/Documents/shaoeaton_capstone")
#     source("scripts/01_get_acs.R")
#
# Needs: the jsonlite package, and a Census API key in the CENSUS_API_KEY environment
# variable. To set it permanently, put this line in C:/Users/eaton/Documents/.Renviron
# (no quotes) and restart R:
#     CENSUS_API_KEY=your_key
#
# If data/acs2024_b08301_zcta.csv already exists, the script does NOT overwrite it.
# It compares the new pull with it and reports any differences; if there are any, the
# new pull goes to data/acs2024_b08301_zcta_new.csv.

OUT  <- "data/acs2024_b08301_zcta.csv"
YEAR <- 2024                          # 2024 ACS 5-year = 2020-2024

key <- Sys.getenv("CENSUS_API_KEY")
if (!nzchar(key) || key == "your_key_here")
  stop("CENSUS_API_KEY is not set. See the header of this script.", call. = FALSE)
if (!requireNamespace("jsonlite", quietly = TRUE))
  stop("Install jsonlite first: install.packages(\"jsonlite\")", call. = FALSE)

# Estimate and margin for lines 001-021, interleaved: 001E, 001M, 002E, 002M, ...
# 42 variables, under the API's limit of 50 per request.
vars <- as.vector(rbind(sprintf("B08301_%03dE", 1:21), sprintf("B08301_%03dM", 1:21)))

api <- sprintf("https://api.census.gov/data/%d/acs/acs5?get=%s&for=%s&key=%s",
               YEAR, paste(vars, collapse = ","),
               "zip%20code%20tabulation%20area:*", key)

# The key is part of the URL, so errors below never print the URL itself.
txt <- tryCatch(paste(readLines(api, warn = FALSE), collapse = ""),
                error = function(e) stop("Census API request failed: ", conditionMessage(e),
                                         call. = FALSE))
if (!startsWith(txt, "["))
  stop("The Census API did not return data (often a bad or unactivated key). It said: ",
       substr(gsub("<[^>]+>", " ", txt), 1, 300), call. = FALSE)

m  <- jsonlite::fromJSON(txt)          # character matrix; first row is the header
df <- as.data.frame(m[-1, , drop = FALSE], stringsAsFactors = FALSE)
names(df) <- m[1, ]
names(df)[names(df) == "zip code tabulation area"] <- "ZCTA"
df <- df[, c("ZCTA", vars)]
for (v in vars) df[[v]] <- as.integer(df[[v]])

# The API marks unavailable values with large negative codes (-666666666 and similar).
# The original file had none. If any appear, they become NA and are reported.
special <- vapply(vars, function(v) sum(df[[v]] < 0, na.rm = TRUE), integer(1))
if (any(special > 0)) {
  cat("Special-value codes set to NA:\n"); print(special[special > 0])
  for (v in vars) df[[v]][!is.na(df[[v]]) & df[[v]] < 0] <- NA
}

df <- df[order(df$ZCTA), ]
rownames(df) <- NULL
cat(sprintf("Pulled %d ZCTAs x %d variables (ACS %d-%d 5-year, B08301)\n",
            nrow(df), length(vars), YEAR - 4, YEAR))

dir.create(dirname(OUT), showWarnings = FALSE, recursive = TRUE)
if (!file.exists(OUT)) {
  write.csv(df, OUT, row.names = FALSE)
  cat("Wrote", OUT, "\n")
} else {
  old <- read.csv(OUT, colClasses = c(ZCTA = "character"))
  same_shape <- identical(dim(old), dim(df)) && identical(names(old), names(df))
  same_zctas <- same_shape && identical(old$ZCTA, df$ZCTA)
  n_diff <- if (same_zctas) sum(as.matrix(old[, vars]) != as.matrix(df[, vars]), na.rm = TRUE) +
                            sum(is.na(as.matrix(old[, vars])) != is.na(as.matrix(df[, vars])))
            else NA
  if (isTRUE(n_diff == 0)) {
    cat("Matches the existing", OUT, "in every cell. File left as it was.\n")
  } else {
    alt <- sub("\\.csv$", "_new.csv", OUT)
    write.csv(df, alt, row.names = FALSE)
    cat("Differs from the existing", OUT, "\n",
        " rows old/new:", nrow(old), "/", nrow(df),
        "| same columns:", same_shape, "| same ZCTAs:", same_zctas,
        "| differing cells:", n_diff, "\n",
        " New pull written to", alt, "; the existing file was not changed.\n")
  }
}
