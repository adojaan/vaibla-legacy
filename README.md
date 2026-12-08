# vaibla-legacy

Vaibla linnujaama (Viljandimaa) vanade rõngastusandmete päästmine ja ühtlustamine:
1987–1993 (DBF-id 8" flopidelt, paberaruannete skannid/OCR, tänapäevane uussisestus)
ja 2001–2008 (xls). Siht: ühtne, allikaviidetega tabel iga aasta kohta, sarnane
praeguste „Vaibla rõngastusaruanne …“ failidega, hiljem andmebaasi.

Kogu metoodika, leiud, otsused ja tegevuslogi: **[docs/LOG.md](docs/LOG.md)**.

## Struktuur

```
raw/ocr/          OCR-i tabelid (FineReaderi xlsx), muutmata
ref/              koodiraamatud (liigid vana->uus, vanus, sugu) ja Koondi arvud 1987-1993, 2001-2008
raw/dbf/          algsed DBF-id muutmata kujul (md5: raw/dbf.md5); "- Copy" duplikaadid välja jäetud
scripts/          töötlusskriptid, nummerdatud käivitusjärjekorras
data/interim/     genereeritud vahetulemused (gitis ei hoita, tekivad skriptidest)
data/out/         ühtlustatud väljundid (aastate kaupa)
docs/LOG.md       uurimisküsimused, inventuur, loogika, tööplaan, tegevuslogi
docs/KASITSI.md   käsitsi (paberilt) kontrollitavad kohad aastate kaupa
```

Skannid ja OCR-projektid (~25 MB+ PDF-e, FineReaderi projektid) jäävad Google Drive'i
(`orn/Vaibla/vanad/ocrid`), repos on ainult neist tuletatud tabelid.

## Käivitamine

```bash
python3 scripts/01_dbf_to_csv.py raw/dbf data/interim/dbf_csv   # lugemine + terviklikkuse raport
python3 scripts/02_dbf_overview.py data/interim/dbf_csv         # ülevaade, allikate kattuvus
python3 scripts/03_xlsx_to_csv.py raw/ocr/Vaibla1991_1.xlsx data/interim/ocr
# 2001-2008: raw/xls2000/*.xls (Drive 2000d, gitist väljas) -> Excelis xlsx-iks -> data/interim/xlsx2000
for f in data/interim/xlsx2000/*.xlsx; do python3 scripts/03_xlsx_to_csv.py "$f" data/interim/xls2000_csv; done
bash scripts/05_fetch_corrections.sh                            # parandustabel (Google Sheet) -> ref/parandused/ (LOG §26)
python3 scripts/10_build_year.py 1991                          # ühendamine + käsitsi parandused -> data/out/1991
python3 scripts/11_build_haademeeste.py                         # SUPER KOHT=H eraldi -> data/out/haademeeste
python3 scripts/13_ring_letters.py                              # rõngaseeria tähed -> ref/rongatahed.csv (LOG §27); siis samm 10 uuesti kõigile aastatele
#   ref/seeriad*.csv: Seeriate Sheet Windowsi rclone'iga: rclone backend copyid gdrive: <id> <kaust> --drive-export-formats xlsx
python3 scripts/12_year_sheets.py 1987 1988                     # malli veerud, _Liigid id -> data/out/sheets/<a>/*.tsv
# Windows PowerShell (Excel): .\scripts\12_year_sheets_excel.ps1 1987 1988  -> Vaibla_tabel_<a>.xlsx (mall + Info/Koond/DailyPivot)
# Windows PowerShell (Excel): .\scripts\14_refresh_book.ps1 data\out\sheets\refresh.xlsx 1987 1988  -> ainult andmed Sheetsi värskenduseks
# Drive'i failide id-d: ref/drive_tabelid.csv; värskendamine samade linkidega: LOG §26.3, §27.4
# aastad järjest 1987 ... 1993: taaspüükide rõngastust otsitakse varasemate aastate väljundist
python3 scripts/20_ocr_accuracy.py 1991                         # OCR täpsus vs DBF
python3 scripts/21_check_repeats.py 1992                        # teise aasta korduste väljade võrdlus
python3 scripts/22_ocr_gaps.py 1991                             # OCR-ist puuduvad rõngaplokid (skannimata lehed)
python3 scripts/23_ring_gaps.py                                 # lüngad rõngasjadades kõigi aastate peale
# väljavõte liikide kaupa (2015-2026 osa: rclone xlsx eksport -> samm 03 -> data/interim/modern)
python3 scripts/30_extract_species.py paasukesed_1987_2026 HIRRUS RIPRIP DELURB
```

Sammud 01–02 vajavad ainult Pythoni standardteeki; edasised sammud `pip install -r requirements.txt`.

## Allikate prioriteet (vaikimisi, vt LOG §6)

DBF (originaalsisestus) > uussisestus paberilt (Terje) > 1987 aruande tabel > OCR. Vastuolud logitakse eraldi tabelisse
ja otsustatakse käsitsi; iga ühtlustatud kirje kannab kaasas oma allikate loetelu.
