# Reproducibility package: Bibliographic Mapping for In-Stream Generative Anomaly Injection for Industrial Digital Twins

This repository archives the search queries, screening workbook, 111-study taxonomy mapping, stratified audit sample, `openalexR` citation-check script, and reproducible analysis pipelines for our bibliographic mapping (reported with reference to PRISMA 2020).

## Contents
| Path                              | Content |
|-----------------------------------|---|
| `searches/`                       | Final Scopus and WoS query strings, filters, run dates, hit counts, export formats |
| `data/sr_log_1460.xlsx`           | Screening workbook: 1,460 deduplicated records with DOI, metadata, automated and manual decisions, and reason codes |
| `data/regex_and_nodoi_audit_sample.csv` | Stratified audit of 60 automated E1–E4 exclusions (15/category) and all 6 no-DOI records with manual verdicts (2/60 = 3.3% domain false exclusions; 2/6 potentially relevant no-DOI; 0 learned in-stream) |
| `support.qmd`                     | Merge and deduplication (`bibliometrix::mergeDbSources`), bibliometric analysis of the 893 DOI-matched screened records (out of 897 screened), and export for screening |
| `src/filter_results.py`           | Automated pre-screening (EC1 rules: PY = 2027, retracted, no DOI, and E1–E4 off-topic regex filters) |
| `src/map_111_taxonomy.py`          | Reproducibly maps all 111 eligible studies (105 database + 6 identified via other methods; 97 primary + 14 secondary) across Object Under Test and Anomaly Mechanism (26 core manually coded; 85 classified via deterministic title/metadata rules) |
| `outputs/tables/eligible_111_taxonomy.csv` | Complete 111-study taxonomy table backing Fig. 4 |
| `R/snowball_openalex.R`           | Reproducible 1-hop backward and forward citation check from the 20 core database seeds via `openalexR` (930 backward references and 1,062 forward citations fetched) |
| `outputs/tables/snowball_candidates.csv` | 781 topic-filtered candidate works archived from the `openalexR` citation check |
| `analysis.qmd`                    | Recomputes every count reported in the paper from the workbook |
| `R/prisma_flow.R`                 | PRISMA 2020 flow diagram (`PRISMA2020` R package) |
| `docs/analysis.html`              | Rendered outputs of a complete run |
| `environment.yml`, `environment.lock.yml` | Isolated Python/Quarto (conda) and R (`renv`) environments |

## Why Scopus and Web of Science
1. Broad multidisciplinary coverage of the engineering, computer-science, and industrial-informatics venues where DT research is published.
2. Reproducible field-tagged Boolean queries with year, language, and document-type filters.
3. Full structured exports (authors, affiliations, keywords, cited references) read directly by `bibliometrix::convert2df` and merged by `mergeDbSources`. IEEE Xplore and ACM DL were not queried directly and Google Scholar does not allow reproducible bulk export; this is reported as a limitation (Sect. 2.3 of the paper).

## Raw exports (not redistributed)
Elsevier (Scopus) and Clarivate (WoS) terms do not allow redistribution of exported records, so the exports are not included. They are identified by:

| File (in `raw/`) | Source | Format | Records |
|---|---|---|---:|
| `scopus_query.csv` | Scopus | CSV, all fields | 758 |
| `wos_query.bib` | WoS Core Collection | BibTeX, full record + cited references | 794 |

Every record is listed with its DOI in the screening workbook. `docs/support.html` is the rendered output of a complete run on these files.

## How to reproduce
Tested on: Windows 11, 3rd December 2026.

**A. Verify the reported results from the workbook (no database access needed)**
```bash
git clone https://github.com/Gabicalin05/dt-anomaly-repro.git && cd dt-anomaly-repro
conda env create -f environment.lock.yml
conda activate dt-sr
make verify
```
Outputs: `outputs/tables/prisma_counts.csv`, `outputs/tables/eligible_111_taxonomy.csv`, `outputs/figures/prisma_flow.png|pdf`, `docs/analysis.html`.

**B. Optional: Re-run the live OpenAlex 1-hop citation check (requires internet)**
```bash
Rscript R/snowball_openalex.R
```
Outputs: `outputs/tables/snowball_candidates.csv` (counts may drift slightly over time as OpenAlex indexes new citations).

**C. Full run from the databases**
1. Run the queries in `searches/` and export in the formats listed above.
2. Save the files in `raw/` under the names above. Identical MD5 means an identical snapshot; a new export will differ because database contents change over time.
3. `make full` produces `docs/support.html`, `raw/merged_db.csv`, `raw/DT-SCREENING-IMPORT.csv`, and `raw/filtered.csv`.

On Windows, `make` needs WSL or Git Bash; otherwise run the commands in the `Makefile` one by one.

## PRISMA flow diagram
Generated with the `PRISMA2020` R package (Haddaway et al., 2022). `outputs/tables/PRISMA_filled.csv` can be uploaded to the PRISMA2020 Shiny app (https://eshackathon.org/projects/prisma2020/) to edit the diagram interactively.

## Citation
See `CITATION.cff`. Archived release: Zenodo DOI `<to add>`.