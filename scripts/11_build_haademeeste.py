#!/usr/bin/env python3
"""Häädemeeste (Pulgoja linnujaam) part of SUPER.DBF (KOHT = H) as a separate
output, same rules as Vaibla but never mixed with it (LOG §11.2, §23).

Usage: python scripts/11_build_haademeeste.py

Input:  data/interim/dbf_csv/SUPER.csv (step 01)
Output: data/out/haademeeste/<year>/haademeeste_<year>_rongastused.csv
        data/out/haademeeste/<year>/haademeeste_<year>_korduspyygid.csv
        data/out/haademeeste/<year>/haademeeste_<year>_kokkuvote.csv
        data/out/haademeeste/haademeeste_kontrolli.csv   (rows for manual check)

SUPER.DBF field notes (checked, LOG §23):
  KUUP, TP1-TP6  day serials with the Excel/Lotus epoch 1899-12-30 (verified on
                 the KOHT = V part: 7460/7460 equal to the X90/X91 dates)
  AKUP           day of year counted from 0 (= KUUP - 1 Jan); AASTA = yy
  KAALYM, KATASA, TBTASA, KOEF, POORD, PENT  derived analysis fields of the
                 1990s thesis work (rounded mass, indices, pentad) -> not output
  No SUGU field: sex is unknown (U).
"""
import collections
import datetime as dt
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("by", os.path.join(HERE, "10_build_year.py"))
by = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(by)

# Perm, T. (lõputöö, TÜ): "Häädemeeste Pulgoja linnujaam (58°06'N, 24°28'E)"
SITE = ("Pulgoja linnujaam, Häädemeeste vald, Pärnumaa", "58.10000", "24.46667")
EPOCH = dt.date(1899, 12, 30)
TP = ("TP1", "TP2", "TP3", "TP4", "TP5", "TP6")


def serial(v):
    v = (v or "").strip()
    return (EPOCH + dt.timedelta(days=int(v))).isoformat() if v.isdigit() else ""


def main():
    rows = [r for r in by.read_csv(by.P("data", "interim", "dbf_csv", "SUPER.csv"))
            if r["KOHT"] == "H"]
    check = []
    years = collections.defaultdict(lambda: ([], []))
    seen = collections.Counter(r["RONG"] for r in rows)
    for r in rows:
        ref_ = f"SUPER#{r['_recno']}"
        date = serial(r["KUUP"])
        d = dt.date.fromisoformat(date)
        # consistency of the stored helper fields
        if d.year % 100 != int(r["AASTA"]) or d.timetuple().tm_yday - 1 != int(r["AKUP"]):
            check.append({"rõngas": r["RONG"], "aasta": d.year, "küsimus":
                          f"KUUP {date} ei klapi AASTA/AKUP-iga", "viide": ref_})
        sp = by.species(r["LIIK"])
        wing = "" if by.num(r["TIIB"]) in ("", "0") else by.num(r["TIIB"])
        mass = "" if by.num(r["KAAL"]) in ("", "0") else by.num(r["KAAL"])
        fat = "" if r["RASV"].strip() in ("", "9") else r["RASV"].strip()
        age = by.age_code(r["VAN"])
        hour = r["KELL"].strip()
        notes = [f"allikas: SUPER.DBF (KOHT=H) {ref_}"]
        if not r["VAN"].strip():
            notes.append("vanus DBF-is tühi")
        if seen[r["RONG"]] > 1:
            notes.append("RÕNGAS MITMEL REAL")
        if sp == "ACROLA":
            check.append({"rõngas": r["RONG"], "aasta": d.year, "küsimus":
                          "ACROLA (tarna-roolind) – haruldane liik, kontrollida paberilt",
                          "viide": ref_})
            notes.append("haruldane liik, kontrollida")
        if int(r["RONG"]) < 1000000 and sp != "ACRARU":
            check.append({"rõngas": r["RONG"], "aasta": d.year, "küsimus":
                          f"{sp} lühikese (suure linnu) rõnganumbriga – liik või number vale?",
                          "viide": ref_})
            notes.append("lühike rõnganumber väikesel liigil, kontrollida")
        base = {"Rõngakood:tähed": "", "Rõngakood:numbrid *": r["RONG"],
                "Liik *": by.sp33(sp), "Sugu": "U", "Vanus *": age or "2",
                "Kuupäev *": by.ddmmyyyy(date),
                "Kellaaeg": f"{int(hour):02d}:00" if hour.isdigit() else "",
                "Asukoht": SITE[0], "Asukoht laiuskraad *": SITE[1],
                "Asukoht pikkuskraad *": SITE[2]}
        ring_row = dict(base, **{"Märkused": "; ".join(notes), "Mass": mass,
                                 "Rasvasus": fat, "Tiiva pikkus": wing})
        years[d.year][0].append(ring_row)
        # recaptures: one row per distinct date (Vaibla rule, LOG §11.6)
        tps = collections.Counter(serial(r[k]) for k in TP if r[k].strip())
        for tdate, n in sorted(tps.items()):
            tn = [f"taaspüük; allikas SUPER.DBF {ref_}"]
            if n > 1:
                tn.append(f"TP-väljadel sama kuupäev {n} korda")
            if tdate == date:
                tn.append("taaspüük rõngastamise päeval")
            if tdate < date:
                tn.append("TAASPÜÜK ENNE RÕNGASTUST, kontrollida")
                check.append({"rõngas": r["RONG"], "aasta": d.year, "küsimus":
                              f"taaspüük {tdate} on enne rõngastust {date}", "viide": ref_})
            if tdate[:4] != date[:4]:
                tn.append("taaspüük teisel aastal")
            krow = dict(base, **{"Kuupäev *": by.ddmmyyyy(tdate), "Kellaaeg": "",
                                 "Märkused": "; ".join(tn)})
            years[int(tdate[:4])][1].append(krow)

    root = by.P("data", "out", "haademeeste")
    for y, (ringings, recaps) in sorted(years.items()):
        out = os.path.join(root, str(y))
        os.makedirs(out, exist_ok=True)
        key = lambda x: (x["Kuupäev *"][6:] + x["Kuupäev *"][3:5] + x["Kuupäev *"][:2],
                         int(x["Rõngakood:numbrid *"]))
        by.write_rows(os.path.join(out, f"haademeeste_{y}_rongastused.csv"),
                      sorted(ringings, key=key), by.TEMPLATE_R)
        by.write_rows(os.path.join(out, f"haademeeste_{y}_korduspyygid.csv"),
                      sorted(recaps, key=key), by.TEMPLATE_K)
        c = collections.Counter(r["Liik *"] for r in ringings)
        k = collections.Counter(r["Liik *"] for r in recaps)
        summ = [{"liik": s, "rongastused": c[s], "korduspyygid": k[s]} for s in sorted(c | k)]
        summ.append({"liik": "KOKKU", "rongastused": len(ringings), "korduspyygid": len(recaps)})
        by.write_rows(os.path.join(out, f"haademeeste_{y}_kokkuvote.csv"), summ,
                      ["liik", "rongastused", "korduspyygid"])
        print(f"Häädemeeste {y}: {len(ringings)} birds, {len(recaps)} recaptures")
    by.write_rows(os.path.join(root, "haademeeste_kontrolli.csv"), check,
                  ["rõngas", "aasta", "küsimus", "viide"])
    print(f"{len(check)} rows to check")


if __name__ == "__main__":
    main()
