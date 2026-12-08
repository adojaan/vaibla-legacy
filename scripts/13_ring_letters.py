#!/usr/bin/env python3
"""Ring-series letters (Rõngakood:tähed) for old rings written without one (LOG §27).

Usage: python scripts/13_ring_letters.py   (after step 10 for all years; then
       rebuild the years with step 10 so that the letters are filled in)

In the 1980s-2000s the smallest series, X, was used without a letter (wren ...
great tit). The next sizes were P (Acrocephalus arundinaceus, shrikes,
nuthatch ...), H (thrushes ...), MH, U, E, T, L, R ...; a second letter T means
steel (PT, HT ...), the first letter is the size, except the old special series
MH. Today: X -> XA, XB ...; P -> PA, PT; H -> HK (ref/seeriad.csv).

Rules, in this order (a letter written in a source is never changed):
  K   manual table ref/rongatahed_kasitsi.csv (e.g. Kristjan's knowledge)
  X1  7-digit number = old X series
  X2  6-digit number 950000-999999 up to 1988 = X series before it reached
      1 000 000 (same small species, continued by 1046501 ... in 1987)
  B   the same ring string: a ring with a source letter, same number of digits,
      at most 10 numbers away and at most 15 seasons apart (any species)
  S   the same series nearby: a ring with a source letter, same number of digits,
      at most 50 000 numbers and 15 seasons away, of the same species or of a
      species allowed that ring size (ref/seeriad_liigid.csv); nearest wins
  J   continuation of a ring string resolved above (<= 10 numbers, <= 5 seasons)
  L   species alone, when its allowed rings are all of one size family and that
      family is not X (e.g. Porzana porzana -> MH); number not confirmed
Sources of lettered rings: all old seasons' outputs (letters from the sources
only: letters filled in by this step are ignored) and the modern table
"Kõik Vaibla rõngastused 2015-2026" (data/interim/modern, LOG §25), where many
old large-ring series are still in use.

Output: ref/rongatahed.csv (applied by step 10), data/out/kontroll/rongatahed_lahtised.csv
(rings still without a letter).
"""
import collections
import csv
import datetime as dt
import importlib.util
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("ys", os.path.join(HERE, "12_year_sheets.py"))
ys = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ys)
by = ys.by

YEARS = sorted(by.SOURCES)
MODERN = by.P("data", "interim", "modern", "koik_2015_2026__Sheet1.csv")
BLOCK, WINDOW, YEARS_APART, CONT_YEARS = 10, 50000, 15, 5
OLD_LETTER = {"X": "X", "P": "P", "H": "H", "MH": "MH", "U": "U", "E": "E", "T": "T",
              "L": "L", "R": "R", "A": "A", "S": "S", "SA": "SA", "G": "G", "F": "F"}


def family(letter):
    """ring series -> size family: PA/PT/PS -> P, HK/HT -> H, XB/C*/V* -> X ..."""
    s = letter.upper().rstrip("*")
    if s == "MH":
        return "MH"
    if s[:1] in "XCV":            # old X covered wren ... great tit (today X, C, V)
        return "X"
    if s in ("SA",):
        return "SA"
    return s[:1]


def species_families():
    """sp33 (lower) -> set of size families allowed today, via the template id's EURING."""
    ids = ys.species_ids()                      # sp33 -> "kõrkja-roolind 12430"
    allowed = {}
    for r in csv.DictReader(open(by.P("ref", "seeriad_liigid.csv"), encoding="utf-8")):
        try:
            allowed[int(float(r["EURING"]))] = r["Lubatud seeria(d)"]
        except ValueError:
            pass
    fams = {}
    for sp, tid in ids.items():
        m = re.search(r"(\d+)$", tid)
        s = allowed.get(int(m.group(1))) if m else None
        if s:
            fams[sp] = {family(t) for t in re.findall(r"[A-Z]+", s)}
    return fams


derived = by.derived_letters    # (number, species) filled in by step 10 from ref/rongatahed.csv


