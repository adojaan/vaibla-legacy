#!/usr/bin/env python3
"""Accuracy of secondary sources (OCR, OCR2, TERJE) against the original DBF
(X file) for one season, per field, on birds present in both after merging.
Usage: python scripts/20_ocr_accuracy.py 1992"""
import collections, csv, sys
y = sys.argv[1]
P = list(csv.DictReader(open(f"data/out/{y}/vaibla_{y}_paritolu.csv", encoding="utf-8")))
for src in ("OCR", "OCR2", "TERJE"):
    rows = [r for r in P if {"X", src} <= set(r["sources"].split(";"))]
    if not rows:
        continue
    print(f"== {src} vs X (n={len(rows)})")
    for f in ["species", "sex", "age", "date", "hour", "wing", "mass", "fat"]:
        both = [r for r in rows if r.get(f + "_X") and r.get(f + "_" + src)]
        if both:
            ok = sum(r[f + "_X"] == r[f + "_" + src] for r in both)
            print(f"  {f:<7} {len(both):>6} {ok:>6} {100 * ok / len(both):6.2f}")
L = list(csv.DictReader(open(f"data/out/{y}/vaibla_{y}_ocr_parandused.csv", encoding="utf-8")))
for k, v in collections.Counter((r["ref"].split("#")[0], r["field"], r["rule"].split(" (")[0])
                                for r in L).most_common():
    print(v, *k)
