#!/usr/bin/env python3
"""Dump every sheet of an .xlsx workbook to CSV using only the stdlib.

Values are written exactly as stored (shared strings resolved, numbers as
their raw text); a `_row` column keeps the original spreadsheet row number
for traceability back to the OCR output.

Usage: python scripts/03_xlsx_to_csv.py raw/ocr/Vaibla1991_1.xlsx data/interim/ocr
"""
import csv
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}


def col_index(ref):
    letters = re.match(r"[A-Z]+", ref).group(0)
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n - 1


def main(path, dst):
    os.makedirs(dst, exist_ok=True)
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            shared.append("".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = {r.get("Id"): r.get("Target") for r in rels}
    base = os.path.splitext(os.path.basename(path))[0]
    for sh in wb.find("m:sheets", NS):
        name = sh.get("name")
        t = target[sh.get(f"{{{NS['r']}}}id")].lstrip("/")
        t = t if t.startswith("xl/") else "xl/" + t
        rows = []
        for row in ET.fromstring(z.read(t)).iter(f"{{{NS['m']}}}row"):
            vals = {}
            for c in row.findall("m:c", NS):
                v = c.find("m:v", NS)
                if c.get("t") == "s" and v is not None:
                    val = shared[int(v.text)]
                elif c.get("t") == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter(f"{{{NS['m']}}}t"))
                else:
                    val = v.text if v is not None else ""
                vals[col_index(c.get("r"))] = val
            width = max(vals) + 1 if vals else 0
            rows.append([row.get("r")] + [vals.get(i, "") for i in range(width)])
        width = max((len(r) for r in rows), default=1)
        out = os.path.join(dst, f"{base}__{name}.csv")
        with open(out, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["_row"] + [f"c{i}" for i in range(width - 1)])
            for r in rows:
                w.writerow(r + [""] * (width - len(r)))
        print(f"{out}: {len(rows)} rows, {width - 1} cols")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
