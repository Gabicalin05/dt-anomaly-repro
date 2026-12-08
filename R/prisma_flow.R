# Step 4: PRISMA 2020 flow diagram with the PRISMA2020 package (Haddaway et al., 2022)
# Same engine as the Shiny app: https://eshackathon.org/projects/prisma2020/
suppressPackageStartupMessages(library(PRISMA2020))
dir.create("outputs/figures", recursive = TRUE, showWarnings = FALSE)
dir.create("outputs/tables",  recursive = TRUE, showWarnings = FALSE)

tmpl  <- read.csv(system.file("extdata", "PRISMA.csv", package = "PRISMA2020"))
set_n <- function(d, key, val) { d$n[d$data == key] <- val; d }

TA_EXCLUDED <- 0   # <-- records excluded on title/abstract only; set the real split if known
counts <- list(
  database_results           = 1552,
  database_specific_results  = "Scopus, 758; Web of Science, 794",
  duplicates                 = 92,
  excluded_automatic         = 563,
  excluded_other             = 0,
  records_screened           = 897,
  records_excluded           = TA_EXCLUDED,
  dbr_sought_reports         = 897 - TA_EXCLUDED,
  dbr_notretrieved_reports   = 0,
  dbr_assessed               = 897 - TA_EXCLUDED,
  dbr_excluded               = "EC2 static/geometric twin, 46; EC3 offline classifier without generative synthesis or DT-sync evaluation, 743",
  citations_results          = 6,
  other_sought_reports       = 6,
  other_notretrieved_reports = 0,
  other_assessed             = 6,
  new_studies                = 111,
  new_reports                = 111,
  total_studies              = 111,
  total_reports              = 111
)
for (k in names(counts)) tmpl <- set_n(tmpl, k, counts[[k]])
write.csv(tmpl, "outputs/tables/PRISMA_filled.csv", row.names = FALSE)

d <- PRISMA_data(tmpl)
p <- PRISMA_flowdiagram(d, interactive = FALSE, previous = FALSE, other = TRUE)
PRISMA_save(p, filename = "outputs/figures/prisma_flow.png", filetype = "PNG", overwrite = TRUE)
PRISMA_save(p, filename = "outputs/figures/prisma_flow.pdf", filetype = "PDF", overwrite = TRUE)
