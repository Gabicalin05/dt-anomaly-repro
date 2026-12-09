# R/snowball_openalex.R
# Reproducible backward + forward citation searching via OpenAlex
suppressPackageStartupMessages({
  library(openalexR)
  library(dplyr)
})

dir.create("outputs/tables", recursive = TRUE, showWarnings = FALSE)

seed_dois <- c(
  "10.1093/jcde/qwad024",          # Park et al. (2023)
  "10.3390/electronics13193941",   # El-Hajj (2024)
  "10.1109/access.2024.3434630",   # Itani & Sharafeddine (2024)
  "10.3390/app16020645",           # Badoi et al. (2026)
  "10.1109/jiot.2026.3680990",     # Tanveer et al. (2026)
  "10.1080/0951192x.2023.2278108", # Cutrona et al. (2024)
  "10.1109/tii.2020.3019788",      # Castellani et al. (2021)
  "10.1109/mcomstd.2026.3660106",  # Hussain et al. (2026)
  "10.3390/app13031891",           # Lian et al. (2023)
  "10.1016/j.engappai.2025.113017",# Shang et al. (2026)
  "10.3390/app15063166",           # Mikolajewska et al. (2025)
  "10.1016/j.aei.2024.102513",     # Qin et al. (2024)
  "10.1016/j.compind.2022.103807", # Hu, Wang & Chu (2023)
  "10.1109/tii.2025.3552655",      # Fan et al. (2025)
  "10.3390/app14020898",           # Ucar et al. (2024)
  "10.1109/tii.2023.3246983",      # De Benedictis et al. (2023)
  "10.3390/fi16070239",            # Gupta et al. (2024)
  "10.1016/j.ress.2023.109404",    # Sun et al. (2023)
  "10.1109/jsac.2023.3310098",     # Hu et al. (2023)
  "10.3390/machines10050388"       # Cheng et al. (2022)
)

get_chr <- function(x, field) if (is.null(x[[field]])) NA_character_ else as.character(x[[field]])
get_int <- function(x, field) if (is.null(x[[field]])) NA_integer_ else as.integer(x[[field]])

extract_df <- function(raw_list, direction) {
  if (is.null(raw_list) || length(raw_list) == 0) return(data.frame())
  data.frame(
    direction      = direction,
    openalex_id    = vapply(raw_list, get_chr, character(1), "id"),
    doi            = vapply(raw_list, get_chr, character(1), "doi"),
    title          = vapply(raw_list, get_chr, character(1), "display_name"),
    year           = vapply(raw_list, get_int, integer(1),   "publication_year"),
    cited_by_count = vapply(raw_list, get_int, integer(1),   "cited_by_count"),
    stringsAsFactors = FALSE
  )
}

# Fetch seeds
seeds <- oa_fetch(entity = "works", doi = seed_dois, output = "list", verbose = FALSE)
seed_ids <- sub("^https://openalex.org/", "", unique(vapply(seeds, get_chr, character(1), "id")))

# Backward references
ref_ids <- unique(unlist(lapply(seeds, function(x) x$referenced_works)))
ref_ids <- sub("^https://openalex.org/", "", ref_ids)
cat("Seeds matched:", length(seeds), "| Unique backward refs:", length(ref_ids), "\n")

batches <- split(ref_ids, ceiling(seq_along(ref_ids) / 50))
back_list <- lapply(seq_along(batches), function(i) {
  Sys.sleep(0.1)
  tryCatch(
    oa_fetch(entity = "works", identifier = batches[[i]], output = "list", verbose = FALSE),
    error = function(e) { message("Batch ", i, " skipped: ", e$message); list() }
  )
})
df_back <- bind_rows(lapply(back_list, extract_df, direction = "backward"))

# Forward citations
fwd_list <- lapply(seed_ids, function(sid) {
  Sys.sleep(0.1)
  tryCatch(
    oa_fetch(entity = "works", cites = sid, output = "list", verbose = FALSE),
    error = function(e) list()
  )
})
df_fwd <- bind_rows(lapply(fwd_list, extract_df, direction = "forward"))
cat("Backward fetched:", nrow(df_back), "| Forward fetched:", nrow(df_fwd), "\n")

# Combine, deduplicate, and filter by topic keywords
candidates <- bind_rows(df_back, df_fwd) |>
  distinct(openalex_id, .keep_all = TRUE) |>
  filter(grepl("digital twin|time series|time-series|anomaly|benchmark|generative|wldt",
               title, ignore.case = TRUE)) |>
  arrange(desc(cited_by_count))

write.csv(candidates, "outputs/tables/snowball_candidates.csv", row.names = FALSE)
cat("Saved", nrow(candidates), "filtered candidates to outputs/tables/snowball_candidates.csv\n")

# 5. Check which of the 6 foundational works appear in the OpenAlex citation graph
targets <- c(
  TimeGAN  = "time-series generative adversarial|timegan",
  WLDT     = "wldt|general purpose library to build iot digital twin",
  GenIAS   = "genias|instantiating anomalies",
  WuKeogh  = "benchmarks are flawed|illusion of progress",
  TSGBench = "tsgbench|time series generation benchmark",
  Somers   = "digital-twin-based testing for cyber-physical systems"
)
for (nm in names(targets)) {
  hits <- sum(grepl(targets[[nm]], candidates$title, ignore.case = TRUE))
  cat(sprintf("  %-10s: %d match(es)\n", nm, hits))
}