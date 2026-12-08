#!/usr/bin/env python3
"""Ring-series sequence check over all harmonised Vaibla years (cf. the
"vahemikud" Apps Script of the modern Tabel sheets), LOG §24.

Usage: python scripts/23_ring_gaps.py [max_gap]

All ringings of data/out/<year>/vaibla_<year>_rongastused.csv are pooled per
series (letter + number of digits) and sorted. Consecutive numbers whose
distance is at most max_gap (default 10) form one block (a ring string used
together). Numbers missing inside a block are listed: a lost/broken ring that
was not written down, a bird whose record is missing, or a typo in a number.
Old rings were personal and also used outside Vaibla, so gaps BETWEEN blocks
are normal and not reported.

Output in data/out/kontroll/:
  rongaplokid.csv  block: series, first, last, n used, n missing, years, species
  rongalyngad.csv  missing number, block, neighbours (ring, year, date, species)
"""
import collections
import csv
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_GAP = int(sys.argv[1]) if len(sys.argv) > 1 else 10


def main():
    rings = collections.defaultdict(dict)       # series -> number -> (year, date, sp)
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "out", "*", "vaibla_*_rongastused.csv"))):
        year = os.path.basename(os.path.dirname(f))
        with open(f, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                n = r["Rõngakood:numbrid *"].strip()
                if not n.isdigit():
                    continue
                series = (r["Rõngakood:tähed"].strip().upper() or "-") + f"/{len(n.lstrip('0') or '0')}"
                rings[series][int(n)] = (year, r["Kuupäev *"], r["Liik *"])
    blocks, gaps = [], []
    for series, nums in sorted(rings.items()):
        seq = sorted(nums)
        start = 0
        for i in range(1, len(seq) + 1):
            if i < len(seq) and seq[i] - seq[i - 1] <= MAX_GAP + 1:
                continue
            blk = seq[start:i]
            missing = [x for x in range(blk[0], blk[-1] + 1) if x not in nums]
            years = sorted({nums[x][0] for x in blk})
            blocks.append({"seeria": series, "algus": blk[0], "lopp": blk[-1],
                           "kasutatud": len(blk), "puudu": len(missing),
                           "aastad": " ".join(years),
                           "liigid": " ".join(f"{s}:{c}" for s, c in collections.Counter(
                               nums[x][2] for x in blk).most_common(4))})
            for x in missing:
                lo = max(y for y in blk if y < x)
                hi = min(y for y in blk if y > x)
                gaps.append({"seeria": series, "puuduv_number": x,
                             "plokk": f"{blk[0]}-{blk[-1]}",
                             "eelmine": f"{lo} {nums[lo][0]} {nums[lo][1]} {nums[lo][2]}",
                             "jargmine": f"{hi} {nums[hi][0]} {nums[hi][1]} {nums[hi][2]}",
                             "sama_aasta": "jah" if nums[lo][0] == nums[hi][0] else "ei"})
            start = i
    out = os.path.join(ROOT, "data", "out", "kontroll")
    os.makedirs(out, exist_ok=True)
    for name, rows in (("rongaplokid.csv", blocks), ("rongalyngad.csv", gaps)):
        with open(os.path.join(out, name), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    print(f"{len(blocks)} blocks, {sum(b['kasutatud'] for b in blocks)} rings, "
          f"{len(gaps)} missing numbers inside blocks (max gap {MAX_GAP})")
    by_year = collections.Counter(g["eelmine"].split()[1] for g in gaps if g["sama_aasta"] == "jah")
    print("missing within one year's block, by year:", dict(sorted(by_year.items())))


if __name__ == "__main__":
    main()
