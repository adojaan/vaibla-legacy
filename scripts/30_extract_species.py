#!/usr/bin/env python3
"""Ringings of chosen species over all Vaibla seasons (1987-1993, 2001-2008
harmonised here + 2015-2026 from the live sheet "Kõik Vaibla rõngastused
2015-2026"), in the RG layout of the modern Tabel sheets. LOG §25.

Usage: python scripts/30_extract_species.py OUTNAME HIRRUS RIPRIP DELURB

Inputs:
  data/out/<year>/vaibla_<year>_rongastused.csv          (step 10)
  data/interim/modern/koik_2015_2026__Sheet1.csv         (rclone xlsx export of
      the live sheet 1pohzdg0..., converted by step 03; not in git)
Output (not in git: modern rows carry ringers' names):
  data/out/valjavotted/<OUTNAME>.csv   one row per ringed bird, ringings only
Dates are ISO (yyyy-mm-dd) so that a Sheets import cannot swap day and month;
ring numbers with a leading zero are written as ="0..." to keep the zero.
Columns that are empty for every selected row are left out, and so is a
column with one value for every row (Asukoht: always the Vaibla station);
the dropped constants are printed for the Info tab (10 MB upload limit).
"""
import csv
import datetime as dt
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPOCH = dt.date(1899, 12, 30)
SITE_RG = "Vaibla, Kolga-Jaani vald, Viljandimaa; 58,40420; 26,07517"


def sp33(code):
    return code[:3].capitalize() + " " + code[3:].lower()


def iso(v):
    v = (v or "").strip()
    if v.replace(".", "", 1).isdigit() and "." not in v[-3:-2]:
        try:
            return (EPOCH + dt.timedelta(days=int(float(v)))).isoformat()
        except ValueError:
            pass
    for f in ("%d.%m.%Y", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(v, f).date().isoformat()
        except ValueError:
            pass
    return v


def hhmm(v):
    v = (v or "").strip()
    if not v:
        return ""
    try:
        f = float(v)
    except ValueError:
        return v
    if "." in v and f < 1:                      # day fraction from the xlsx export
        m = round(f * 24 * 60)
        return f"{m // 60:02d}:{m % 60:02d}"
    if v.isdigit() and len(v) in (3, 4):        # "0530", "1400"
        return f"{int(v[:-2]):02d}:{v[-2:]}"
    if v.isdigit() and len(v) <= 2:             # whole hour
        return f"{int(v):02d}:00"
    return v


def keep_zero(n):
    n = (n or "").strip()
    return f'="{n}"' if n.startswith("0") and len(n) > 1 else n


def main():
    outname, codes = sys.argv[1], [c.upper() for c in sys.argv[2:]]
    want = {sp33(c).lower() for c in codes}
    modern = list(csv.reader(open(os.path.join(ROOT, "data", "interim", "modern",
                                               "koik_2015_2026__Sheet1.csv"), encoding="utf-8")))
    header = modern[1][1:]                      # row 0 = generic c0.. names
    cols = ["Aasta"] + header + ["Andmeallikas"]
    rows = []
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "out", "*", "vaibla_*_rongastused.csv"))):
        year = os.path.basename(os.path.dirname(f))
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["Liik *"].lower() not in want:
                continue
            rows.append({"Aasta": year, "Rõngakood:tähed": r["Rõngakood:tähed"],
                         "Rõngakood:numbrid": keep_zero(r["Rõngakood:numbrid *"]),
                         "Liik": r["Liik *"], "Sugu": "" if r["Sugu"] == "U" else r["Sugu"],
                         "Vanus": r["Vanus *"], "Asukoht": SITE_RG,
                         "Kuupäev": iso(r["Kuupäev *"]), "Kellaaeg": r["Kellaaeg"],
                         "Tiiva pikkus": r["Tiiva pikkus"], "Mass": r["Mass"],
                         "Rasvasus": r["Rasvasus"], "Märkused": r["Märkused"],
                         "Andmeallikas": "vana, ühtlustatud"})
    for raw in modern[2:]:
        r = dict(zip(header, raw[1:]))
        if r.get("Liik", "").strip().lower() not in want:
            continue
        r = {k: v.strip() for k, v in r.items()}
        r["Liik"] = r["Liik"][:1].upper() + r["Liik"][1:].lower()
        r["Kuupäev"] = iso(r["Kuupäev"])
        r["Kellaaeg"] = hhmm(r["Kellaaeg"])
        r["Rõngakood:numbrid"] = keep_zero(r["Rõngakood:numbrid"])
        r["Aasta"] = r["Kuupäev"][:4]
        r["Andmeallikas"] = "tabel 2015-2026"
        rows.append(r)
    rows.sort(key=lambda r: (r["Kuupäev"], r["Liik"], r["Rõngakood:tähed"],
                             r["Rõngakood:numbrid"].strip('="')))
    cols = [c for c in cols if any(r.get(c) for r in rows)]
    const = {c: rows[0].get(c) for c in cols
             if len({r.get(c, "") for r in rows}) == 1}
    cols = [c for c in cols if c not in const]
    print("constant columns left out:", const)
    out = os.path.join(ROOT, "data", "out", "valjavotted")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, outname + ".csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows,", len(cols), "columns:", cols)


if __name__ == "__main__":
    main()
