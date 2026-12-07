#!/usr/bin/env python3
"""Exploratory overview of the exported DBF CSVs (step 01 output).

Prints per file: record count, years, species counts, ring range, age codes,
site codes; then ring-number overlaps between files and field-level agreement
for the known overlapping pairs. Findings are recorded in docs/LOG.md §3–4.

Usage: python scripts/02_dbf_overview.py data/interim/dbf_csv
"""
import collections
import csv
import datetime
import os
import sys

FILES = ["VARIA'89", "VAIBLA90", "X90", "ACRO91", "X91", "ACRO92", "X92",
         "VASUPER", "SUPER"]
BIO = ["LIIK", "VAN", "RASV", "TIIB", "KAAL", "KELL"]


def load(d, name):
    with open(os.path.join(d, name + ".csv"), encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def ring(r):
    return r.get("RONG") or r.get("RONGAS") or ""


def year(r, name):
    if r.get("AASTA"):
        return "19" + r["AASTA"].zfill(2)
    k = r.get("KUUP", "")
    if name == "SUPER" and k:  # SUPER stores KUUP as a serial day number
        return str((datetime.date(1899, 12, 30) + datetime.timedelta(int(k))).year)
    if name == "VARIA'89":
        return "1989"
    return k[:4]


def compare(a, b, keys):
    idx = {ring(r): r for r in b}
    diff = collections.Counter()
    for r in a:
        o = idx.get(ring(r))
        if o is None:
            diff["missing_in_second"] += 1
            continue
        for k in keys:
            if k in r and k in o and r[k] != o[k]:
                diff[k] += 1
    return dict(diff)


def main(d):
    data = {f: load(d, f) for f in FILES}
    for f, R in data.items():
        rings = [int(ring(r)) for r in R if ring(r).isdigit()]
        print(f"--- {f}: n={len(R)} empty_ring={sum(not ring(r) for r in R)} "
              f"years={dict(collections.Counter(year(r, f) for r in R))}")
        print("    ring range:", (min(rings), max(rings)) if rings else None,
              " dup rings:", sum(v > 1 for v in collections.Counter(map(ring, R)).values()))
        print("    species top:", collections.Counter(r["LIIK"] for r in R).most_common(6))
        print("    age codes:", dict(collections.Counter(r.get("VAN", r.get("VANUS", "")) for r in R)))
        if "KOHT" in R[0]:
            print("    year x site:", dict(collections.Counter((year(r, f), r["KOHT"]) for r in R)))
    print("\n=== ring overlaps")
    sets = {f: {ring(r) for r in R if ring(r)} for f, R in data.items()}
    for i, a in enumerate(FILES):
        print(a, {b: len(sets[a] & sets[b]) for b in FILES[i + 1:] if sets[a] & sets[b]})
    print("\n=== field disagreements")
    print("VAIBLA90 vs X90 :", compare(data["VAIBLA90"], data["X90"], BIO + ["KUUP"]))
    print("ACRO91 vs X91   :", compare(data["ACRO91"], data["X91"], BIO + ["KUUP"]))
    print("ACRO92 vs X92   :", compare(data["ACRO92"], data["X92"], BIO + ["KUUP"]))
    superV = [r for r in data["SUPER"] if r["KOHT"] == "V"]
    print("VASUPER vs SUPER(V):", compare(data["VASUPER"], superV, BIO))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/interim/dbf_csv")
