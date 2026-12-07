#!/usr/bin/env python3
"""Check the OCR rows of a year's report that were excluded as repeats of an
earlier year's report ("OCR kordab <Y>. a aruannet"): are all their fields
(species, sex, age, date, hour) the same as in that earlier year's merged
output? Writes data/out/<year>/vaibla_<year>_kordused_vordlus.csv.

usage: python3 scripts/21_check_repeats.py 1992
"""
import collections
import csv
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("build", os.path.join(HERE, "10_build_year.py"))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def tmpl_rows(year):
    fn = B.P("data", "out", str(year), f"vaibla_{year}_rongastused.csv")
    with open(fn, encoding="utf-8") as f:
        return {r["Rõngakood:numbrid *"]: r for r in csv.DictReader(f)}


def main(year):
    out_dir = B.P("data", "out", str(year))
    with open(os.path.join(out_dir, f"vaibla_{year}_valja_jaetud.csv"), encoding="utf-8") as f:
        rep = [r for r in csv.DictReader(f) if r["pohjus"].startswith("OCR kordab")]
    refs = {r["ref"]: r for r in rep}
    cfg = B.SOURCES[year]
    ocr = B.load_ocr(cfg["ocr"][0], year, [], cfg["ocr"][1])
    ocr = {r["ref"]: r for r in ocr if r["ref"] in refs}
    earlier = {}
    for r in rep:
        y = int(r["pohjus"].split()[2].rstrip("."))
        earlier.setdefault(y, tmpl_rows(y))
    rows, diffs = [], collections.Counter()
    for ref_, x in refs.items():
        y = int(x["pohjus"].split()[2].rstrip("."))
        o = ocr.get(ref_, {})
        e = earlier[y].get(x["ring"])
        if not e:
            rows.append(dict(ring=x["ring"], aasta=y, ref=ref_, valjad="EI LEIA varasemast väljundist"))
            diffs["missing"] += 1
            continue
        ev = dict(species=e["Liik *"].replace(" ", "").upper(), sex=e["Sugu"] or "U",
                  age=e["Vanus *"], date=B.dt.datetime.strptime(e["Kuupäev *"], "%d.%m.%Y").date().isoformat(),
                  hour=(e["Kellaaeg"] or "").split(":")[0].lstrip("0") or ("0" if e["Kellaaeg"] else ""))
        ov = dict(species=o.get("species", ""), sex=o.get("sex", "") or "U", age=o.get("age", "") or "2",
                  date=o.get("date", ""), hour=o.get("hour", ""))
        bad = [f"{k}: OCR={ov[k]} vs {y}={ev[k]}" for k in ev if (ov[k] or "") != (ev[k] or "")]
        for k in ev:
            if (ov[k] or "") != (ev[k] or ""):
                diffs[k] += 1
        rows.append(dict(ring=x["ring"], aasta=y, ref=ref_, valjad="; ".join(bad) or "kõik samad"))
    rows.sort(key=lambda r: int(r["ring"]))
    fn = os.path.join(out_dir, f"vaibla_{year}_kordused_vordlus.csv")
    with open(fn, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["ring", "aasta", "ref", "valjad"])
        w.writeheader(); w.writerows(rows)
    same = sum(r["valjad"] == "kõik samad" for r in rows)
    print(f"{year}: {len(rows)} repeat rows, {same} identical in all fields; differing fields: {dict(diffs)}")


if __name__ == "__main__":
    main(int(sys.argv[1]))
