#!/usr/bin/env bash
# Convert every exported workbook in raw/sheets/ to per-tab CSVs (step 03).
cd "$(dirname "$0")/.."
for f in raw/sheets/*.xlsx; do python3 scripts/03_xlsx_to_csv.py "$f" data/interim/sheets; done
