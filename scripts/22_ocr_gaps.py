#!/usr/bin/env python3
"""Ring blocks that are in the year's merged output but missing from the OCR of
the paper report: shows whether a whole scanned page was skipped by the OCR
(a page holds ~45 rows) or only single rows were unreadable.

usage: python3 scripts/22_ocr_gaps.py 1991
"""
import csv
import os
import sys

year = sys.argv[1]
fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "out",
                  year, f"vaibla_{year}_paritolu.csv")
with open(fn, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
miss = sorted(int(r["ring"]) for r in rows if "OCR" not in r["sources"].split(";"))
blocks, a = [], None
for x in miss:
    if a is None or x != b + 1:
        if a is not None:
            blocks.append((a, b))
        a = x
    b = x
if a is not None:
    blocks.append((a, b))
blocks.sort(key=lambda ab: ab[0] - ab[1])
print(f"{year}: {len(miss)} birds without OCR, {len(blocks)} blocks")
for a, b in blocks[:25]:
    print(f"  {a}-{b} ({b - a + 1})")