def old_rings():
    """(year, letter as in the sources, number str, species sp33, sheet) for all old seasons."""
    out = []
    for y in YEARS:
        der = derived(y)
        for kind in ("rongastused", "korduspyygid"):
            path = by.P("data", "out", str(y), f"vaibla_{y}_{kind}.csv")
            if not os.path.exists(path):
                continue
            for r in by.read_csv(path):
                n, sp = r["Rõngakood:numbrid *"].strip(), r["Liik *"].strip()
                t = r["Rõngakood:tähed"].strip().upper()
                if not n.isdigit():
                    continue
                if (n, sp) in der or (t == "X" and by.x_rule(n, y)):
                    t = ""                      # filled in by this step, not a source letter
                out.append((y, t, n, sp, kind))
    return out


def modern_rings():
    if not os.path.exists(MODERN):
        print("NB: modern table missing (", MODERN, ") - only old seasons used")
        return []
    rows = list(csv.reader(open(MODERN, encoding="utf-8")))
    h = rows[1]
    col = lambda name: next(i for i, x in enumerate(h) if x.startswith(name))
    ti, ni, li, ki = col("Rõngakood:tähed"), col("Rõngakood:numbrid"), col("Liik"), col("Kuupäev")
    out = []
    for r in rows[2:]:
        t, n = r[ti].strip().upper(), r[ni].strip()
        try:
            n = str(int(float(n)))
            y = (dt.date(1899, 12, 30) + dt.timedelta(days=int(float(r[ki])))).year
        except ValueError:
            continue
        sp = r[li].strip()
        sp = sp[:1].upper() + sp[1:].lower()
        if t:
            out.append((y, t, n, sp, "tänapäev"))
    return out


