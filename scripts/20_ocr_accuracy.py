#!/usr/bin/env python3
"""OCR accuracy vs the original DBF (X file) for one season, per field, on birds
present in both sources after merging (step 10). Also counts OCR cleaning rules.
Usage: python scripts/20_ocr_accuracy.py 1991"""
import collections, csv, sys
y = sys.argv[1]
P = list(csv.DictReader(open(f"data/out/{y}/vaibla_{y}_paritolu.csv", encoding="utf-8")))
print("field   n_both  agree  pct")
for f in ["species", "sex", "age", "date", "hour"]:
    both = [r for r in P if "X" in r["sources"].split(";") and "OCR" in r["sources"].split(";")
            and r.get(f + "_X")]
    ok = sum(r[f + "_X"] == r.get(f + "_OCR") for r in both)
    print(f"{f:<7} {len(both):>6} {ok:>6} {100 * ok / len(both):6.2f}" if both else f)
L = list(csv.DictReader(open(f"data/out/{y}/vaibla_{y}_ocr_parandused.csv", encoding="utf-8")))
for k, v in collections.Counter((r["field"], r["rule"].split(" (")[0]) for r in L).most_common():
    print(v, *k)
