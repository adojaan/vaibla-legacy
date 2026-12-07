# vaibla-legacy

Vaibla linnujaama (Viljandimaa) vanade rõngastusandmete päästmine ja ühtlustamine:
1987–1993 (DBF-id 8" flopidelt, paberaruannete skannid/OCR, tänapäevane uussisestus)
ja 2001–2008 (xls). Siht: ühtne, allikaviidetega tabel iga aasta kohta, sarnane
praeguste „Vaibla rõngastusaruanne …“ failidega, hiljem andmebaasi.

Kogu metoodika, leiud, otsused ja tegevuslogi: **[docs/LOG.md](docs/LOG.md)**.

## Struktuur

```
raw/dbf/          algsed DBF-id muutmata kujul (md5: raw/dbf.md5); "- Copy" duplikaadid välja jäetud
scripts/          töötlusskriptid, nummerdatud käivitusjärjekorras
data/interim/     genereeritud vahetulemused (gitis ei hoita, tekivad skriptidest)
data/out/         ühtlustatud väljundid (aastate kaupa)
docs/LOG.md       uurimisküsimused, inventuur, loogika, tööplaan, tegevuslogi
```

Skannid ja OCR-projektid (~25 MB+ PDF-e, FineReaderi projektid) jäävad Google Drive'i
(`orn/Vaibla/vanad/ocrid`), repos on ainult neist tuletatud tabelid.

## Käivitamine

```bash
python3 scripts/01_dbf_to_csv.py raw/dbf data/interim/dbf_csv   # lugemine + terviklikkuse raport
python3 scripts/02_dbf_overview.py data/interim/dbf_csv         # ülevaade, allikate kattuvus
```

Sammud 01–02 vajavad ainult Pythoni standardteeki; edasised sammud `pip install -r requirements.txt`.

## Allikate prioriteet (vaikimisi, vt LOG §6)

DBF (originaalsisestus) > uussisestus paberilt > OCR. Vastuolud logitakse eraldi tabelisse
ja otsustatakse käsitsi; iga ühtlustatud kirje kannab kaasas oma allikate loetelu.
