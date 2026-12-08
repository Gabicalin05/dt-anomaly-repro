.PHONY: all verify prisma report full support filter clean

all: verify

# Runs from the repository (workbook only)
verify: prisma report

prisma:
	Rscript R/prisma_flow.R

report:
	quarto render analysis.qmd --output-dir docs

# Needs the raw exports in raw/ (not distributed)
full: support filter

support:
	quarto render support.qmd --output-dir docs

filter:
	python src/filter_results.py --in raw/DT-ASREVIEW-IMPORT.csv --out raw/filtered.csv

clean:
	rm -rf outputs