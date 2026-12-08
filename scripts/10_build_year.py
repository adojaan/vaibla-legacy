#!/usr/bin/env python3
"""Normalise all sources of one season, merge them per ring and write the
unified output (import-template layout) plus provenance and conflict tables.

Usage: python scripts/10_build_year.py 1991

Inputs (whatever exists for the year, see SOURCES):
  data/interim/dbf_csv/<X..>.csv, <ACRO..>.csv   (step 01)
  data/interim/ocr/<file>__Sheet1.csv           (step 03)
  raw/terje/<year>__<sheet>.csv                  (CSV export of Terje's sheet)
Outputs in data/out/<year>/:
  vaibla_<year>_rongastused.csv    one row per ringed bird (template columns)
  vaibla_<year>_korduspyygid.csv   one row per recapture (template columns)
  vaibla_<year>_paritolu.csv       per ring: which sources, value per source
  vaibla_<year>_konfliktid.csv     per ring+field disagreements and resolution
  vaibla_<year>_ocr_parandused.csv OCR ring/species/date cleaning log
  vaibla_<year>_kokkuvote.csv      species counts per source vs Koond
Rules are documented in docs/LOG.md §6, §11 and §12.
"""
import collections
import csv
import datetime as dt
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

# OCR layouts: column of ring, species, sex, age, hour, date ("sexage" = one
# column holding sex and age letters together)
LAYOUT_1991 = {"ring": "c0", "sp": "c1", "sex": "c2", "age": "c3", "hour": "c4", "date": "c5"}
LAYOUT_SKANN92 = {"ring": "c0", "sp": "c1", "sexage": "c2", "hour": "c3", "date": "c4"}
SOURCES = {
    # 1987: one record source -- "Vaibla 1987 kõik koos" (table of the 1987
    # Acrocephalus-project report, acroproject87). Terje's 1987 sheet and
    # "Vaibla tabel 1987" hold the same 1128 rows (copies, LOG §20), so they
    # are not merged as independent evidence.
    1987: {"tab": "sheets/vaibla_1987_koik_koos__Sheet1", "terje": False, "one_source": True},
    # 1988: Terje only (põhi + H/P large rings + recaptures), LOG §21
    1988: {"one_source": True},
    # 1989: VARIA'89 (damaged DBF, 543 usable records; tagged X) + Terje.
    1989: {"dbf_varia": "VARIA'89"},
    # 1990: X90 = all species (no biometrics on most rows); VAIBLA90 = the
    # Acrocephalus project file (= ACRO of later years, incl. ACRARU, with
    # biometrics; VASUPER's 1990 part is identical to it). No OCR.
    1990: {"dbf_x": "X90", "dbf_acro": "VAIBLA90"},
    1991: {"dbf_x": "X91", "dbf_acro": "ACRO91",
           "ocr": ("ocr/Vaibla1991_1__Sheet1", LAYOUT_1991)},
    1992: {"dbf_x": "X92", "dbf_acro": "ACRO92",
           "ocr": ("sheets/vaibla_iidsed__1992 skänn", LAYOUT_SKANN92),
           # "ocr2": "sheets/ocr_vb92aruanne_c__vb92aruanne_c.csv" -- NOT used: equals
           # X92 100 % on date/hour, i.e. corrected against / derived from the DBF (LOG §13)
           # Terje's 1992 sheet holds 36 birds with rings 1470357-1470392 that are
           # in no 1992 DBF/OCR; their species mix equals Koond 1993 exactly (LOG §13)
           "move_out": [(1470357, 1470392, 1993,
                         "Terje 1992 lehel, kuid liigijaotus = Koond 1993; puudub X92/OCR-ist")]},
    # 1993: no record-level DBF (X93 is only a species pivot) and no OCR; Terje is
    # the only record source, plus the 36 birds found on Terje's 1992 sheet.
    1993: {"move_in": [(1992, 1470357, 1470392)]},
}
# 2001-2008: one season table each (xls in Drive folder 2000d, converted to
# xlsx with Excel and to CSV by step 03; LOG §22). Koond 2001-2008 was counted
# from these same tables, so they are complete ringing lists.
for _y, _f in {2001: "Vaibla2001kõikviimane__Sheet1", 2002: "2002 kõik koos__Sheet1",
               2003: "2003 kõik koos__Sheet1", 2004: "2004 kõik koos__Sheet1",
               2005: "Vaibla 2005 rõngastusaruanne__Vaibla 2005 rõngastusaruanne",
               2006: "Vaibla 2006 rõngastusaruanne__Sheet1",
               2007: "Vaibla rõngastusaruanne 2007__Leht1",
               2008: "Vaibla 2008 rõngastusaruanne__Sheet1"}.items():
    SOURCES[_y] = {"tab": "xls2000_csv/" + _f, "terje": False, "one_source": True}
# Source priority when no majority exists (docs/LOG.md §6)
PRIORITY = ["X", "ACRO", "TERJE", "TAB", "OCR2", "OCR"]
OCRS = {"OCR", "OCR2"}
FIELDS = ["species", "sex", "age", "date", "hour", "wing", "mass", "fat"]
SITE = ("Vaibla, Kolga-Jaani vald, Viljandimaa", "58.40420", "26.07517")


