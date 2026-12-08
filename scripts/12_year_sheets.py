#!/usr/bin/env python3
"""Prepare the per-season Google Sheets "Vaibla tabel <year> (ühtlustatud)"
(LOG §26): data in the newest import template (Rongastusaruande_pohi_20260921),
sorted by ring code, plus Koond comparison and Info. Writes tab-separated files
that scripts/12_year_sheets_excel.ps1 pours into a copy of the template xlsx.

Usage: python scripts/12_year_sheets.py 1987 1988 ... 2008

Inputs:  data/out/<year>/vaibla_<year>_{rongastused,korduspyygid}.csv (step 10)
         data/interim/template/..._Liigid.csv (template xlsx via step 03)
         ref/template_species_override.csv, ref/koond_*.csv, docs/KASITSI.md
Output:  data/out/sheets/<year>/{rongastused,korduspyygid,koond,info}.tsv
Template species value = its _Liigid id ("kõrkja-roolind 12430"); ring numbers
are numbers in the template, so a leading zero is dropped and noted.
"""
import csv
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("by", os.path.join(HERE, "10_build_year.py"))
by = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(by)

SOURCES_TXT = {
    1987: '"Vaibla 1987 kõik koos" (1987 Acrocephalus-projekti aruande tabel); Terje 1987 leht ja '
          '"Vaibla tabel 1987" on samade andmete koopiad',
    1988: "Terje uussisestus (põhileht + H/P suured rõngad + taaspüügid); muid allikaid pole leitud",
    1989: "VARIA'89.DBF (kahjustatud, 543 kasutatavat kirjet) + Terje 1989 leht",
    1990: "X90.DBF (kõik liigid) + VAIBLA90.DBF (Acrocephalus-projekt, biomeetria)",
    1991: "X91.DBF + ACRO91.DBF + OCR (Vaibla1991_1) + Terje 1991 leht",
    1992: 'X92.DBF + ACRO92.DBF + OCR ("Vaibla iidsed", 1992 skänn) + Terje 1992 leht',
    1993: "Terje 1993 leht + 36 lindu Terje 1992 lehelt (rõngad 1470357–1470392)",
}


