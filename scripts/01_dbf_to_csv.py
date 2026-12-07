#!/usr/bin/env python3
"""Read legacy dBase III (.DBF) files and export them unchanged to CSV.

Dependency-free on purpose (stdlib only), so the read step is transparent and
reproducible. Writes one CSV per DBF plus a structural integrity report.

Usage:
    python scripts/01_dbf_to_csv.py raw/dbf data/interim/dbf_csv [--encoding cp775]

Integrity checks per file:
  * header version byte, last-update date, record count, header/record length
  * file size vs. expected size (header + n*reclen [+1 EOF byte 0x1A])
  * deleted-flag ('*') count
  * cells containing control characters or undecodable bytes
The first column `_del` holds the raw deletion flag; `_recno` is the 1-based
record number in the DBF, so every value can be traced back to its source.
"""
import argparse
import csv
import json
import os
import struct
import sys
from glob import glob


def read_dbf(path, encoding):
    b = open(path, "rb").read()
    ver, yy, mm, dd, n, hlen, rlen = struct.unpack("<BBBBIHH", b[:12])
    fields, off = [], 32
    while off < hlen and b[off] != 0x0D:
        name = b[off:off + 11].split(b"\0")[0].decode("ascii", "replace")
        fields.append({"name": name, "type": chr(b[off + 11]),
                       "len": b[off + 16], "dec": b[off + 17]})
        off += 32
    rows, truncated = [], False
    for i in range(n):
        start = hlen + i * rlen
        rec = b[start:start + rlen]
        if len(rec) < rlen:
            truncated = True
            break
        pos, row = 1, {"_recno": i + 1, "_del": rec[0:1].decode("latin1")}
        for f in fields:
            row[f["name"]] = rec[pos:pos + f["len"]].decode(encoding, "replace").strip()
            pos += f["len"]
        rows.append(row)
    expected = hlen + n * rlen
    meta = {
        "file": os.path.basename(path), "version": hex(ver),
        "last_update": f"{1900 + yy:04d}-{mm:02d}-{dd:02d}",
        "records": n, "header_len": hlen, "record_len": rlen,
        "size": len(b), "expected_size": expected,
        "trailing_bytes": len(b) - expected,
        "eof_marker": len(b) > expected and b[expected] == 0x1A,
        "truncated": truncated,
        "deleted": sum(r["_del"] == "*" for r in rows),
        "suspicious_cells": sum(
            1 for r in rows for k, v in r.items()
            if isinstance(v, str) and k != "_del"
            and ("�" in v or any(ord(c) < 32 for c in v))),
        "fields": fields,
    }
    return meta, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--encoding", default="cp775",
                    help="code page of character fields (default cp775; verify!)")
    a = ap.parse_args()
    os.makedirs(a.dst, exist_ok=True)
    report = []
    for p in sorted(glob(os.path.join(a.src, "*.DBF")) + glob(os.path.join(a.src, "*.dbf"))):
        meta, rows = read_dbf(p, a.encoding)
        cols = ["_recno", "_del"] + [f["name"] for f in meta["fields"]]
        out = os.path.join(a.dst, os.path.splitext(meta["file"])[0] + ".csv")
        with open(out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
        report.append(meta)
        ok = not meta["truncated"] and meta["trailing_bytes"] in (0, 1)
        print(f"{meta['file']:<14} recs={meta['records']:>6} upd={meta['last_update']} "
              f"deleted={meta['deleted']} suspicious={meta['suspicious_cells']} "
              f"{'OK' if ok else 'CHECK'}")
    with open(os.path.join(a.dst, "_integrity_report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    sys.exit(main())
