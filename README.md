# Reproducibility package: In-Stream Generative Anomaly Injection for Industrial Digital Twins (systematic mapping review)

PRISMA 2020 is used as a **reporting guideline**; the review method follows systematic mapping guidelines (Petersen et al., 2015).

## Contents
| Path | Content                                                                                                          |
|---|------------------------------------------------------------------------------------------------------------------|
| `searches/` | Final Scopus and WoS query strings, filters, run dates, hit counts, export formats                               |
| `data/sr_log_1460.xlsx` | Screening workbook: 1,460 deduplicated records with DOI, metadata, automated and manual decision and reason code |
| `support.qmd` | Merge and deduplication (bibliometrix), bibliometric analysis of the 897 screened records, export for screening  |
| `src/filter_results.py` | Automated pre-screening (EC1 rules)                                                                              |
| `analysis.qmd` | Recomputes every count reported in the paper from the workbook                                                   |
| `R/prisma_flow.R` | PRISMA 2020 flow diagram (PRISMA2020 R package)                                                                  |
| `docs/support.html`, `docs/analysis.html` | Rendered outputs of a complete run                                                                               |
| `environment.yml`, `environment.lock.yml`, `renv.lock` | Isolated Python/Quarto (conda) and R (renv) environments                                                         |

## Why Scopus and Web of Science
1. Broad multidisciplinary coverage of the engineering, computer-science and industrial-informatics venues where DT research is published.
2. Reproducible field-tagged Boolean queries with year, language and document-type filters.
3. Full structured exports (authors, affiliations, keywords, cited references) read directly by `bibliometrix::convert2df` and merged by `mergeDbSources`. IEEE Xplore and ACM DL were not queried directly and Google Scholar does not allow reproducible bulk export; this is reported as a limitation (Sect. 2.3 of the paper).

## Raw exports (not redistributed)
Elsevier (Scopus) and Clarivate (WoS) terms do not allow redistribution of exported records, so the exports are not included. They are identified by:

| File (in `raw/`) | Source | Format | Records   |
|---|---|---|-----------|
| `scopus_queryA_extend.csv` | Scopus, Query A | CSV, all fields | 758       |
| `wos_query4.bib` | WoS Core Collection, Query 4 | BibTeX, full record + cited references | 794 |

Every record is listed with its DOI in the screening workbook. `docs/support.html` is the rendered output of a complete run on these files.

## How to reproduce
Tested on: Windows 11, 3rd December 2026.

**A. Verify the reported results from the workbook (no database access needed)**
```bash
git clone https://github.com/Gabicalin05/dt-anomaly-repro.git && cd dt-anomaly-repro
conda env create -f environment.lock.yml
conda activate dt-sr
Rscript -e 'install.packages("renv"); renv::restore(prompt = FALSE)'
make verify
```
Outputs: `outputs/tables/prisma_counts.csv`, `outputs/figures/prisma_flow.png|pdf`, `docs/analysis.html`.

**B. Full run from the databases**
1. Run the queries in `searches/` and export in the formats listed above.
2. Save the files in `raw/` under the names above. Identical MD5 means an identical snapshot; a new export will differ because database contents change over time.
3. `make full` produces `docs/support.html`, `raw/merged_db.csv`, `raw/DT-ASREVIEW-IMPORT.csv` and `raw/filtered.csv`.

On Windows, `make` needs WSL or Git Bash; otherwise run the commands in the Makefile one by one.

## PRISMA flow diagram
Generated with the PRISMA2020 R package (Haddaway et al., 2022). `outputs/tables/PRISMA_filled.csv` can be uploaded to the PRISMA2020 Shiny app (https://eshackathon.org/projects/prisma2020/) to edit the diagram interactively.

## Citation
See `CITATION.cff`. Archived release: Zenodo DOI <to add>.



