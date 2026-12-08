#!/usr/bin/env bash
# Export the corrections Google Sheet "Vaibla vanad andmed – parandused" to CSV
# (tabs Parandused, Lisatud linnud -> ref/parandused/<tab>.csv), LOG §26.
# Needs the read-only rclone remote "gdrive". Then rebuild the years:
#   for y in 1987 ... 2008; do python3 scripts/10_build_year.py $y; done
#   python3 scripts/12_year_sheets.py <years>
set -eu
cd "$(dirname "$0")/.."
# default: "Vaibla vanad andmed – parandused" (ref/drive_tabelid.csv); override with PARANDUSED_ID
ID="${PARANDUSED_ID:-19t4wg7VUvtSC-KDbRDRBacOGMTzeZ0obutdz2poR8OA}"
tmp=data/interim/parandused
mkdir -p "$tmp" ref/parandused
rclone backend copyid gdrive: "$ID" "$tmp/parandused.xlsx" --drive-export-formats xlsx --retries 5
python3 scripts/03_xlsx_to_csv.py "$tmp/parandused.xlsx" "$tmp"
cp "$tmp/parandused__Parandused.csv" ref/parandused/Parandused.csv
cp "$tmp/parandused__Lisatud linnud.csv" "ref/parandused/Lisatud linnud.csv"
echo "corrections exported to ref/parandused/"
