# utils.R -- small helpers shared by every stage. Base R only.

log_msg <- function(...) cat(format(Sys.time(), "%H:%M:%S"), "-", ..., "\n")

# Text -> number. Strips thousands commas ("14,019"); blanks become NA.
num <- function(x) suppressWarnings(as.numeric(gsub(",", "", trimws(x), fixed = TRUE)))

# Left-pad identifiers with zeros to a fixed width; blanks stay NA.
pad_id <- function(x, width) {
  x <- trimws(x)
  ifelse(is.na(x) | x == "", NA_character_,
         paste0(strrep("0", pmax(0, width - nchar(x))), x))
}

# Read a CSV with EVERY column as text, so IDs keep leading zeros and nothing is
# silently coerced. Uses data.table::fread when installed (much faster).
read_text_csv <- function(path, nrows = Inf) {
  if (!file.exists(path)) stop("File not found: ", path, call. = FALSE)
  if (requireNamespace("data.table", quietly = TRUE)) {
    df <- data.table::fread(path, colClasses = "character", na.strings = NULL,
                            nrows = nrows, data.table = FALSE, showProgress = FALSE)
  } else {
    df <- utils::read.csv(path, colClasses = "character", na.strings = character(0),
                          check.names = FALSE, stringsAsFactors = FALSE,
                          comment.char = "", nrows = if (is.finite(nrows)) nrows else -1)
  }
  df
}

write_report <- function(df, name, cfg) {
  dir.create(cfg$paths$out_dir, showWarnings = FALSE, recursive = TRUE)
  utils::write.csv(df, file.path(cfg$paths$out_dir, name), row.names = FALSE)
  invisible(df)
}