def main():
    fams = species_families()
    old = old_rings()
    lettered = [r for r in old if r[1]] + modern_rings()
    by_digits = collections.defaultdict(list)
    for y, t, n, sp, src in lettered:
        by_digits[len(n)].append((int(n), y, t, sp, src))
    for v in by_digits.values():
        v.sort()
    todo = sorted({(y, n, sp) for y, t, n, sp, k in old if not t})
    manual = by.read_csv(by.P("ref", "rongatahed_kasitsi.csv"))

    res = {}                                    # (year, number, species) -> dict

    def put(key, letter, rule, evidence, check="", same_species=False):
        sp = key[2].lower()
        # a ring of the same species with this letter = the old practice (e.g. Acr aru
        # and Alc att got H rings in 1987-92), so no warning then
        if not check and not same_species and sp in fams and family(letter) not in fams[sp]:
            check = f"liigile lubatud {'/'.join(sorted(fams[sp]))}, mitte {family(letter)}"
        res[key] = dict(aasta=key[0], number=key[1], liik=key[2], taht=letter, reegel=rule,
                        toend=evidence, kontrolli=check)

    for key in todo:
        y, n, sp = key
        num, d = int(n), len(n)
        m = next((r for r in manual if r["liik"] in ("", sp) and str(y) in r["aastad"].split()
                  and int(r["algus"]) <= num <= int(r["lopp"]) and int(r["numbrikohti"]) == d),
                 None)
        if m:
            put(key, m["taht"], "K", m["allikas"])
        elif d == 7:
            put(key, "X", "X1", "7-kohaline number = vana X-seeria (täheta)")
        elif d == 6 and num >= 950000 and y <= 1988:
            put(key, "X", "X2", "6-kohaline 95xxxx-99xxxx = X-seeria enne 1 000 000")
        elif d >= 4:      # 1-3 digit numbers are abbreviations, not ring strings
            cands = [c for c in by_digits.get(d, []) if abs(c[1] - y) <= YEARS_APART]
            fit = lambda c: (c[3].lower() == sp.lower()
                             or family(c[2]) in fams.get(sp.lower(), set()))
            near = lambda c: (abs(c[0] - num), abs(c[1] - y))
            block = [c for c in cands if abs(c[0] - num) <= BLOCK]
            window = [c for c in cands if abs(c[0] - num) <= WINDOW and fit(c)]
            # 1988 H 43729-43750 thrushes vs 1992 Acr aru 437xx (P): a series that
            # fits the species wins over a nearer one that does not
            # ... but the same ring string (<= 10 numbers) wins over a fitting series
            # that is far away (1990 Gal chl 27302: T 27304, not E 45605)
            pick, rule = None, None
            close = [c for c in window if abs(c[0] - num) <= 1000]
            if [c for c in block if fit(c)]:
                pick, rule = min([c for c in block if fit(c)], key=near), "B"
            elif block and not close:
                pick, rule = min(block, key=near), "B"
            elif window:
                pick, rule = min(window, key=near), "S"
            if pick:
                ev = (f"{pick[2]} {pick[0]} ({pick[1]}, {pick[3]}, {pick[4]}), "
                      f"vahe {abs(pick[0] - num)}")
                dist = abs(pick[0] - num)
                other = sorted({family(c[2]) for c in cands if fit(c)
                                and abs(c[0] - num) <= max(3 * dist, BLOCK)} - {family(pick[2])})
                put(key, OLD_LETTER.get(family(pick[2]), pick[2]), rule, ev,
                    f"lähedal ka seeria {'/'.join(other)}" if other else "",
                    same_species=pick[3].lower() == sp.lower())
    # X on a species that today gets larger rings: a habit of the time when it is
    # common (Lus lus, Cur nis, Den min: dozens of birds), a possible error when rare
    xsp = collections.Counter(k[2] for k, v in res.items() if v["reegel"] in ("X1", "X2"))
    for v in res.values():
        if v["reegel"] in ("X1", "X2") and v["kontrolli"]:
            v["kontrolli"] = ("" if xsp[v["liik"]] >= 5 else
                              v["kontrolli"] + f"; X-rõngaga ainult {xsp[v['liik']]} lindu – "
                              "liik või number vale?")
    # J: continuation of a resolved ring string
    changed = True
    while changed:
        changed = False
        done = [(int(k[1]), len(k[1]), k[0], v) for k, v in res.items()]
        for key in todo:
            if key in res:
                continue
            y, n, sp = key
            if len(n) < 4:
                continue
            hit = [x for x in done if x[1] == len(n) and abs(x[0] - int(n)) <= BLOCK
                   and abs(x[2] - y) <= CONT_YEARS]
            if hit:
                x = min(hit, key=lambda x: abs(x[0] - int(n)))
                put(key, x[3]["taht"], "J", f"sama rõngasjada: {x[3]['taht']} {x[0]} "
                    f"({x[2]}, {x[3]['liik']}; {x[3]['reegel']})",
                    same_species=x[3]["liik"].lower() == sp.lower())
                changed = True
    # L: species alone
    for key in todo:
        f = fams.get(key[2].lower(), set())
        if key not in res and len(f) == 1 and "X" not in f:
            L = OLD_LETTER.get(next(iter(f)), next(iter(f)))
            put(key, L, "L", f"liigi lubatud rõngad ainult {L}-suurus (ref/seeriad_liigid.csv)",
                "number ei kinnita – kontrolli")
    rows = sorted(res.values(), key=lambda r: (r["aasta"], int(r["number"]), r["liik"]))
    # X1/X2 are applied as rules by step 10 (x_rule); the table holds the rest
    by.write_rows(by.P("ref", "rongatahed.csv"), [r for r in rows if r["reegel"] not in ("X1", "X2")],
                  ["aasta", "number", "liik", "taht", "reegel", "toend", "kontrolli"])
    os.makedirs(by.P("data", "out", "kontroll"), exist_ok=True)
    by.write_rows(by.P("data", "out", "kontroll", "rongatahed_kontrolli.csv"),
                  [r for r in rows if r["kontrolli"]],
                  ["aasta", "number", "liik", "taht", "reegel", "toend", "kontrolli"])
    open_ = [dict(aasta=y, number=n, liik=sp, numbrikohti=len(n),
                  lubatud="/".join(sorted(fams.get(sp.lower(), set()))) or "?")
             for y, n, sp in todo if (y, n, sp) not in res]
    os.makedirs(by.P("data", "out", "kontroll"), exist_ok=True)
    by.write_rows(by.P("data", "out", "kontroll", "rongatahed_lahtised.csv"), open_,
                  ["aasta", "number", "liik", "numbrikohti", "lubatud"])
    c = collections.Counter(r["reegel"] for r in rows)
    print("rings without a source letter:", len(todo), "| letter found:", dict(sorted(c.items())),
          "| still open:", len(open_), "| to check:", sum(bool(r["kontrolli"]) for r in rows))
    print("letters (non-X):", dict(collections.Counter(r["taht"] for r in rows if r["taht"] != "X")))


if __name__ == "__main__":
    main()