def read_csv(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def ref(name, key, val):
    return {r[key]: r[val] for r in read_csv(P("ref", name))}


OLD2NEW = ref("species_old_to_new.csv", "old_code", "new_code")
AGE = ref("age_codes.csv", "old_code", "euring")
SEX = ref("sex_codes.csv", "old_code", "new_code")
KOOND = read_csv(P("ref", "koond_1987_1993.csv"))
KOOND2 = read_csv(P("ref", "koond_2001_2008.csv"))   # same Koond sheet, LOG §22
KNOWN_NEW = {r["code"] for r in KOOND + KOOND2}
# ring written down but no bird: "puudub" (1990s), "kadunud" = lost, "katki" = broken
NO_BIRD = {"PUUDUB": "liik 'puudub' (rõngas kirjas, lindu pole)",
           "KADUNUD": "rõngas kadunud (tabelis 'kadunud'), lindu pole",
           "KATKI": "rõngas katki (tabelis 'katki'), lindu pole"}
KNOWN = KNOWN_NEW | set(OLD2NEW) | set(NO_BIRD)
# bats ringed with bird rings: X90 VesNil/PleAur, VARIA'89 MYODAS, 2001 "suurkõrv"
NON_BIRDS = {"VESNIL", "PLEAUR", "MYODAS", "SUURKÕRV"}


def koond_counts(year):
    return {r["code"]: int(r[str(year)]) for r in (KOOND if year < 2000 else KOOND2)}


def species(code):
    c = (code or "").upper().replace(" ", "")
    return OLD2NEW.get(c, c)


def num(v):
    v = (v or "").strip().replace(",", ".")
    try:
        f = float(v)
    except ValueError:
        return ""
    return ("%g" % f)


def age_code(v):
    v = (v or "").strip().upper()
    return AGE.get(v, "?" + v)


def rec(src, ref_, ring, sp, sex, age, date, hour, wing="", mass="", fat="", **kw):
    r = dict(src=src, ref=ref_, ring=ring, species_orig=sp, species=species(sp),
             sex=sex, age=age, date=date, hour=hour, wing=wing, mass=mass, fat=fat)
    r.update(kw)
    return r


# ---------------------------------------------------------------- DBF
def ymd(v):
    v = (v or "").strip()
    return f"{v[:4]}-{v[4:6]}-{v[6:8]}" if len(v) == 8 else ""


def load_dbf(name, tag):
    """X/ACRO DBFs. Missing-value codes TIIB 0, KAAL 0.0, RASV 9 -> empty
    (LOG §11.3/§11.9). Returns (ringings, recaptures)."""
    rows = read_csv(P("data", "interim", "dbf_csv", name + ".csv"))
    out, recaps = [], []
    for r in rows:
        if not r["RONG"]:
            continue
        wing = "" if num(r.get("TIIB")) in ("", "0") else num(r.get("TIIB"))
        mass = "" if num(r.get("KAAL")) in ("", "0") else num(r.get("KAAL"))
        fat = "" if (r.get("RASV") or "").strip() in ("", "9") else r["RASV"].strip()
        hour = r.get("KELL", "").strip()
        out.append(rec(tag, f"{name}#{r['_recno']}", r["RONG"], r["LIIK"],
                       SEX.get(r.get("SUGU", "").strip(), "?" + r.get("SUGU", "")),
                       age_code(r.get("VAN")), ymd(r["KUUP"]), hour, wing, mass, fat))
        for k in ("TP1", "TP2", "TP3", "TP4", "TP5", "TP6"):
            if r.get(k):
                recaps.append(dict(src=tag, ref=f"{name}#{r['_recno']}.{k}",
                                   ring=r["RONG"], date=ymd(r[k])))
    return out, recaps


def load_varia(name, year, log):
    """VARIA'89: LIIK, KUU, PAEV, KELL, RONGAS, VANUS, SUGU, RASV, TIIB, KAAL,
    TAASP ("25.7" = recapture day.month). Content-damaged (LOG §18): ~2/3 of
    the records are zero-filled and some code fields hold garbage bytes.
    Zero-filled rows are skipped, garbage codes are logged and left empty."""
    rows = read_csv(P("data", "interim", "dbf_csv", name + ".csv"))
    out, recaps = [], []
    for r in rows:
        ring = (r.get("RONGAS") or "").strip()
        liik = (r.get("LIIK") or "").strip()
        try:
            mth, day = int(float(r.get("KUU") or 0)), int(float(r.get("PAEV") or 0))
        except ValueError:
            mth = day = 0
        ref_ = f"{name}#{r['_recno']}"
        if not liik and (not ring or ring == "0") and not mth:
            continue                              # zero-filled (damaged) record
        if not ring or ring == "0":
            log.append((ref_, "ring", ring, "", "VARIA: no ring, row skipped"))
            continue
        if liik and species(liik) not in KNOWN | NON_BIRDS:
            log.append((ref_, "species", liik, "", "VARIA: garbage bytes in LIIK -> empty"))
            liik = ""
        if not liik and not (mth and day):
            log.append((ref_, "ring", ring, "", "VARIA: damaged record (ring only), row skipped"))
            continue
        try:
            date = dt.date(year, mth, day).isoformat()
        except ValueError:
            date = ""
            log.append((ref_, "date", f"{day}.{mth}", "", "VARIA: invalid day/month"))
        van, sug = (r.get("VANUS") or "").strip(), (r.get("SUGU") or "").strip()
        age = AGE.get(van) if van in AGE else ""
        if van and van not in AGE:
            log.append((ref_, "age", van, "", "VARIA: garbage byte in VANUS -> empty"))
        sex = SEX.get(sug, "") if sug in SEX else ""
        if sug and sug not in SEX:
            log.append((ref_, "sex", sug, "", "VARIA: garbage byte in SUGU -> empty"))
        wing ="" if num(r.get("TIIB")) in ("", "0") else num(r.get("TIIB"))
        mass = "" if num(r.get("KAAL")) in ("", "0") else num(r.get("KAAL"))
        fat = (r.get("RASV") or "").strip()
        fat = "" if fat in ("", "9") or not fat.isdigit() else fat
        out.append(rec("X", ref_, ring, liik, sex, age or "2", date,
                       (r.get("KELL") or "").strip(), wing, mass, fat))
        # TAASP may hold several recapture dates: "24.7 28.7 10.8 01.9"
        for k, (d_, m_) in enumerate(re.findall(r"\b(\d{1,2})\.(\d{1,2})\b", r.get("TAASP") or "")):
            try:
                recaps.append(dict(src="X", ref=f"{ref_}.TAASP{k + 1}", ring=ring,
                                   date=dt.date(year, int(m_), int(d_)).isoformat()))
            except ValueError:
                log.append((ref_, "recapture", r.get("TAASP"), "", "VARIA: invalid TAASP date"))
    return out, recaps


def day_fraction(v):
    """xlsx time as a day fraction -> (hour, minute) strings."""
    v = (v or "").strip()
    if not re.fullmatch(r"0?\.\d+|0", v):
        return "", ""
    mins = round(float(v) * 24 * 60)
    return str(mins // 60), (f"{mins % 60:02d}" if mins % 60 else "")


def xl_date(v):
    """xlsx serial day number -> ISO date, '' if not a serial."""
    try:
        return (dt.date(1899, 12, 30) + dt.timedelta(int(float(v)))).isoformat()
    except (ValueError, TypeError):
        return ""


def recapture_dates(txt, year):
    """Recapture column of the season tables -> (ISO dates, remaining text).
    Forms seen: "24.7.,25.7."  "24.7;25.7"  "22. ja 23.08."  "20.,21.,22.7."
    "20.07.03., 21.07.03."  xlsx serials "37863"; a day-only token takes the
    month of the next full date. Other words ("haudelaik") are a remark.
    An invalid date comes back as ''."""
    parts, rest = [], []
    for t in re.split(r"[,;\s]+", txt):
        m = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.?(?:(\d{2,4})\.?)?", t)
        if m:
            yy = m[3] and int(m[3]) + (2000 if len(m[3]) == 2 else 0)
            parts.append([int(m[1]), int(m[2]), yy or year])
        elif re.fullmatch(r"\d{1,2}\.", t):
            parts.append([int(t[:-1]), None, year])
        elif re.fullmatch(r"3\d{4}", t):
            parts.append(xl_date(t))
        elif t and t != "ja":
            rest.append(t)
    out = []
    for i, p in enumerate(parts):
        if isinstance(p, str):
            out.append(p)
            continue
        if p[1] is None:   # month (and year) from the next full date
            nxt = next((q for q in parts[i + 1:] if isinstance(q, list) and q[1]), None)
            if nxt:
                p[1], p[2] = nxt[1], nxt[2]
        try:
            out.append(dt.date(p[2], p[1], p[0]).isoformat())
        except (TypeError, ValueError):
            out.append("")
    return out, " ".join(rest)


def load_tab(name, year, log):
    """Season tables in the 'kõik koos' layout: 1987 ('Vaibla 1987 kõik koos')
    and 2001-2008 (xls in 2000d, LOG §22). Columns, found by header name:
    Rõnga nr | Liik | Vanus (1a+, 1a, lv, pull) | Sugu (emane, isane) |
    Kuupäev (xlsx serial) | Kell (day fraction) | Taaspüügid [ja märkused]
    (recapture dates "1.8." / "04.08." / serials / free-text notes) | Märkused.
    Rings carry their series letter: "H-181053", "U473415", "MH 21343"."""
    rows = read_sheet_csv(P("data", "interim", name + ".csv"))
    age_ci = {k.lower(): v for k, v in AGE.items()}
    sex_ci = {k.lower(): v for k, v in SEX.items()}
    col = lambda r, *pre: next((k for k in r if any(k.startswith(p) for p in pre)), None)
    out, recaps = [], []
    for r in rows:
        kr = col(r, "Rõnga")
        raw = (r.get(kr) or "").strip()
        if not raw:
            continue
        ref_ = f"tab{year}/{os.path.basename(name)}#row{r['_row']}"
        m_ = re.fullmatch(r"([A-Z]*)[- ]?(\d+)(?:\.0+)?", raw.upper())
        if not m_:
            log.append((ref_, "ring", raw, "", "TAB: unreadable ring, row skipped"))
            continue
        letter, ring = m_.group(1), m_.group(2)
        d = (r.get("Kuupäev") or "").strip()
        date = xl_date(d) or ("?" + d if d else "")
        if date and not date.startswith("?") and date[:4] != str(year):
            # 2005 table: blocks dated 2006/2007 with the right day.month in the
            # ring sequence -> dates retyped later, Excel added the then-current
            # year (LOG §22.3). Day.month kept, year set to the season.
            if year < int(date[:4]) <= year + 15:
                log.append((ref_, "date", date, f"{year}{date[4:]}",
                            "TAB: later year added by Excel on retyping -> season year"))
                date = f"{year}{date[4:]}"
            else:
                log.append((ref_, "date", date, date, "TAB: date outside the season's year (kept)"))
        hour, minute = day_fraction(r.get("Kell"))
        van, sug = (r.get("Vanus") or "").strip().lower(), (r.get("Sugu") or "").strip().lower()
        notes = [(r.get("Märkused") or "").strip()]
        if sug and sug not in sex_ci:      # 2007: remarks typed into the sex column
            notes.append(r["Sugu"].strip())
            log.append((ref_, "sex", r["Sugu"].strip(), "", "TAB: remark in Sugu column -> Märkused"))
            sug = ""
        # recapture column: dates, xlsx serials and free text (e.g. "haudelaik")
        rk = col(r, "Taasp")
        txt = (r.get(rk) or "").strip() if rk else ""
        dates, rest = recapture_dates(txt, year)
        if any(not d for d in dates):
            log.append((ref_, "recapture", txt, "", "TAB: invalid recapture date skipped"))
        dates = [d for d in dates if d]
        if rest:
            notes.append(rest)
        out.append(rec("TAB", ref_, ring, (r.get("Liik") or "").strip(),
                       sex_ci.get(sug, ""), age_ci.get(van, "?" + van), date, hour,
                       minute=minute, letter=letter, srcnote="; ".join(n for n in notes if n)))
        for k, dd in enumerate(dates):
            recaps.append(dict(src="TAB", ref=f"{ref_}.TP{k + 1}", ring=ring, letter=letter,
                               date=dd))
    return out, recaps


# ---------------------------------------------------------------- OCR
OCR_DIGIT = str.maketrans({"O": "0", "o": "0", "D": "0", "Q": "0", "l": "1", "I": "1",
                           "i": "1", "j": "1", "J": "1", "|": "1", "!": "1", "/": "1",
                           "B": "8", "S": "5", "s": "5", "Z": "2", "z": "2", "b": "6",
                           "G": "6", "g": "9", "q": "9", "T": "7", "M": "4", "C": "0"})


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def clean_species(v, log, ref_):
    raw = v
    v = re.sub(r"[^A-Za-z0-9]", "", v or "").upper()
    v = v.translate(str.maketrans({"8": "B", "0": "O", "1": "I", "5": "S", "6": "G"}))
    if v and v[0] not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        v = v[1:]
    if len(v) == 7 and v[1:] in KNOWN:   # stray leading glyph (e.g. "i SYLBOR")
        v = v[1:]
    if v in KNOWN or not v:
        if v != (raw or "").strip().upper():
            log.append((ref_, "species", raw, v, "glyph cleanup"))
        return v
    # sorted(): KNOWN is a set, so without it a tie would be broken by string-hash
    # order and change between runs (1988 "mot lab": MOTALB vs MOTFLA, both lev=2)
    dists = {k: lev(v, k) for k in sorted(KNOWN)}
    d = min(dists.values())
    if d <= 2:
        tied = [k for k in dists if dists[k] == d]
        best = tied[0]
        note = f"nearest known code (lev={d})"
        if len(tied) > 1:
            note += f"; TIE {'/'.join(tied)}, first alphabetically taken – check"
        log.append((ref_, "species", raw, best, note))
        return best
    log.append((ref_, "species", raw, v, "UNRESOLVED"))
    return v


def clean_date(v, year):
    v = (v or "").translate(OCR_DIGIT)
    m = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{2})", v)
    if not m:
        return ""
    d, mth, y = map(int, m.groups())
    try:
        return dt.date(1900 + y, mth, d).isoformat()
    except ValueError:
        return f"?{v}"


def load_ocr(name, year, log, L):
    rows = read_csv(P("data", "interim", name + ".csv"))
    name = os.path.basename(name)
    def candidate(r):
        raw = r[L["ring"]]
        if not raw or not r.get(L["sp"]):
            return None, ""
        raw = re.sub(r"\.0+$", "", raw.strip())
        # "1495420 l", "l 1470010": a stray glyph separated by a space is not
        # part of the ring; keep the one token that holds >=4 digits
        toks = [re.sub(r"[^0-9]", "", t.translate(OCR_DIGIT)) for t in raw.split()]
        long_ = [t for t in toks if len(t) >= 4]
        if len(toks) > 1 and len(long_) == 1:
            return long_[0], ""
        cand = re.sub(r"[^0-9]", "", raw.translate(OCR_DIGIT))
        if len(cand) == 8 and cand[0] == "1":
            return cand[1:], "leading glyph dropped"
        return cand, ""

    cands = [candidate(r) for r in rows]
    out, prev = [], None
    for k, r in enumerate(rows):
        cand, note = cands[k]
        if cand is None:
            prev = None   # empty row = block boundary on the scanned page: no
            continue      # sequence continues across it (LOG §14.3)
        raw = r[L["ring"]]
        ref_ = f"{name}#row{r['_row']}"
        expected = str(prev + 1) if prev else None
        nxt = cands[k + 1][0] if k + 1 < len(cands) else None
        # the read value starts a consistent run of its own when the next row
        # reads as cand+1: then it is a jump in the ring sequence, not a misread
        starts_run = bool(cand) and cand.isdigit() and nxt == str(int(cand) + 1)
        ring = None
        if expected and cand == expected:
            ring = cand
        elif (expected and not starts_run and len(cand) == len(expected)
              and lev(cand, expected) <= 2):
            ring, note = expected, f"sequence-inferred (read {cand})"
        elif 4 <= len(cand) <= 7:
            ring = cand
        if ring is None:
            log.append((ref_, "ring", raw, "", "UNPARSEABLE row skipped"))
            continue
        if note:
            log.append((ref_, "ring", raw, ring, note))
        sp = clean_species(r[L["sp"]], log, ref_)
        if sp not in KNOWN:
            # species unreadable -> the whole row is OCR garbage (e.g. 1991
            # row980 "14Q^41Q PMV1 11R"); its ring would be a phantom bird
            log.append((ref_, "ring", raw, "", "UNREADABLE row skipped (species unresolved)"))
            prev = prev + 1 if prev else None   # the garbage row still used one ring
            continue
        prev = int(ring)
        if "sexage" in L:   # e.g. "E J", "IA", "J"
            letters = re.sub(r"[^A-Za-z]", "", r.get(L["sexage"], "")).upper()
            sex_raw = "".join(c for c in letters if c in "EI")
            age_raw = "".join(c for c in letters if c not in "EI")
        else:
            sex_raw = re.sub(r"[^A-Za-z]", "", r.get(L["sex"], "")).upper().replace("L", "I")
            age_raw = re.sub(r"[^A-Za-z]", "", r.get(L["age"], "")).upper()
        hour = re.sub(r"\.0+$", "", (r.get(L["hour"]) or "").strip())
        hour = re.sub(r"[^0-9]", "", hour.translate(OCR_DIGIT))
        date = clean_date(r.get(L["date"]), year)
        if sp == "PUUDUB":
            continue  # ring listed as missing/not used: not a bird (LOG §12)
        series = "x" if len(ring) == 7 and ring[:2] in ("13", "14") else "?"
        out.append(rec("OCR", ref_, ring, sp, SEX.get(sex_raw, "?" + sex_raw),
                       age_code(age_raw), date, hour.lstrip("0") or ("0" if hour else ""),
                       series=series))
    return out


def load_ocr2(name, year, log):
    """Cleaned 2020 OCR export (vb92aruanne_c): ring, species, sex, hour,
    xlsx-serial date, 3+3 code, HHMM, EURING age. Already digit-clean."""
    out = []
    for r in read_csv(P("data", "interim", name + ".csv")):
        ring = re.sub(r"\.0+$", "", (r["c0"] or "").strip())
        if not ring.isdigit():
            continue
        ref_ = f"{os.path.basename(name)}#row{r['_row']}"
        d = (r.get("c4") or "").strip()
        try:
            date = (dt.date(1899, 12, 30) + dt.timedelta(int(float(d)))).isoformat()
        except ValueError:
            date = "?" + d
        h = re.sub(r"\.0+$", "", (r.get("c3") or "").strip())
        sx = (r.get("c2") or "").strip().upper()
        age = (r.get("c7") or "").strip()
        sp = clean_species(r["c1"], log, ref_)
        if sp == "PUUDUB":
            continue
        out.append(rec("OCR2", ref_, ring, sp, SEX.get(sx, "?" + sx), age or "2", date,
                       h if h.isdigit() else "",
                       series="x" if len(ring) == 7 and ring[:2] in ("13", "14") else "?"))
    return out


def rematch_ocr(ocr, dbf, log):
    """A ring of a secondary source (OCR or Terje) absent from the reference pool
    `dbf` is most likely a misread/typo. If exactly one pool ring with the same
    species and date is the unique closest within edit distance 2 (or the ring
    is a suffix of exactly one such pool ring), and that pool ring was not itself
    present in this source, the row is assigned to it. Logged per row."""
    src_rings = {r["ring"] for r in ocr}
    for r in ocr:
        if r["ring"] in {x["ring"] for x in dbf}:
            continue
        pool = {x["ring"] for x in dbf if x["species"] == r["species"]
                and x["date"] == r["date"] and x["ring"] not in src_rings}
        suf = [c for c in pool if len(r["ring"]) < len(c) and c.endswith(r["ring"])]
        if len(suf) == 1 and len(r["ring"]) <= 3:
            log.append((r["ref"], "ring", r["ring"], suf[0],
                        "truncated ring: unique suffix match by species+date"))
            src_rings.add(suf[0])
            r["ring"] = suf[0]
    dbf_rings = {r["ring"] for r in dbf}
    by_key = collections.defaultdict(set)
    for r in dbf:
        by_key[(r["species"], r["date"])].add(r["ring"])
    by_sp = collections.defaultdict(set)
    for r in dbf:
        by_sp[r["species"]].add(r["ring"])
    ocr_rings = collections.Counter(r["ring"] for r in ocr)
    for r in ocr:
        if r["ring"] in dbf_rings:
            continue
        def best(pool, maxd):
            scored = sorted((lev(c, r["ring"]), c) for c in pool if not ocr_rings[c])
            scored = [s for s in scored if s[0] <= maxd]
            if scored and (len(scored) == 1 or scored[0][0] < scored[1][0]):
                return [scored[0][1]], scored[0][0]
            return [], None
        cands, d = best(by_key.get((r["species"], r["date"]), ()), 2)
        rule = f"matched to DBF ring by species+date (unique best, lev={d})"
        if not cands:  # date may be misread too: same species, ring 1 edit away
            cands, d = best(by_sp.get(r["species"], ()), 1)
            rule = "matched to DBF ring by species only (unique, lev=1); date compared later"
        if cands:
            log.append((r["ref"], "ring", r["ring"], cands[0], rule))
            ocr_rings[cands[0]] += 1
            r["ring"] = cands[0]
    return ocr


# ---------------------------------------------------------------- Terje
def read_sheet_csv(path):
    """CSV from step 03 (columns _row,c0..): first non-empty row is the header."""
    rows = read_csv(path)
    rows = [r for r in rows if any(v for k, v in r.items() if k != "_row")]
    if not rows:
        return []
    cols = [k for k in rows[0] if k != "_row"]
    header = [rows[0][c].strip() for c in cols]
    return [dict({h: r[c] for h, c in zip(header, cols) if h}, _row=r["_row"])
            for r in rows[1:]]


def terje_age(v):
    """Terje used EURING codes, but some rows kept the report's letter (e.g. V)."""
    v = (v or "").strip().upper()
    if not v:
        return "2"
    return AGE.get(v, v) if v.isalpha() else v


def load_terje(year, fixes=None):
    """Terje's re-keyed sheets, exported by scripts/00_fetch_sheets.sh and
    converted by step 03 into data/interim/sheets/terje_<year>__<tab>.csv.
    Date repairs are appended to `fixes` (the cleaning log)."""
    fixes = [] if fixes is None else fixes
    out, recaps = [], []
    base = P("data", "interim", "sheets")
    if not os.path.isdir(base):
        return out, recaps, False
    found = False
    prefix = f"terje_{year}__"
    for fn in sorted(os.listdir(base)):
        if not fn.startswith(prefix) or not fn.endswith(".csv"):
            continue
        found = True
        sheet = fn[len(prefix):-4]
        prev_md, in_run = None, False
        for r in read_sheet_csv(os.path.join(base, fn)):
            i = r["_row"]
            for k in ("Rõngakood:numbrid", "Vanus", "Rasvasus", "Kellaaeg"):  # xlsx floats "2.0"
                if re.fullmatch(r"\d+\.0+", (r.get(k) or "").strip()):
                    r[k] = r[k].strip().split(".")[0]
            ring = (r.get("Rõngakood:numbrid") or "").strip()
            if not ring:
                continue
            d = (r.get("Kuupäev") or "").strip()
            try:
                if re.fullmatch(r"\d+(\.0+)?", d):   # xlsx serial date
                    date = (dt.date(1899, 12, 30) + dt.timedelta(int(float(d)))).isoformat()
                else:
                    date = dt.datetime.strptime(d, "%d.%m.%Y").date().isoformat()
            except ValueError:
                date = "?" + d
            # Spreadsheet drag-fill artefact: the year counts up (1994, 1995, ...
            # 2002) while day and month stay those of the row above. Restore
            # the sheet's year when the run of wrong years starts at a row with
            # the same day.month as the row above (the run may then go on to
            # the next days with the wrong year copied along).
            md = date[4:] if not date.startswith("?") else None
            wrong = bool(md) and year < int(date[:4]) <= year + 15
            if wrong and (md == prev_md or in_run):
                fixed = f"{year}{md}"
                fixes.append((f"terje{year}/{sheet}#row{i}", "date", date, fixed,
                              "drag-fill year increment in Terje sheet (LOG §14.2)"))
                date = fixed
            in_run = wrong and (md == prev_md or in_run)
            prev_md = md
            t = (r.get("Kellaaeg") or "").strip()
            if re.fullmatch(r"0?\.\d+", t):           # xlsx time as day fraction
                mins = round(float(t) * 24 * 60)
                r["Kellaaeg"] = f"{mins // 60}:{mins % 60:02d}"
            ref_ = f"terje{year}/{sheet}#row{i}"
            # ring-series letter (1988, 1992-93 big rings: H, P, ...); "X" on the
            # 1992-93 main sheets is the default x series = no letter
            letter = (r.get("Rõngakood:tähed") or "").strip().upper()
            letter = "" if letter == "X" else letter
            hm = (r.get("Kellaaeg") or "").split(":")
            h = hm[0].strip()
            h = h.lstrip("0") or ("0" if h else "")
            minute = hm[1].strip() if len(hm) > 1 and hm[1].strip() not in ("", "00") else ""
            sx = (r.get("Sugu") or "").strip().upper()
            sx = SEX.get(sx, sx if sx in ("F", "M", "U") else "?" + sx)
            sp = r.get("Liik", "")
            if species(sp) not in KNOWN:   # keying typo, e.g. "Mos str" (LOG §14.4)
                sp = clean_species(sp, fixes, ref_)
            if "taasp" in sheet.lower():
                recaps.append(dict(src="TERJE", ref=ref_, ring=ring, date=date, letter=letter,
                                   species=species(sp), sex=sx, age=terje_age(r.get("Vanus")),
                                   hour=h, minute=minute))
                continue
            out.append(rec("TERJE", ref_, ring, sp, sx,
                           terje_age(r.get("Vanus")), date, h,
                           num(r.get("Tiiva pikkus")), num(r.get("Mass")),
                           (r.get("Rasvasus") or "").strip(), minute=minute, letter=letter))
    return out, recaps, found


# ---------------------------------------------------------------- merge
def norm(field, v):
    if v in (None, "", "?"):
        return ""
    if field == "sex" and v == "U":
        return ""
    if field == "age" and v == "2":
        return ""   # LV = unknown age: carries no information against 3/4
    return v


def resolve(field, vals):
    """vals: list of (src, value). Returns (value, status)."""
    # values that failed OCR parsing ('?...') carry no evidence
    filled = [(s, v) for s, v in vals if norm(field, v) != "" and not v.startswith("?")]
    distinct = {v for _, v in filled}
    if not filled:
        return "", "empty"
    if len(distinct) == 1:
        bad_ocr = any(s in OCRS and v.startswith("?") for s, v in vals)
        return filled[0][1], ("ocr_misread" if bad_ocr else
                              "agree" if len(filled) > 1 else "single")
    non_ocr = {v for s, v in filled if s not in OCRS}
    if len(non_ocr) == 1:
        # only OCR dissents from (agreeing) original sources: OCR misread
        return non_ocr.pop(), "ocr_misread"
    cnt = collections.Counter(v for _, v in filled)
    (top, n), *rest = cnt.most_common()
    if n > rest[0][1]:
        return top, "auto_majority"
    best = min(filled, key=lambda sv: PRIORITY.index(sv[0]))
    return best[1], "needs_review"


def main(year):
    cfg = SOURCES[year]
    ocr_log, records, recaps = [], [], []
    if "dbf_x" in cfg:
        a, b = load_dbf(cfg["dbf_x"], "X"); records += a; recaps += b
    if "dbf_acro" in cfg:
        a, b = load_dbf(cfg["dbf_acro"], "ACRO"); records += a; recaps += b
    if "dbf_varia" in cfg:
        a, b = load_varia(cfg["dbf_varia"], year, ocr_log); records += a; recaps += b
    if "tab" in cfg:
        a, b = load_tab(cfg["tab"], year, ocr_log); records += a; recaps += b
    terje, b, has_terje = (load_terje(year, ocr_log) if cfg.get("terje", True)
                           else ([], [], False))
    recaps += b
    for from_year, lo, hi in cfg.get("move_in", []):
        extra, _, _ = load_terje(from_year)
        for r in extra:
            if r["ring"].isdigit() and lo <= int(r["ring"]) <= hi:
                old = r["date"]
                r["date"] = str(year) + old[4:] if old[:4] == str(from_year) else old
                ocr_log.append((r["ref"], "date", old, r["date"],
                                f"moved from Terje {from_year} sheet to {year} (LOG §13.2)"))
                terje.append(r)
    dbf = [r for r in records if r["src"] in ("X", "ACRO")]
    ocr = []
    if "ocr" in cfg:
        ocr = rematch_ocr(load_ocr(*cfg["ocr"][:1], year, ocr_log, cfg["ocr"][1]),
                          dbf + terje, ocr_log)
    if "ocr2" in cfg:
        ocr += rematch_ocr(load_ocr2(cfg["ocr2"], year, ocr_log), dbf + terje, ocr_log)
    terje = rematch_ocr(terje, dbf + ocr, ocr_log)   # Terje typos (e.g. truncated rings)
    records += terje + ocr
    excluded = [r for r in records if r["species"] in NO_BIRD]
    for r in excluded:
        r["reason"] = NO_BIRD[r["species"]]
    records = [r for r in records if r["species"] not in NO_BIRD]
    # bats ringed with bird rings (X90: VesNil, PleAur): not birds, not in Koond
    bats = [r for r in records if r["species"] in NON_BIRDS]
    for r in bats:
        r["reason"] = f"nahkhiir ({r['species_orig']}), mitte lind; linnurõngas (LOG §17)"
    excluded += bats
    records = [r for r in records if r["species"] not in NON_BIRDS]
    for lo, hi, to_year, why in cfg.get("move_out", []):
        moved = [r for r in records if r["ring"].isdigit() and lo <= int(r["ring"]) <= hi]
        for r in moved:
            r["reason"] = f"tõstetud aastasse {to_year}: {why}"
        excluded += moved
        records = [r for r in records if r not in moved]
    # OCR rows repeating another season's report (same ring + species in that
    # season's DBF): the 1992 report re-sent part of earlier data (cover letter)
    other = {}
    for fn in os.listdir(P("data", "interim", "dbf_csv")):
        m_ = re.match(r"(X|ACRO)(\d\d)\.csv$", fn)
        if m_ and 1900 + int(m_.group(2)) != year:
            for r in read_csv(P("data", "interim", "dbf_csv", fn)):
                if r.get("RONG"):
                    other[(r["RONG"], species(r["LIIK"]))] = 1900 + int(m_.group(2))
    this_year = {r["ring"] for r in records if r["src"] not in OCRS}
    rep = [r for r in records if r["src"] in OCRS and r["ring"] not in this_year
           and (r["ring"], r["species"]) in other]
    for r in rep:
        r["reason"] = f"OCR kordab {other[(r['ring'], r['species'])]}. a aruannet (sama rõngas+liik)"
    excluded += rep
    records = [r for r in records if r not in rep]

    by_ring = collections.defaultdict(list)
    for r in records:
        by_ring[r["ring"]].append(r)

    merged, prov, conflicts, dups = [], [], [], []
    for ring, rs in sorted(by_ring.items(), key=lambda kv: int(kv[0])):
        # identical duplicates within one source -> keep one (LOG §11.9)
        seen, uniq = set(), []
        for r in rs:
            key = (r["src"],) + tuple(r[f] for f in FIELDS)
            if key in seen:
                dups.append((ring, r["ref"]))
                continue
            seen.add(key)
            uniq.append(r)
        # one ring on two birds: the original DBF has the ring on two rows with
        # different species (1991: 1470232 FICHYP + SYLBOR in X91, Terje and the
        # paper report) -> keep both birds, flagged for manual check (LOG §14.5).
        # Not for Terje alone: her block swaps (1992: 1450413-17) are keying errors
        multi = any(len({r["species"] for r in uniq if r["src"] == s}) > 1
                    for s in {r["src"] for r in uniq} & {"X", "ACRO"})
        groups = ([[r for r in uniq if r["species"] == sp]
                   for sp in sorted({r["species"] for r in uniq})] if multi else [uniq])
        letters = sorted({r.get("letter") for r in uniq if r.get("letter")})
        if len(letters) > 1:   # same number in two ring series = two birds
            multi = True
            groups = [[r for r in uniq if r.get("letter") == L
                       or (not r.get("letter") and L == letters[0])] for L in letters]
        if cfg.get("one_source") and len({r["src"] for r in uniq}) == 1:
            # The only source for the year (1987, 1988): nothing to vote with, so
            # every row is a bird, except a later row of the same species and
            # series = recapture entered on the ringing sheet (1988: 1125693
            # ACRSCH 29.07 + 30.07 with equal biometrics). Rows of different
            # species, or of one species on one day, are kept as separate birds
            # and flagged (1988: 996401 on five consecutive rows) (LOG §21).
            groups = []
            for r in sorted(uniq, key=lambda r: (r["date"], r["ref"])):
                first = next((g[0] for g in groups if g[0]["species"] == r["species"]
                              and g[0].get("letter") == r.get("letter")
                              and g[0]["date"] < r["date"]), None)
                if first:
                    recaps.append(dict(src=r["src"], ref=r["ref"], ring=ring,
                                       letter=r.get("letter", ""), date=r["date"],
                                       hour=r["hour"], minute=r.get("minute", ""),
                                       note="rõngastuslehel korduv kirje hilisema kuupäevaga"))
                    conflicts.append({"ring": ring, "field": "ring", "status": "needs_review",
                                      "chosen": f"taaspüük {r['date']} (rõngastatud "
                                                f"{first['date']})",
                                      "refs": f"{first['ref']};{r['ref']}"})
                else:
                    groups.append([r])
            multi = len(groups) > 1
        for uniq in groups:
            srcs = sorted({r["src"] for r in uniq}, key=PRIORITY.index)
            m = {"ring": ring, "sources": ";".join(srcs), "n_sources": len(srcs),
                 "refs": ";".join(r["ref"] for r in uniq),
                 "series": next((r.get("series") for r in uniq if r.get("series")), "x"),
                 "letter": next((r.get("letter") for r in uniq if r.get("letter")), ""),
                 "note": ("SAMA RÕNGAS KAHEL LINNUL allikas(t)es – kontrollida päevikust"
                          if multi else "")}
            p = {"ring": ring, "sources": m["sources"]}
            # Terje keeps exact minutes (e.g. 22:30); a DBF that rounded the
            # half hour up (VARIA'89: 23) agrees with it (LOG §18.3)
            exact = {(r["hour"], r.get("minute")) for r in uniq
                     if r["src"] == "TERJE" and r["hour"].isdigit()
                     and r.get("minute", "").isdigit() and int(r["minute"]) >= 30}
            for f in FIELDS:
                vals = [(r["src"], r[f]) for r in uniq]
                if f == "hour" and len(exact) == 1:
                    th = next(iter(exact))[0]
                    vals = [(s, th if s != "TERJE" and x.isdigit() and int(x) == int(th) + 1
                             else x) for s, x in vals]
                v, status = resolve(f, vals)
                m[f] = v
                p.update({f"{f}_{s}": "|".join(sorted({x for ss, x in vals if ss == s and x}))
                          for s in srcs})
                if status in ("auto_majority", "needs_review", "ocr_misread"):
                    conflicts.append({"ring": ring, "field": f, "status": status, "chosen": v,
                                      **{s: "|".join(sorted({x for ss, x in vals if ss == s}))
                                         for s in PRIORITY},
                                      "refs": m["refs"]})
            if multi:
                conflicts.append({"ring": ring, "field": "ring", "status": "needs_review",
                                  "chosen": f"kaks lindu: {m['species']}", "refs": m["refs"]})
            m["note"] = "; ".join([m["note"]] * bool(m["note"]) + sorted(
                {"tabelis: " + r["srcnote"] for r in uniq if r.get("srcnote")}))
            m["minute"] = next((r.get("minute") for r in uniq if r["src"] in ("TERJE", "TAB")
                                and r["hour"] == m["hour"] and r.get("minute")), "")
            m["species"] = species(m["species"])
            merged.append(m)
            prov.append(p)

    # A bird ringed in an earlier season (same number, series and species in
    # that season's output) is not a new bird: its row on this season's ringing
    # sheet is a recapture (1988: 985187 ACRSCH, ringed 29.07.1987) (LOG §21.2)
    earlier = earlier_ringings(year)
    old = [m for m in merged if m["ring"] in earlier
           and earlier[m["ring"]][2] == sp33(m["species"])
           and earlier[m["ring"]][3] == m.get("letter", "")]
    for m in old:
        recaps.append(dict(src=m["sources"].split(";")[0], ref=m["refs"], ring=m["ring"],
                           letter=m.get("letter", ""), date=m["date"], hour=m["hour"],
                           minute=m.get("minute", ""), species=m["species"], sex=m["sex"],
                           age=m["age"], note="rõngastuslehel, kuid rõngastatud varasemal aastal"))
        conflicts.append({"ring": m["ring"], "field": "ring", "status": "needs_review",
                          "chosen": f"taaspüük: rõngastatud {earlier[m['ring']][0]}",
                          "refs": m["refs"]})
    merged = [m for m in merged if m not in old]
    # recaptures: one row per distinct (ring, date); attributes from ringing record
    idx = {}
    for m in merged:
        idx.setdefault(m["ring"], m)
    rc = collections.defaultdict(list)
    for r in recaps:
        if r["date"]:
            rc[(r["ring"], r["date"])].append(r)
    recap_rows = []
    for (ring, date), rs in sorted(rc.items(), key=lambda kv: (int(kv[0][0]), kv[0][1])):
        letter = next((r.get("letter") for r in rs if r.get("letter")), "")
        base = idx.get(ring, {})
        if base and letter and base.get("letter") and base["letter"] != letter:
            base = {}                     # same number, other ring series
        notes = sorted({r["note"] for r in rs if r.get("note")})
        if not base:
            # no ringing this season: attributes from the recapture sheet, and
            # the ringing in an earlier season's output if there is one
            info = next((r for r in rs if r.get("species")), {})
            base = {"ring": ring, "letter": letter, "species": info.get("species", ""),
                    "sex": info.get("sex", ""), "age": info.get("age", ""), "sources": ""}
            e = earlier.get(ring)
            notes.append(f"rõngastatud {e[0]} ({e[1]}. a väljund, {e[2]})"
                         + (" – LIIK ERINEB, kontrollida" if e[2] != sp33(base["species"]) else "")
                         if e else "RÕNGASTAMISE KIRJE PUUDUB (ka varasemate aastate väljundis)")
        t = next(((r.get("hour"), r.get("minute")) for r in rs if r.get("hour")), ("", ""))
        recap_rows.append((base, ring, date, ";".join(sorted({r["src"] for r in rs})),
                           notes, t))

    out = P("data", "out", str(year))
    os.makedirs(out, exist_ok=True)
    write_template(out, year, merged, recap_rows)
    write_rows(os.path.join(out, f"vaibla_{year}_paritolu.csv"), prov)
    write_rows(os.path.join(out, f"vaibla_{year}_konfliktid.csv"), conflicts,
               ["ring", "field", "status", "chosen"] + PRIORITY + ["refs"])
    write_rows(os.path.join(out, f"vaibla_{year}_ocr_parandused.csv"),
               [dict(zip(["ref", "field", "raw", "clean", "rule"], x)) for x in ocr_log],
               ["ref", "field", "raw", "clean", "rule"])
    # possible OCR<->DBF pairs that the automatic rules did not merge (manual review)
    ocr_only = [m for m in merged if set(m["sources"].split(";")) <= OCRS]
    # pool: birds confirmed by at least one non-OCR source (DBF or Terje)
    dbf_only = [m for m in merged if set(m["sources"].split(";")) - OCRS]
    pairs = []
    for o in ocr_only:
        scored = sorted((lev(d["ring"], o["ring"]), d["ring"], d) for d in dbf_only
                        if d["species"] == o["species"])
        scored = [s for s in scored if s[0] <= 3 and s[0] == scored[0][0]]
        for dist, _, d in scored:  # closest DBF ring(s) only
            pairs.append({"ocr_ring": o["ring"], "dbf_ring": d["ring"],
                          "species": o["species"], "ocr_date": o["date"],
                          "dbf_date": d["date"], "ring_lev": dist,
                          "dbf_sources": d["sources"]})
    write_rows(os.path.join(out, f"vaibla_{year}_kontrolli_paarid.csv"), pairs,
               ["ocr_ring", "dbf_ring", "species", "ocr_date", "dbf_date", "ring_lev",
                "dbf_sources"])
    # OCR-only x-series ring that has a near pair among rings confirmed by the
    # independent sources -> probable OCR misread duplicate (LOG §12.7)
    if has_terje:
        paired = {p["ocr_ring"] for p in pairs}
        drop = {m["ring"] for m in ocr_only
                if m["ring"] in paired}
        for m in merged:
            if m["ring"] in drop:
                excluded.append({"ring": m["ring"], "src": "OCR", "ref": m["refs"],
                                 "species": m["species"], "date": m["date"]})
        merged = [m for m in merged if m["ring"] not in drop]
        write_template(out, year, merged, recap_rows)
    write_rows(os.path.join(out, f"vaibla_{year}_valja_jaetud.csv"),
               [{"ring": r["ring"], "src": r["src"], "ref": r["ref"],
                 "species": r["species"], "date": r["date"],
                 "pohjus": r.get("reason") or (
                     "ainult OCR, sama liigi lähedane (lev<=3) DBF/Terje rõngas olemas "
                     "-> tõenäoline OCR-i lugemisviga (vt kontrolli_paarid)")}
                for r in excluded], ["ring", "species", "date", "src", "ref", "pohjus"])
    write_rows(os.path.join(out, f"vaibla_{year}_duplikaadid.csv"),
               [{"ring": ring, "ref": ref_} for ring, ref_ in dups], ["ring", "ref"])
    summary(out, year, merged, [r for r in records if r["ring"] in {m["ring"] for m in merged}])
    print(f"{year}: {len(records)} source rows -> {len(merged)} birds, "
          f"{len(recap_rows)} recaptures, {len(conflicts)} field conflicts "
          f"({sum(c['status'] == 'needs_review' for c in conflicts)} need review), "
          f"{len(dups)} identical duplicates dropped, terje={'yes' if has_terje else 'NO'}")
    print("sources per bird:", dict(collections.Counter(m["sources"] for m in merged)))


TEMPLATE_R = ["Rõngakood:tähed", "Rõngakood:numbrid *", "Värvirõngad", "Täiendavad märgised",
              "Liik *", "Sugu", "Vanus *", "Pesakonna suurus", "Staatus", "Kuupäev *",
              "Kellaaeg", "Rõngastaja", "Kaasrõngastaja", "Asukoht", "Asukoht laiuskraad *",
              "Asukoht pikkuskraad *", "Kasti/võrgu/pesa nr", "Püügimeetod", "Seisund",
              "Leiu/püügi tingimused", "Meelitusvahendid", "Märkused", "Mass", "Rasvasus",
              "Tiiva pikkus", "Saba pikkus", "Sabasulgede vahe", "Jooksme pikkus",
              "Jooksme meetod", "Noka pikkus", "Noka meetod", "Pea üldpikkus",
              "Tagaküünise pikkus"]
TEMPLATE_K = (TEMPLATE_R[:2] + ["Uus rõnga kood"] + TEMPLATE_R[2:4] + ["Keskus"]
              + TEMPLATE_R[4:12] + ["Kaasrõngastaja 1", "Kaasrõngastaja 2", "Kaasrõngastaja 3"]
              + TEMPLATE_R[13:])


def earlier_ringings(year):
    """ring -> (date, year, species, letter) from the latest earlier season's output,
    for recaptures of birds not ringed this season (matched on number only)."""
    found = {}
    for y in sorted(SOURCES):
        path = P("data", "out", str(y), f"vaibla_{y}_rongastused.csv")
        if y >= year or not os.path.exists(path):
            continue
        der = derived_letters(y)
        for r in read_csv(path):
            n, t = r["Rõngakood:numbrid *"], r["Rõngakood:tähed"]
            # compare with the letter of the sources, not one filled in by LOG §27
            if (n, r["Liik *"]) in der or (t == "X" and x_rule(n, y)):
                t = ""
            found[n] = (r["Kuupäev *"], y, r["Liik *"], t)
    return found


def sp33(code):
    return code[:3].capitalize() + " " + code[3:].lower() if len(code) == 6 else code


def ddmmyyyy(iso):
    try:
        return dt.date.fromisoformat(iso).strftime("%d.%m.%Y")
    except ValueError:
        return iso


def write_template(out, year, merged, recap_rows):
    def base_row(m, date, extra_note):
        notes = [f"allikad: {m.get('sources', '')}"]
        if m.get("series") not in ("x", None):
            notes.append("rõngaseeria vana tähis teadmata (mitte x)")
        if m.get("note"):
            notes.append(m["note"])
        if extra_note:
            notes.append(extra_note)
        if m.get("letter"):
            notes.append("seeriatäht allika järgi (vt LOG §21)")
        h = m.get("hour", "")
        return {"Rõngakood:tähed": m.get("letter", ""), "Rõngakood:numbrid *": m.get("ring", ""),
                "Liik *": sp33(m.get("species", "")), "Sugu": m.get("sex", "") or "U",
                "Vanus *": m.get("age", "") or "2", "Kuupäev *": ddmmyyyy(date),
                "Kellaaeg": (f"{int(h):02d}:{int(m.get('minute') or 0):02d}"
                             if h.isdigit() else ""),
                "Asukoht": SITE[0], "Asukoht laiuskraad *": SITE[1],
                "Asukoht pikkuskraad *": SITE[2], "Märkused": "; ".join(notes)}
    rows = []
    for m in merged:
        r = base_row(m, m["date"], "")
        r.update({"Mass": m["mass"], "Rasvasus": m["fat"], "Tiiva pikkus": m["wing"]})
        rows.append(r)
    clog = []
    krows = []
    for m, ring, date, srcs, notes, (h, mi) in recap_rows:
        r = base_row(m, date, "; ".join([f"taaspüük; allikas {srcs}"] + notes))
        r["Rõngakood:numbrid *"] = ring
        r["Kellaaeg"] = f"{int(h):02d}:{int(mi or 0):02d}" if (h or "").isdigit() else ""
        krows.append(r)
    apply_corrections(year, rows, krows, clog)
    llog = apply_ring_letters(year, rows, krows)
    write_rows(os.path.join(out, f"vaibla_{year}_rongatahed.csv"), llog,
               ["leht", "number", "liik", "taht", "reegel", "toend", "kontrolli"])
    write_rows(os.path.join(out, f"vaibla_{year}_rongastused.csv"), rows, TEMPLATE_R)
    write_rows(os.path.join(out, f"vaibla_{year}_korduspyygid.csv"), krows, TEMPLATE_K)
    write_rows(os.path.join(out, f"vaibla_{year}_kasitsi_parandused.csv"), clog,
               ["staatus", "leht", "tähed", "number", "kuupäev", "väli", "vana", "uus",
                "põhjus", "kes"])


# ------------------------------------------------- ring-series letters (LOG §27)
def x_rule(number, year):
    """Old X series (smallest rings), written without a letter: 7-digit numbers, and
    6-digit 950000-999999 up to 1988, before the series reached 1 000 000."""
    return number.isdigit() and (len(number) == 7 or (len(number) == 6 and int(number) >= 950000
                                                      and year <= 1988))


def apply_ring_letters(year, rows, krows):
    """Fill an empty Rõngakood:tähed from ref/rongatahed.csv (scripts/13_ring_letters.py)
    or the X rule. A letter from a source or a manual correction is never changed.
    Returns the log of the non-X letters (step 13 ignores these as evidence)."""
    path = P("ref", "rongatahed.csv")
    table = {(r["number"], r["liik"]): r for r in read_csv(path)
             if r["aasta"] == str(year)} if os.path.exists(path) else {}
    log = []
    for leht, target in (("Rõngastused", rows), ("Korduspüügid", krows)):
        for r in target:
            n = r["Rõngakood:numbrid *"].strip()
            if r["Rõngakood:tähed"].strip() or not n:
                continue
            t = table.get((n, r["Liik *"]))
            if t:
                r["Rõngakood:tähed"] = t["taht"]
                note = f"rõngatäht {t['taht']} tuletatud ({t['reegel']}: {t['toend']})"
                if t["kontrolli"]:
                    note += f" – KONTROLLI: {t['kontrolli']}"
                log.append({"leht": leht, "number": n, "liik": r["Liik *"], **{
                    k: t[k] for k in ("taht", "reegel", "toend", "kontrolli")}})
            elif x_rule(n, year):
                r["Rõngakood:tähed"] = "X"
                note = ""                 # the default; documented in LOG §27 and Info
            else:
                continue
            parts = [p for p in r["Märkused"].split("; ")
                     if p != "rõngaseeria vana tähis teadmata (mitte x)"]
            r["Märkused"] = "; ".join(parts + [note] * bool(note))
    return log


def derived_letters(year):
    """(number, species) whose letter apply_ring_letters filled in that season."""
    path = P("data", "out", str(year), f"vaibla_{year}_rongatahed.csv")
    return {(r["number"], r["liik"]) for r in read_csv(path)} if os.path.exists(path) else set()


# ------------------------------------------------- manual corrections (LOG §26)
# Kept in the Google Sheet "Vaibla vanad andmed – parandused" (tabs Parandused,
# Lisatud linnud), exported by scripts/05_fetch_corrections.sh to ref/parandused/.
CORR_DIR = P("ref", "parandused")


def _corr(tab):
    path = os.path.join(CORR_DIR, tab + ".csv")
    if not os.path.exists(path):
        return []
    rows = read_sheet_csv(path)
    return [{k.strip(): (v or "").strip() for k, v in r.items() if k != "_row"} for r in rows
            if any((v or "").strip() for k, v in r.items() if k != "_row")]


def corr_species(v):
    """'Acr sch', 'ACRSCH', 'kõrkja-roolind 12430' -> 'Acr sch'."""
    v = v.strip()
    if re.fullmatch(r"[A-Za-z]{6}", v):
        return sp33(species(v.upper()))
    if re.fullmatch(r"[A-Za-z]{3} [A-Za-z]{3}", v):
        return sp33(species(v.replace(" ", "").upper()))
    return v


def apply_corrections(year, rows, krows, log):
    """Apply the confirmed rows of the corrections sheet to this season's output
    rows (template column names). A row whose 'Vana väärtus' is given but does not
    match the current value is not applied and is logged instead."""
    sheets = {"rõngastused": rows, "korduspüügid": krows}
    for c in _corr("Parandused"):
        if c.get("Aasta") != str(year):
            continue
        entry = {"leht": c.get("Leht", ""), "tähed": c.get("Rõngakood:tähed", ""),
                 "number": c.get("Rõngakood:numbrid", ""), "kuupäev": c.get("Kuupäev", ""),
                 "väli": c.get("Väli", ""), "vana": c.get("Vana väärtus", ""),
                 "uus": c.get("Uus väärtus", ""), "põhjus": c.get("Põhjus / allikas", ""),
                 "kes": c.get("Kes", "")}
        if c.get("Staatus", "").lower() == "ootel":
            log.append({"staatus": "ootel, rakendamata", **entry})
            continue
        target = sheets.get(entry["leht"].lower(), rows)
        hits = [r for r in target
                if r["Rõngakood:numbrid *"].lstrip("0") == entry["number"].lstrip("0")
                and r["Rõngakood:tähed"].upper() == entry["tähed"].upper()
                and (not entry["kuupäev"] or r["Kuupäev *"] == entry["kuupäev"])]
        if len(hits) != 1:
            log.append({"staatus": f"EI RAKENDATUD: {len(hits)} sobivat rida", **entry})
            continue
        r, field = hits[0], entry["väli"]
        if field.upper() == "KUSTUTA":
            target.remove(r)
            log.append({"staatus": "rakendatud (rida kustutatud)", **entry})
            continue
        key = next((k for k in r if k.rstrip(" *").lower() == field.rstrip(" *").lower()), None)
        if key is None:
            log.append({"staatus": "EI RAKENDATUD: tundmatu väli", **entry})
            continue
        if entry["vana"] and r[key] != entry["vana"]:
            log.append({"staatus": f"EI RAKENDATUD: praegune väärtus '{r[key]}'", **entry})
            continue
        new = corr_species(entry["uus"]) if key == "Liik *" else entry["uus"]
        entry["vana"] = r[key]
        r[key] = new
        r["Märkused"] = "; ".join(x for x in [r["Märkused"], f"käsitsi parandus: {key} "
                                  f"'{entry['vana']}' -> '{new}' ({entry['põhjus']})"] if x)
        log.append({"staatus": "rakendatud", **entry})
    for c in _corr("Lisatud linnud"):
        if c.get("Aasta") != str(year) or c.get("Staatus", "").lower() == "ootel":
            continue
        target = krows if c.get("Leht", "").lower() == "korduspüügid" else rows
        r = {k: "" for k in (TEMPLATE_K if target is krows else TEMPLATE_R)}
        r.update({"Rõngakood:tähed": c.get("Rõngakood:tähed", ""),
                  "Rõngakood:numbrid *": c.get("Rõngakood:numbrid", ""),
                  "Liik *": corr_species(c.get("Liik", "")), "Sugu": c.get("Sugu", "") or "U",
                  "Vanus *": c.get("Vanus", "") or "2", "Kuupäev *": c.get("Kuupäev", ""),
                  "Kellaaeg": c.get("Kellaaeg", ""), "Mass": c.get("Mass", ""),
                  "Rasvasus": c.get("Rasvasus", ""), "Tiiva pikkus": c.get("Tiiva pikkus", ""),
                  "Asukoht": SITE[0], "Asukoht laiuskraad *": SITE[1],
                  "Asukoht pikkuskraad *": SITE[2],
                  "Märkused": "; ".join(x for x in [c.get("Märkused", ""),
                                        f"käsitsi lisatud ({c.get('Allikas', '')})"] if x)})
        target.append(r)
        log.append({"staatus": "lisatud", "leht": c.get("Leht", "") or "Rõngastused",
                    "tähed": r["Rõngakood:tähed"], "number": r["Rõngakood:numbrid *"],
                    "kuupäev": r["Kuupäev *"], "väli": "", "vana": "", "uus": r["Liik *"],
                    "põhjus": c.get("Allikas", ""), "kes": c.get("Kes", "")})


def write_rows(path, rows, fields=None):
    fields = fields or sorted({k for r in rows for k in r}, key=lambda k: (k != "ring", k))
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def summary(out, year, merged, records):
    k = koond_counts(year)
    merged_c = collections.Counter(m["species"] for m in merged)
    per_src = {s: collections.Counter(species(r["species"]) for r in records if r["src"] == s)
               for s in PRIORITY}
    rows = []
    for code in sorted(set(k) | set(merged_c)):
        if not k.get(code) and not merged_c.get(code):
            continue
        rows.append({"liik": code, "koond": k.get(code, 0), "yhendatud": merged_c.get(code, 0),
                     "vahe": merged_c.get(code, 0) - k.get(code, 0),
                     **{s: per_src[s].get(code, 0) for s in PRIORITY}})
    rows.append({"liik": "KOKKU", "koond": sum(k.values()), "yhendatud": len(merged),
                 "vahe": len(merged) - sum(k.values()),
                 **{s: sum(per_src[s].values()) for s in PRIORITY}})
    write_rows(os.path.join(out, f"vaibla_{year}_kokkuvote.csv"), rows,
               ["liik", "koond", "yhendatud", "vahe"] + PRIORITY)


if __name__ == "__main__":
    main(int(sys.argv[1]))
