#!/usr/bin/env bash
# Export the Google Sheets used as sources to xlsx (all tabs in one file) by file ID.
# Needs an rclone remote "gdrive" (read-only). IDs avoid slow folder walks on the
# rate-limited shared rclone client. Re-run to refresh; files land in raw/sheets/.
set -u
cd "$(dirname "$0")/.."
while read -r name id; do
  [ -z "$name" ] && continue
  echo ">> $name"
  rclone backend copyid gdrive: "$id" "raw/sheets/$name.xlsx" \
    --drive-export-formats xlsx --retries 5 --low-level-retries 20 || echo "FAILED $name"
done <<'LIST'
terje_1987 1f_GT_1nuBkeSD5W2NUT-xFLck0PfHCpYkmBD_eYxPR4
terje_1988 1-5YYqDZ8Eg12aQHOuqnBAIIsETlP5TeTYGt-nbp5JGg
terje_1989 1en8NQg3qw43MFgFZ-e2Zdlp2-lHnnM6TaQJEeMHrxGA
terje_1990 1K_yy9KerhZxwGq67WJlKhXE-Sj0Qca4BKcfzMFvwa5U
terje_1991 1D3CxZ9tDkqyuFMmJBS3w1TBzwk1G7wmkJlU-JjhaQHQ
terje_1992 19J7riZJ10ONDiLiK4Qh1yV-iaP6iwK_1OwDGccO-6m4
terje_1993 1jVE_Ej0FKG6GY9HzZN92ia8HBe3UeJzlg-G41E5a1w4
vaibla_1987_koik_koos 1D8j-S9dkBolQKcJgP_yPNtWrPppOKKuV-JbM-dm3YQw
vaibla_tabel_1987 1gdXEsL0luCzxZp-SVPTRm9EGiQlIkHodrT59ZXHpLTg
ocr_1992_import 1TB6JVEw_HPS8BRP0cRzIfTiWACrY6A8cVky4kb0o7f4
ocr_vb92aruanne_c 1KzgMbs05ThlVgfC2SCHvk-iQXZD_41zEZ0FVS6P31Tc
vaibla_iidsed 1oUVUMsfRgAiM6PVSJsS7w0U3Qv6H5nVVgtvJWTs0otE
LIST
ls -la raw/sheets