def tsv(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        for r in rows:
            fh.write("\t".join(re.sub(r"[\t\r\n]+", " ", str(x)) for x in r) + "\n")


def species_ids():
    rows = list(csv.reader(open(by.P("data", "interim", "template",
                                     "Rongastusaruande_pohi_20260921___Liigid.csv"),
                                encoding="utf-8")))
    ids = {}
    for r in rows[2:]:
        if len(r) > 6 and r[1] and r[6]:
            ids.setdefault(r[6].lower(), []).append(r[1])
    ids = {k: v[0] for k, v in ids.items() if len(v) == 1}
    for r in by.read_csv(by.P("ref", "template_species_override.csv")):
        ids[r["sp33"].lower()] = r["template_id"]
    return ids


def kasitsi(year):
    """KASITSI rows for this year's section (and 2001-2008 rows naming the year)."""
    out, section = [], None
    for line in open(by.P("docs", "KASITSI.md"), encoding="utf-8"):
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        if not line.startswith("| ") or line.startswith("| #") or line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        named = re.search(rf"\b{year}\b", cells[1])
        if section == str(year) or (section == "2001–2008" and named) \
                or (section and section.startswith("Kõiki") and named):
            out.append([c.replace("**", "").replace("<br>", " ") for c in cells])
    return out


def main(years):
    ids = species_ids()
    for year in years:
        src = by.P("data", "out", str(year))
        out = by.P("data", "out", "sheets", str(year))
        os.makedirs(out, exist_ok=True)
        unmapped = set()

        def conv(r, cols):
            r = dict(r)
            sp = r["Liik *"]
            r["Liik *"] = ids.get(sp.lower(), sp)
            if r["Liik *"] == sp:
                unmapped.add(sp)
            n = r["Rõngakood:numbrid *"]
            if n.startswith("0") and n.strip("0"):
                r["Märkused"] = "; ".join(x for x in [r["Märkused"], f"rõngas allikas: "
                                                       f"{r['Rõngakood:tähed']}{n}"] if x)
                r["Rõngakood:numbrid *"] = n.lstrip("0")
            return [r.get(c, "") for c in cols]

        # rings without a letter last (as a Google Sheets sort puts empty cells)
        key = lambda r: (not r["Rõngakood:tähed"], r["Rõngakood:tähed"],
                         int(r["Rõngakood:numbrid *"] or 0),
                         r["Kuupäev *"][6:] + r["Kuupäev *"][3:5] + r["Kuupäev *"][:2])
        ring = sorted(by.read_csv(os.path.join(src, f"vaibla_{year}_rongastused.csv")), key=key)
        rec = sorted(by.read_csv(os.path.join(src, f"vaibla_{year}_korduspyygid.csv")), key=key)
        tsv(os.path.join(out, "rongastused.tsv"),
            [by.TEMPLATE_R] + [conv(r, by.TEMPLATE_R) for r in ring])
        tsv(os.path.join(out, "korduspyygid.tsv"),
            [by.TEMPLATE_K] + [conv(r, by.TEMPLATE_K) for r in rec])
        # Koond: input values; the counts and differences are formulas (Excel step)
        koond = [r for r in (by.KOOND if year < 2000 else by.KOOND2)]
        rows = [["Koond kood", "Liik (Koond)", "Liik (mall)", "Koond"]]
        for r in koond:
            n = int(r[str(year)])
            used = ids.get(by.sp33(by.species(r["code"])).lower())
            in_data = any(x["Liik *"].lower() == by.sp33(by.species(r["code"])).lower()
                          for x in ring)
            if n or in_data:
                rows.append([r["code"], r["name"], used or by.sp33(r["code"]), n])
        tsv(os.path.join(out, "koond.tsv"), rows)
        info = [["Vaibla tabel %d (ühtlustatud)" % year, ""],
                ["Mis see on", "Vaibla linnujaama %d. aasta rõngastused ja korduspüügid, vanadest "
                 "allikatest ühtlustatud uue impordimalli (Rongastusaruande_pohi_20260921) kujule. "
                 "Lehed Rõngastused ja Korduspüügid = malli lehed (abitabelid _Liigid jne alles); "
                 "DailyPivot = liigid päevade kaupa; Koond = võrdlus Vaibla koondtabeliga." % year],
                ["Allikad", SOURCES_TXT.get(year, f"hooaja tabel (Drive orn/Vaibla/vanad/2000d), "
                                                  f"LOG §22")],
                ["Linde / korduspüüke", f"{len(ring)} / {len(rec)}"],
                ["Koond", str(sum(int(r[str(year)]) for r in koond))],
                ["Märkused-veerg", "allikad: X = DBF, ACRO = Acrocephalus-projekti DBF, TERJE = Terje "
                 "uussisestus, TAB = hooaja tabel, OCR/OCR2 = skännitud aruanne; edasi vastuolud ja "
                 "parandused. Täpne päritolu: repo data/out/%d/." % year],
                ["Rõngakood:tähed", "Allikates oli täht ainult osal suurtel rõngastel. Puuduv täht on "
                 "tuletatud (LOG §27): 7-kohaline number (ja 1987–88 6-kohaline 95xxxx–99xxxx) = "
                 "vana X-seeria, mis kirjutati täheta. Suurtel rõngastel tuleb täht sama või lähedase "
                 "jada täheliste rõngaste põhjal teistel aastatel (ka 2015–2026 andmetest) ja liigi "
                 "lubatud rõngasuuruse järgi (rõngastuskeskuse tabel \"Rõngastamiseks lubatud "
                 "rõngaseeriad\"). Neil on Märkustes \"rõngatäht … tuletatud (reegel: tõend)\"; "
                 "\"KONTROLLI\" = kahtlane. Täheta jäänud: vt KASITSI Ü4, Ü8, Ü9."],
                ["Kellaaeg", "Toonane kohalik aeg (päikese-, vööndi- või Moskva aeg), ei ole "
                 "ühtlustatud tänapäeva suveajaga (LOG §16)."],
                ["Ära paranda siin", "See fail genereeritakse uuesti. Parandused ja puuduvad linnud "
                 "kirjuta tabelisse \"Vaibla vanad andmed – parandused\"; need jõuavad järgmisel "
                 "genereerimisel siia ja jäävad logisse."],
                ["Metoodika", "github.com/adojaan/vaibla-legacy: docs/LOG.md, docs/KASITSI.md"],
                ["", ""], ["Käsitsi kontrollida (KASITSI.md)", ""]]
        info += [[c[0], " | ".join(c[1:])] for c in kasitsi(year)]
        if unmapped:
            info.append(["Malli liigiloendis puudub", ", ".join(sorted(unmapped))])
        tsv(os.path.join(out, "info.tsv"), info)
        print(year, len(ring), "birds,", len(rec), "recaptures; unmapped:", sorted(unmapped))


if __name__ == "__main__":
    main([int(y) for y in sys.argv[1:]])
