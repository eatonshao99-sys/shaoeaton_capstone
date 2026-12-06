# 04_resolve_key.R -- STAGE 4: connect block groups (SLD) to ZCTAs (PLACES).
#
# The two datasets share no key (profile.md: the two datasets share no key), so this stage reads the Census 2020
# ZCTA-to-tabulation-block relationship file (Census publishes no ZCTA-to-block-group file;
# a block group is the first 12 digits of a block ID), collapses it to block group x ZCTA
# pieces, and reports, state by state, how well it covers SLD.
# It does NOT drop or fuzzy-match anything: block groups the crosswalk cannot place
# are listed in output/unmatched_block_groups.csv, so a vintage mismatch (SLD uses
# 2010-style block groups; a 2020 crosswalk has more of them) shows up as a number,
# not as silently missing rows.

read_crosswalk <- function(cfg) {
  p <- cfg$paths$xwalk
  if (is.null(p) || !file.exists(p))
    stop("Crosswalk not found at '", p, "'. Download the Census 2020 ZCTA-to-tabulation-block ",
         "relationship file and save it there (see the README), or edit cfg$paths$xwalk.", call. = FALSE)
  xc <- cfg$xwalk
  wcol <- if (is.null(xc$weight_col)) xc$area_part else xc$weight_col
  need <- c(xc$zcta, xc$bg, wcol)
  # Read only the columns needed: the national block file has millions of rows.
  header <- names(utils::read.delim(p, sep = xc$sep, nrows = 1, check.names = FALSE, quote = "",
                                    comment.char = "", fileEncoding = "UTF-8-BOM"))
  miss <- setdiff(need, header)
  if (length(miss))
    stop("Crosswalk is missing column(s): ", paste(miss, collapse = ", "),
         ". Columns found: ", paste(header, collapse = ", "), call. = FALSE)
  cc <- ifelse(header %in% need, "character", "NULL")
  x <- utils::read.delim(p, sep = xc$sep, colClasses = cc, na.strings = character(0),
                         check.names = FALSE, quote = "", comment.char = "",
                         stringsAsFactors = FALSE, fileEncoding = "UTF-8-BOM")
  n_file <- nrow(x)

  # Block-level file: the first 12 digits of a 15-digit block ID are its block group.
  width <- if (isTRUE(xc$bg_is_block)) 15 else 12
  id    <- pad_id(x[[xc$bg]], width)
  keep  <- !is.na(id)
  x     <- x[keep, , drop = FALSE]
  id    <- id[keep]
  bgid  <- substr(id, 1, 12)
  zc    <- pad_id(x[[xc$zcta]], 5)            # NA = part of a block group in no ZCTA

  if (is.null(xc$weight_col)) {
    area <- num(x[[xc$area_part]]); area[is.na(area)] <- 0
    # Collapse blocks to block-group x ZCTA pieces by summing land area.
    key  <- paste(bgid, ifelse(is.na(zc), "", zc), sep = "|")
    sums <- rowsum(area, key)
    k    <- strsplit(rownames(sums), "|", fixed = TRUE)
    bg2  <- vapply(k, `[`, character(1), 1)
    zc2  <- vapply(k, function(z) if (length(z) > 1 && nzchar(z[2])) z[2] else NA_character_, character(1))
    a2   <- as.numeric(sums[, 1])
    # Share of each block group's land that lies in each ZCTA. The denominator
    # includes pieces that belong to no ZCTA, so the missing share stays visible.
    tot   <- ave(a2, bg2, FUN = sum)
    share <- ifelse(tot > 0, a2 / tot, NA_real_)
    xw <- data.frame(BG = bg2, ZCTA = zc2, SHARE = share, stringsAsFactors = FALSE)
  } else {
    xw <- data.frame(BG = bgid, ZCTA = zc, SHARE = num(x[[xc$weight_col]]), stringsAsFactors = FALSE)
  }

  rep <- data.frame(
    check = c("crosswalk_rows_in_file", "block_group_x_zcta_pieces", "block_groups_in_crosswalk",
              "zctas_in_crosswalk", "pieces_with_no_zcta", "pieces_with_missing_share"),
    value = c(n_file, nrow(xw), length(unique(xw$BG)), length(unique(xw$ZCTA[!is.na(xw$ZCTA)])),
              sum(is.na(xw$ZCTA)), sum(is.na(xw$SHARE))),
    stringsAsFactors = FALSE)
  log_msg("Crosswalk read:", n_file, "rows ->", nrow(xw), "block-group pieces,",
          length(unique(xw$BG)), "block groups")
  list(data = xw, report = rep)
}

resolve_key <- function(sld, xw) {
  bg_with_zcta <- unique(xw$BG[!is.na(xw$ZCTA)])
  has_zcta <- !is.na(sld$GEOID_BG) & sld$GEOID_BG %in% bg_with_zcta

  stf   <- as.integer(sld$STATEFP)
  lv    <- sort(unique(stf))
  n_bg  <- as.integer(table(factor(stf, levels = lv)))
  n_hit <- as.integer(table(factor(stf[has_zcta], levels = lv)))
  by_state <- data.frame(STATEFP = lv, n_bg = n_bg, n_with_zcta = n_hit,
                         share_with_zcta = n_hit / n_bg)

  unmatched <- sld[!has_zcta, intersect(c("GEOID_BG", "STATEFP", "TOTPOP", "TERRITORY"), names(sld)),
                   drop = FALSE]
  pop_unmatched <- if ("TOTPOP" %in% names(sld)) sum(sld$TOTPOP[!has_zcta], na.rm = TRUE) /
                     sum(sld$TOTPOP, na.rm = TRUE) else NA_real_
  summary <- data.frame(
    check = c("sld_block_groups", "sld_bg_with_zcta", "sld_bg_unmatched",
              "share_of_sld_population_unmatched", "crosswalk_bgs_not_in_sld"),
    value = c(nrow(sld), sum(has_zcta), sum(!has_zcta), pop_unmatched,
              length(setdiff(unique(xw$BG), sld$GEOID_BG))),
    stringsAsFactors = FALSE)
  log_msg("Key resolved:", sum(has_zcta), "of", nrow(sld), "block groups placed in a ZCTA")
  list(has_zcta = has_zcta, by_state = by_state, unmatched = unmatched, summary = summary)
}
