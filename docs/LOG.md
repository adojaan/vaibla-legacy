# Vaibla vanade rõngastusandmete päästmine (1987–2008) — uurimislogi ja tööplaan

Versioon 0.1 · 2026-12-07 · koostas Claude (Opus 5.5) koos Kristjaniga

---

## 1. Eesmärk

Koondada kõik Vaibla vanad rõngastusandmed (1987–1993 ning 2001–2008) ühtsesse, praeguste
„Vaibla rõngastusaruanne …“ failidega sarnasesse vormingusse (Google Sheets, hiljem ka andmebaas).
Iga kirje juures peab olema näha, **mis allikast** see tuli, **mitu allikat seda kinnitavad** ja **mis vastuolud** on.
Töö peab olema dokumenteeritud nii, et sellest saaks kirjutada teadusartikli (andmete päästmise metoodika).

## 2. Uurimisküsimused

1. **Q1 – Säilivus:** kas 30+ aasta vanused DBF-failid (osaliselt 8" flopidelt) on loetavad ja terviklikud?
2. **Q2 – Katvus:** kui suur osa iga aasta rõngastustest (koondtabeli järgi) on mingis digitaalses allikas olemas kirje tasemel?
3. **Q3 – Kattuvus ja täiendavus:** mil määral allikad (DBF, OCR, Terje uussisestus) kordavad ja mil määral täiendavad teineteist?
4. **Q4 – Täpsus:** kui suur on veamäär igas allikatüübis (OCR vs käsitsi sisestus vs algne DBF), mõõdetuna allikate omavahelise kokkulangevusega?
5. **Q5 – Ühtlustamine:** kuidas teisendada ajaloolised koodid (liigilühendid, vanusekoodid, rõngaseeriad ilma tähtedeta) tänapäevasesse vormingusse ilma infot kaotamata?

## 3. Inventuur — mis materjal on olemas

Juurkaust: `orn/Vaibla/vanad` (Drive, ka lokaalselt sünkroonitud `I:\My Drive\orn\Vaibla\vanad`).

### 3.1 `dbfid/` — algsed dBase-failid

Kõik DBF-id on dBase III (0x03), kooditabel ilmselt CP775/866 (balti). Loetud oma Pythoni-lugejaga, ilma lisateekideta.

| Fail | Muudetud | Kirjeid | Aasta(d) | Sisu | Märkused |
|---|---|---|---|---|---|
| VARIA'89.DBF | 2001-01-26 | 2 720 | 1989 | kõik liigid, väljad KUU/PAEV/KELL/RONGAS/VANUS/SUGU/RASV/TIIB/KAAL/TAASP | **Vigane:** 2 158 kirjel LIIK tühi, VANUS-väljas prügimärgid. Rõngad 7…1 301 000 |
| VAIBLA90.DBF | 1995-02-18 | 5 282 | 1990 | ainult *Acrocephalus* (5 liiki), biomeetria + taaspüügid TP1–TP6 | identne failiga „VAIBLA90 - Copy“ |
| X90.DBF | 1993-08-01 | 10 506 | 1990 | kõik liigid (57), rõngad 1351751–1385000 | 41 kirjel kuupäev puudu; 3 503 kirjel puudub biomeetria, mis VAIBLA90-s on |
| ACRO91.DBF | 1995-03-09 | 2 178 | 1991 | *Acrocephalus* + TP | 1 kirje aastaga „1909“ (sisestusviga) |
| X91.DBF | 1994-12-15 | 3 341 | 1991 | kõik liigid (45) | 6 kuupäevata; 2 korduvat rõngast; VAN koodid A/J/P/E/V |
| ACRO92.DBF | 1995-02-01 | 3 908 | 1992 | *Acrocephalus*, ainult RONG/LIIK/SUGU/VAN/KELL/KUUP/TP1–2 | |
| X92.DBF | 1995-02-01 | 6 201 | 1992 | kõik liigid (51), rõngad 1450001–1499600 | 5 täiesti tühja kirjet; 27 kuupäevata |
| X93.DBF | 2001-01-26 | 32 | 1993 | **ainult liigikoond** (pivot), kokku 982 | kirjeid ei ole |
| VASUPER.DBF | 1995-03-09 | 11 368 | 1990–92 | = VAIBLA90 + ACRO91 + ACRO92 (V = Vaibla) | identne „VASUPER - Copy“-ga |
| SUPER.DBF | 1995-03-21 | 18 959 | 1990–94 | *Acrocephalus* „superbaas“: VASUPER (KOHT=V) + 7 591 kirjet KOHT=H (1991–1994) | arvutatud väljad (KATASA, TBTASA, AKUP, PENT…); 658 KAAL / 600 TIIB / 506 RASV erinevust võrreldes VASUPER-iga → **parandatud versioon?** |

**Järeldus Q1:** kõik failid on struktuurselt terved (failisuurus = päis + kirjed + EOF-bait, 0 kustutatud kirjet).
Ainuke sisuliselt rikutud fail on **VARIA'89** (LIIK enamikul kirjetel kadunud, prügimärgid) — kooskõlas sellega, et see päästeti hiljem (failikuupäev 2001).
„- Copy“ failid on md5 järgi bait-baidilt identsed → võib arhiivi jätta, töötlusest välja.

### 3.2 Sheet „Vaibla iidsed“

Lehed vastavad DBF-idele: X92, X91, X90, vasuper, 89_vigane, a90, a91, a92, acr_super + „1992 skänn“ (OCR tekst).
Ridade arv klapib DBF-idega (+päis), v.a **89_vigane: 2 685 rida vs 2 720 kirjet DBF-is (~35 puudu)** → DBF on täielikum.
Järeldus: sheet ei lisa DBF-idele uut infot (v.a võimalikud käsitsi parandused – kontrollida diff'iga), seega **algallikaks võtame DBF-id**.
„1992 skänn“ on toores OCR-tekst saatekirjast alates — vajab parsimist, mitte kasutamist tabelina.

### 3.3 `ocrid/` — skannid ja OCR katsetused

* `Vaibla170793_1992aruanne.pdf` (25 MB), `vaibla92_1.pdf`, `vb92aruanne{,_a,_b,_c}/` (FineReaderi projektid, lehed TIFF-idena), `vb92aruanne_c.csv/.txt/.xlsx`, `vaibla92_1*.xlsx` (ABBYY + Readiris katsetused), `*.blk/.fbt` (FineReaderi mallid).
* `1991/`: `Vaibla1991-1..3.pdf`, `Vaibla1991_1.xlsx`, FineReaderi projekt `91aruanne/` (lk 0073…).
* `acroproject87/`: FineReaderi projekt (lk 0001…) 1987 *Acrocephalus*-projekti aruanne; `Vaibla 1987 kõik koos.xls`.
* `1992 import` (gsheet).
* Lehepildid on FineReaderi sisevormingus (`Image/bwPage.frdat`/`.tiff`) — kokku ~2 260 pildifaili.

### 3.4 `iidsed-terje/` — tänapäevane uussisestus paberkaustadest

Otseteed 7 sheetile: 1987, 1988, 1989, 1990, 1991, 1992, 1993. Vorming juba **RG/EURING-laadne**:
`Eesnimi | Perek.nimi | Rõngakood:tähed | Rõngakood:numbrid | Liik ("rip rip") | Sugu | Vanus (EURING 3/4…) | Asukoht | Kuupäev | Kellaaeg | Tiib | Mass | Rasvasus`.
Täht: 1992 „X“, 1989 tühi. **1989 Terje-lehes on rõngad 1183001… mida VARIA'89 DBF-is pole** → allikad täiendavad teineteist.

### 3.5 `2000d/` — 2001–2008 xls

`Vaibla2001kõikviimane.xls`, `2002/2003/2004 kõik koos.xls`, `Vaibla 2005–2008 rõngastusaruanne.xls`. Eeldatavalt ühtlases vormingus; 2009–2014 andmeid ei ole (ka koondtabelis pole neid aastaid).

### 3.6 Referents: „Vaibla püügiarvud 1987–2026“ → leht **Koond**

Liik × aasta arvud, kokku: 1987 **1 205**, 1988 **2 444**, 1989 **6 396**, 1990 **11 646**, 1991 **3 500**, 1992 **6 377**, 1993 **1 000**.
Lehed „Vanad nimed“, „Lisaliigid“, „Liigid“ – liigikoodide vastavus.

## 4. Esmane katvusanalüüs (Q2, Q3)

| Aasta | Koond | DBF kirjeid (kõik liigid) | Märkus |
|---|---|---|---|
| 1987 | 1 205 | – | ainult OCR (acroproject87, „1987 kõik koos.xls“) + Terje |
| 1988 | 2 444 | – | ainult Terje (+ võimalikud skannid?) |
| 1989 | 6 396 | 2 720 (vigane) | DBF katab ≤43%; Terje + VARIA'89 kokku |
| 1990 | 11 646 | X90 10 506 + VAIBLA90-st 182 ACRARU (40xxx rõngad) = 10 688 | ~960 puudu → Terje/OCR |
| 1991 | 3 500 | X91 3 341 | ACRSCH 1 469 = koond 1 469 ✓ |
| 1992 | 6 377 | X92 6 196 | ACRSCH 2 700 = koond ✓; ülejäänu OCR „1992 aruanne“ / Terje |
| 1993 | 1 000 | X93 ainult koond (982) | kirjed ainult Terje lehes |

Allikate kattuvus rõnganumbri järgi (DBF-id omavahel):
* VAIBLA90 ⊂ X90 (5 100 ühist; 182 ACRARU suurt rõngast ainult VAIBLA90-s). **X90-l puudub biomeetria 3 503 kirjel, mis VAIBLA90-s olemas** → ühendamisel võtta väljade kaupa.
* ACRO91 ∩ X91 = 2 111 / 2 178; ACRO92 ∩ X92 = 3 802 / 3 908. **Puuduvad 67 + 106 (ja 1990: 182) on täpselt kõik ACRARU (rästas-roolind) kirjed** — suured rõngad (seeria 40xxx) olid eraldi ja X-failidesse (väikesed rõngad) ei läinud. ACRO-failid on seega ainus digitaalne rästas-roolinnu allikas 1990–92.
* SUPER (KOHT=V) = VASUPER; **KOHT=H 7 591 kirjet (1991–1994) on teine püügikoht** — täpsustada (vt küsimused).

## 5. Andmemudel (siht)

Üks rida = üks püük (rõngastamine või taaspüük), veerud nagu tänapäeva rõngastusaruandes (+ päritolu):

```
record_id | aasta | kuupaev | kell | rongas_seeria | rongas_nr | rongas_taht_orig | liik_kood_6 (ACRSCH) |
liik_kood_orig | vanus_euring | vanus_orig | sugu | tiib | mass | rasv | puugi_tyyp (R/T) | koht |
allikad (nt "X90;VAIBLA90;TERJE90") | allikate_arv | konflikt (Y/N) | otsus | markus
```

Lisatabelid:
* `allikad_raw` — iga allika iga rida muutmata kujul (+ fail, rida/lk), et kõik oleks jälgitav.
* `konfliktid` — rõngas, väli, väärtused allikate kaupa, automaatne soovitus, inimese otsus, põhjendus.
* `koodid` — liigikoodide (vana → uus), vanusekoodide (A/J/P/E/V/O → EURING), rõngaseeriate (ilma täheta → X; hiljem P…) vastavus.
* `aasta_kokkuvote` — kirjete arv liigiti vs Koond, erinevus.

## 6. Ühtlustamise ja otsustamise loogika

1. **Võti** = (aasta, rõnganumber). Sama rõngas samal aastal mitmes allikas = sama sündmus, kui kuupäev ±1 p ja liik ühtivad; muidu konflikt.
2. **Väljade kaupa ühendamine:** täidetud väärtus võidab tühja; kui kaks täidetud väärtust erinevad → konflikt.
3. **Allikate usaldusjärjestus vaikimisi** (muudetav): DBF (originaal, sisestatud kohe) > Terje (käsitsi paberilt) > OCR. Erand: SUPER parandused vs VASUPER — otsustada pärast mustri vaatlemist.
4. **Konflikti lahendamine:** ≥2 allikat ühel meelel vs 1 → enamus; muidu märgitakse käsitsi kontrolliks (vajadusel vaadata skanni/paberit).
5. **Koond kui kontroll:** iga aasta+liigi kirjete arv võrreldakse Koondiga; erinevus > 0 → uurida.
6. **OCR-i kasutus:** esmalt mitte allikana, vaid (a) puuduvate kirjete leidmiseks ja (b) veamäära mõõtmiseks vs DBF/Terje. Uut OCR-i teha ainult lehtedele, mida teistes allikates pole.
7. Iga teisendus ja otsus logitakse (artikkel!): skript + versioon + sisend → väljund.

## 7. Tehniline lähenemine

Soovitan **väikest tarkvaraprojekti** (git, nt `vaibla-legacy`), sest andmemaht (~45 000 kirjet + ~2 000 skannilehte) on Sheets-käsitööks liiga suur ja korratavus on artikli jaoks oluline.

* `raw/` — DBF-id, Sheets'i CSV-ekspordid (muutmata, md5-ga).
* `scripts/` — Python (venv: `pandas`, `xlrd`, `openpyxl`, `dbfread`; OCR jaoks Tesseract/ABBYY ekspordid).
  * `01_dbf_to_csv.py` (olemas prototüüp), `02_sheets_export.py`, `03_xls_2000d.py`, `10_normalize.py`, `20_merge.py`, `30_report.py`.
* `out/` — ühtlustatud CSV-d → laaditakse Google Sheetsi (iga aasta oma leht/fail) ja hiljem Cloud SQL / Postgres.
* `docs/LOG.md` — see dokument, täieneb iga sammuga.

Märkus: arvutis puudub Windowsi Python; WSL Ubuntu python3 on olemas, aga ilma teekideta → vaja `pip install` venv'i.

## 8. Tööplaan (aasta-aastalt)

| # | Etapp | Sisu | Väljund |
|---|---|---|---|
| 0 | Projekti alus | git-repo, venv, raw-failide koopia + md5, koodiraamatud (liik/vanus/rõngas) | repo, `koodid.csv` |
| 1 | **1991** (pilootaasta) | X91 + ACRO91 + Terje 1991 + OCR 1991 näidis; ühendamine, konfliktid, võrdlus Koondiga | 1991 ühtlustatud leht + metoodika valideeritud |
| 2 | 1992 | X92 + ACRO92 + Terje + „1992 skänn“/vb92 OCR | 1992 leht, OCR veamäär |
| 3 | 1990 | X90 + VAIBLA90 + SUPER-i parandused + Terje | 1990 leht |
| 4 | 1989 | VARIA'89 (vigane) + Terje 1989; LIIK taastamine rõngaseeriate/teiste väljade abil | 1989 leht |
| 5 | 1993 | Terje 1993 vs X93 koond | 1993 leht |
| 6 | 1987–1988 | Terje + acroproject87 OCR + „1987 kõik koos.xls“ | 1987, 1988 lehed |
| 7 | 2001–2008 | xls → sama vorming (eeldatavalt lihtne) | 8 lehte |
| 8 | „H“-koha andmed | otsustada, kas kuuluvad projekti | eraldi tabel |
| 9 | Andmebaas + kokkuvõte | ühtne tabel kõigist aastatest, laadimine DB-sse; statistika artikliks (katvus, veamäärad allikatüübiti) | DB, joonised |

Miks 1991 esimesena: väikseim aasta, kus on kõik kolm allikatüüpi (DBF ×2, Terje, OCR) ja DBF *Acrocephalus* klapib Koondiga täpselt → hea metoodika testimiseks.

## 9. Lahtised küsimused Kristjanile

1. Mis koht on SUPER.DBF-is **KOHT = H** (1991–1994, 7 591 kirjet, rõngad kuni 5 917 185)? Kas kuulub sellesse töösse?
2. Millise täpse vorminguga on praegused „Vaibla rõngastusaruanne …“ failid (link ühele, nt 2025)? Kas siht on see või RG/EURING import (nagu Terje lehed)?
3. Kas 1988 kohta on skanne/aruandeid, mida ma ei leidnud? Kas Terje lehti oli rohkem (1990 näiteks — leidsin otsetee, aga kas täielik)?
4. Kas SUPER.DBF-i KAAL/TIIB/RASV erinevused VASUPER-ist on teadaolevad parandused (nt Acrocephalus-projekti kontroll)?
5. Kas võib teha uue git-repo (kus? sinu Gitea `git.5dvision.ee` või GitHub)?
6. Taaspüügid (TP1–TP6 DBF-ides, TAASP) — kas soovid need eraldi taaspüügi-ridadena nagu tänapäeva aruandes?

## 10. Tegevuslogi

| Kuupäev | Tegevus | Tulemus |
|---|---|---|
| 2026-12-07 | Drive'i kaustade inventuur (lokaalne sünk `I:\My Drive\orn\Vaibla\vanad`) | vt §3 |
| 2026-12-07 | DBF-ide md5; „- Copy“ failid identsed | 3 duplikaati |
| 2026-12-07 | Oma DBF-lugeja (Python, WSL), kõik 10 unikaalset DBF-i → CSV | kõik terved; VARIA'89 sisuliselt rikutud |
| 2026-12-07 | Allikate kattuvus rõnganumbri järgi, väljade võrdlus | §4 |
| 2026-12-07 | „Vaibla iidsed“ lehtede ridade arv vs DBF | 89_vigane ~35 rida lühem |
| 2026-12-07 | Koond 1987–1993 liigiarvud loetud | §3.6, §4 |
| 2026-12-07 | Terje lehtede päised (1989, 1992) | RG-vorming, täiendab DBF-e |
| 2026-12-07 | Loodud git-repo `vaibla-legacy`; DBF-id → `raw/dbf/` (md5 `raw/dbf.md5`); skriptid `01_dbf_to_csv.py` (lugemine + terviklikkus), `02_dbf_overview.py` (ülevaade, kattuvus) | skriptid korduvad tulemused §3–4 |

| 2026-12-07 | Täpsustus: X-failidest puuduvad ACRO-kirjed = kõik ACRARU (rästas-roolind, suured rõngad) | §4 |
| 2026-12-07 | SUPER vs VASUPER väljade võrdlus | §11.3 |
| 2026-12-07 | Uue impordimalli ja 2026 AllData päiste lugemine | §11.5 |
| 2026-12-07 | Täiendavate allikate leidmine Drive'ist | §11.4 |

## 11. Otsused ja täpsustused (2026-12-07, vestlus Kristjaniga)

### 11.1 Liiginimed
Eestikeelsed nimed võtta **ainult** koondtabeli lehelt „Koond“ (veerg „Liik / Species“) või EOÜ nimekirjast
(https://eoy.ee/ET/16/31/eesti-lindude-nimekiri/); mitte kunagi tuletada ega tõlkida ise.
(Varasemas versioonis oli ACRARU kohta ekslikult välja mõeldud nimi; õige: **rästas-roolind**.)

### 11.2 Häädemeeste (KOHT = H)
SUPER.DBF-i 7 591 kirjet KOHT=H (1991–1994) on arvatavasti **Häädemeeste** (Kristjani bakalaureusetöö võrdlusmaterjal).
Mujal neid andmeid ei ole. **Otsus:** Vaibla andmetega mitte segada; korrastada samade reeglitega **eraldi lõppfailiks**.

### 11.3 SUPER vs VASUPER (V-osa) — erinevused on puuduva väärtuse koodid, mitte parandused
672 kirjel erineb ≥1 väli (1990: 634, 1991: 38). Kõik peale ühe on mustriga „VASUPER-is kood → SUPER-is tühi“:
`TIIB 0 → tühi` (600), `KAAL 0.0 → tühi` (657), `RASV 9 → tühi` (506).
Järeldus: **DBF-ides tähendab TIIB=0, KAAL=0.0 ja RASV=9 „ei mõõdetud“**; SUPER-i loomisel puhastati need.
Sama reegel rakendatakse kõigile DBF-idele. Ainus sisuline erinevus: **40456** (ACRARU, 1990-08-14) KAAL 18.6 → 0.0
(SUPER-is ilmselt viga; rästas-roolinnu kaal ~30 g, aga 18.6 g on samuti kahtlane → kontrollida paberilt).

Näited kontrolliks:

| Rõngas | Liik | Kuupäev | VASUPER | SUPER |
|---|---|---|---|---|
| 40456 | ACRARU | 1990-08-14 | KAAL 18.6 | KAAL 0.0 |
| 40422 | ACRARU | 1990-08-08 | TIIB 0, KAAL 0.0, RASV 9 | tühjad |
| 1372192 | ACRSCH | 1990-08-08 | TIIB 0, KAAL 0.0, RASV 9 | tühjad |
| 1373290 | ACRSCI | 1990-08-01 | TIIB 0, RASV 9 | tühjad (rõngas esineb 2×!) |
| 1373369 | ACRSCI | 1990-08-08 | KAAL 0.0, RASV 9 | tühjad (esineb 2×) |
| 1383201 | ACRRIS | 1990-08-08 | KAAL 0.0, RASV 9 | tühjad (esineb 2×) |
| 1370026 | ACRSCH | 1990-07-16 | KAAL 0.0 | tühi |
| 1351968 | ACRSCI | 1990-09-18 | TIIB 0, KAAL 0.0 | tühjad |

NB: 1373290, 1373369, 1383201 esinevad VASUPER-is kahel real → kontrollida, kas tegu on taaspüügi või topeltsisestusega.

### 11.4 Täiendavad allikad (leitud Drive'ist)
* Juurkaustas: **„Vaibla 1987 kõik koos“** (gsheet), **„Vaibla tabel 1987“** (gsheet), „Vaibla linnud 1987-2006.xls“ (ilmselt koondarvud).
* `ocrid/`: „1992 import“ (gsheet), „vb92aruanne_c.csv“ (gsheet + csv/xlsx/txt), „vaibla92_1.xlsx“, „vaibla92_1readiris.xlsx“, `1991/Vaibla1991_1.xlsx` — OCR-i tulemused juba tabelitena.
* 1988: seni ainult Terje uussisestus (Kristjan otsib veel).

### 11.5 Sihtvorming
Uus rõngastusaruande **impordimall** („Rongastusaruande_pohi_20260921_rongastajale“), lehed:
* **Rõngastused** (33 veergu): Rõngakood:tähed | Rõngakood:numbrid* | Värvirõngad | Täiendavad märgised | Liik* | Sugu | Vanus* | Pesakonna suurus | Staatus | Kuupäev* | Kellaaeg | Rõngastaja | Kaasrõngastaja | Asukoht | laiuskraad* | pikkuskraad* | Kasti/võrgu/pesa nr | Püügimeetod | Seisund | Leiu/püügi tingimused | Meelitusvahendid | Märkused | Mass | Rasvasus | Tiiva pikkus | Saba pikkus | … (biomeetria)
* **Korduspüügid** (37 veergu): nagu ülal + Uus rõnga kood, Keskus, Kaasrõngastaja 1–3.
* **Taasleiud**, **Isikud** + klassifikaatorid (`_Liigid`, `_Sugu`, `_Vanus` EURING 0–9/A…, `_Rasvasus` jne).
* Vaibla aastatabel 2026 „AllData“ (Firebase'ist) kasutab 48 veeru RG-laadset vormingut (sama mis Terje lehed + lisaväljad).

**Väljund:** iga aasta kohta fail impordimalli struktuuriga (Rõngastused + Korduspüügid), lisaks meie oma
päritoluveerud eraldi lehel/failis (allikad, konfliktid), et mall jääks puhtaks.

### 11.6 Taaspüügid
**Otsus:** DBF-ide TP1–TP6, VARIA'89 TAASP jms → **eraldi read** lehele „Korduspüügid“.
Liik, vanus, sugu võetakse põhikirjelt (rõngastamise realt); biomeetriat taaspüügil ei mõõdetud → tühi.
Kui ühes veerus on mitu kuupäeva/väärtust koos (nt TAASP „25.7“ vms), lüüakse laiali eraldi ridadeks.
Avatud: kas taaspüügi kellaaeg on teada (ei ole DBF-ides) — jääb tühjaks.

### 11.7 Vanusekoodide teisendus
**Kinnitatud (Kristjan):** A → 4 (1a+), J → 3 (1. a lind), tühi → 2 (lennuvõimeline), P/„pull.“ → 1 (pesapoeg).
E, V, O jt harvad: lahtine. Hüpotees: X91-s on SUGU veerus E/I (emane/isane) → VAN-veeru E/V võivad olla nihkunud soo-kirjed; VARIA'89 prügimärgid on rikutud baidid. Vaadata uusimast standardifailist ja kirjete kontekstist.

### 11.8 Töökeskkond
Skriptid on kerged (stdlib, sekundid) → käivitatakse lokaalselt (WSL) või dev90-s. Dev90 on Claude desktop-rakenduses
salvestatud SSH-ühendusena („Dev90“), seega saab seal käivitada eraldi Claude Code sessiooni sama repo kloonil.

### 11.9 Puuduvad väärtused ja duplikaadid (kinnitatud)
* Kui SUPER-is on tühi, on tühi õige. RASV=9 tähendas vanasti „tühi“; samuti TIIB=0 ja KAAL=0.0 → tühi.
* Tühjad väärtused ei ole konfliktid (täidetud väärtus võidab tühja).
* Topeltread, mille kõik väljad on identsed → üks kirje, teine ignoreeritakse (logitakse loendina).

## 12. 1991 — pilootaasta (2026-12-07)

### 12.1 Allikad
| Allikas | Fail | Kirjeid | Märkus |
|---|---|---|---|
| X | X91.DBF | 3 341 (5 „puudub“ välja) | kõik liigid, x-seeria (7-kohalised 135…/14…) |
| ACRO | ACRO91.DBF | 2 178 | *Acrocephalus* + taaspüügid TP1–TP5; ainus rästas-roolinnu (ACRARU, 40xxx/436xx) allikas |
| OCR | `ocrid/1991/Vaibla1991_1.xlsx` (FineReader, 2020) | 3 341 parsitud rida | trükitud aruanne (27.03.1992); sisaldab ka **mitte-x seeriaid** (p, h, u, k) |
| TERJE | „1991 terje“ (põhi / Suured rõngad / Taaspüügid) | ~3 877 | **veel kaasamata** — vajab CSV-eksporti (vt 12.6) |

OCR-i kaaskiri (lk 1) annab koodide tähenduse: *„Vanuse kohal P tähendab pull.-i, J – 1a, A – 1a+ ja V – 2a+. Sugu E – emane, I – isane. … tühi lahter vanuse kohal tähendab siis LV.“*
Aruanne on rõnganumbrite järjekorras, eraldi x, p, h, u ja k seeriad + liigiline kokkuvõte.
→ `ref/age_codes.csv`: V → 6 (2a+) lisatud; `ref/sex_codes.csv`: E → F, I → M.

### 12.2 Töövoog (`scripts/10_build_year.py 1991`)
1. DBF-id: puuduva väärtuse koodid → tühi (TIIB 0, KAAL 0.0, RASV 9); TP1–TP6 → taaspüügi kirjed.
2. OCR: rõnganumbri puhastus (O→0, l/I/j→1, B→8 …), 8-kohalise numbri alguse prügimärgi eemaldus,
   jada-põhine parandus (eelmine+1, kui sama pikkus ja Levenshtein ≤2); liigikoodi puhastus + lähim teadaolev kood (lev ≤2).
3. OCR-rõngas, mida DBF-ides pole → otsitakse sama liigi + kuupäevaga DBF-rõngas (unikaalselt lähim, lev ≤2), siis sama liigi lev = 1.
4. Liigikoodid vanast uueks (`ref/species_old_to_new.csv`; lisandus SAXRUB→SAXTRA, TRIHYP→ACTHYP).
5. Ühendamine rõnga kaupa; väljad: täidetud võidab tühja; ainult OCR erineb → `ocr_misread` (DBF valitakse);
   enamus → `auto_majority`; muidu `needs_review` (prioriteet X > ACRO > TERJE > OCR).
6. Väljund impordimalli veergudes; vanus tühi → 2, sugu tühi → U; asukoht Vaibla 58.40420, 26.07517 (Terje lehtedelt).

### 12.3 Tulemus
* **3 478 lindu** (Koond 3 500, −22), **898 taaspüüki**.
* Allikate kombinatsioonid: X+ACRO+OCR 2 082 · X+OCR 1 117 · X 106 · X+ACRO 29 · ACRO+OCR 65 · ACRO 2 · OCR 77.
* Ainult OCR-is olevad 77 hulgas **päris linnud, mida DBF-ides pole**: 40182–40200 (jäälind, punaselg-õgija, piiritaja, vihitaja),
  216945–216950, 221101–221119 (rästad, kuldnokapojad, tikutaja), 473406 (raudkull), 27303 (sinikael-part), 43644 (jäälind).
  Need klapivad Koondiga (nt LANCOL 11 = 11, ALCATT 4 = 4).
* Koondiga võrreldes **puudu**: STUVUL −11, TURMER −10, TURILI −7, ERIRUB −6, TURPHI −5, TURPIL −4, GALGAL −2 jt
  (OCR ei lugenud mitte-x seeriate lehti täielikult; X91-s neid pole) → oodatavalt Terje lehtedes.
* **Üle** (kahtlased OCR-paarid): CYACAE +14, PHYLUS +12 → `vaibla_1991_kontrolli_paarid.csv` (45 rida).
  Nt OCR 1495161–74 (sinitihane, 1.–6.08) vs X91 1495241–54 (25.–27.08) — kas sama 14 lindu? Paberilt kontrollida.
* **Päris vastuolud (käsitsi):** rõngas **1470232** on X91-s kahel real: FICHYP (11 h, tiib 75, 12.5 g) ja SYLBOR (15 h, tiib 82, 19.3 g)
  → kas rõnga number on ühel neist vale? Ning ACRO91 1498003 aasta 1909 (sisestusviga, parandatud 1991-ks enamuse järgi).

### 12.4 OCR-i täpsus võrreldes DBF-iga (artikli jaoks; `scripts/20_ocr_accuracy.py 1991`)
> **Aegunud, vt §15.** Allolevad numbrid olid moonutatud minu OCR-i jada-reegli veast. Parandatud: kuupäev 96,5 %, kell 98,6 %.

Lindudel, mis on nii X91-s kui OCR-is (n ≈ 3 199):

| Väli | Kokkulangevus |
|---|---|
| liik | 99,94 % |
| sugu | 98,84 % |
| vanus | 98,44 % |
| kuupäev | 91,99 % |
| kell | 81,41 % |

OCR-i puhastusreeglite kasutus: rõnga jada-parandus 462, prügimärgi eemaldus 115, DBF-iga sobitus 107, liigikoodi puhastus 73;
3 rida parsimatud, 1 liigikood lahendamata („PMVIIIR“, rõngas 140410).
Järeldus: OCR on liigi ja koodide osas usaldusväärne, kuupäeva/kella osas mitte — sobib **katvuse kontrolliks ja puuduvate kirjete leidmiseks**, mitte iseseisvaks allikaks.

### 12.5 Väljundfailid (`data/out/1991/`)
`rongastused` (impordimall) · `korduspyygid` (impordimall) · `paritolu` (iga rõnga väärtused allikate kaupa) ·
`konfliktid` · `kontrolli_paarid` · `ocr_parandused` · `valja_jaetud` · `kokkuvote` (liigiti vs Koond).

### 12.6 Järgmised sammud 1991
1. Terje 1991 kolm lehte CSV-na → `raw/terje/1991__pohi.csv`, `1991__suured_rongad.csv`, `1991__taaspyygid.csv`; käivitada uuesti.
2. Kristjan: 1470232; CYACAE/PHYLUS paarid; mitte-x seeriate vanad tähed (p, h, u, k → millised rõngad?).
3. Rõngastaja nimed (malli väli) — kas on teada?
| 2026-12-07 | 1991 pilootaasta: skriptid 03, 10, 20; ref/-tabelid; väljund data/out/1991 | §12 |

### 12.7 Terje 1991 kaasamine (2026-12-07, õhtu)
Lehed eksporditi rclone'iga ID järgi xlsx-ina (`scripts/00_fetch_sheets.sh` → `raw/sheets/`, 12 tabelit; ei ole gitis —
taastatakse skriptiga). rclone'i jagatud API-võti on päringulimiidiga, kaustapuu läbimine liiga aeglane → ID-põhine eksport.
CSV-ks `scripts/04_sheets_to_csv.sh`. Terje 1991: „põhi“ 3 877 rida, „Suured rõngad“ (ACRARU), „Taaspüügid“.

**Peamine leid: Terje sisestus on tehtud samast trükitud aruandest** (samad lüngad): Terje liigiarvud langevad kokku
X91/OCR-iga ka seal, kus Koond on suurem (STUVUL 11 vs 22, TURMER 3 vs 13 jne). Terje ei ole sõltumatu *välja*allikas,
vaid **sõltumatu ümberkirjutus samast paberist** — väga hea OCR-i ja DBF-i kontrolliks.

Terje omad vead (sobitatakse automaatselt, logitakse `ocr_parandused`-faili):
* kärbitud rõngad („3“ = 27303 sinikael-part, „6“ = 473406 raudkull) → unikaalne sufiksivaste sama liigi + kuupäevaga;
* osa vanuseid jäänud aruande tähega (V) → teisendatakse (V → 6);
* ühe partii kuupäev 28.08 → 20.08 (9 rõngast; X91 ja ACRO91: 28.08, OCR: 26.08) → `needs_review`, valitud DBF.

Uus reegel (§6 täiendus): **ainult OCR-is olev rõngas, millel on sama liigi lähedane (lev ≤3) DBF/Terje-rõngas,
jäetakse välja kui tõenäoline OCR-i lugemisviga** (`valja_jaetud.csv`, koos põhjusega). Välja läksid 14 sinitihast
(1495161–74), 12 salu-lehelindu (4954201…), 2 rasvatihast, 2 kõrkja-roolindu, 1 rästas-roolind, 1 kuldnokk.

**Tulemus:** 3 448 lindu, 898 taaspüüki; 11 välja vajab käsitsi otsust (1470232 ×2; 28.08/20.08 partii ×9).
Ükski liik ei ületa enam Koondit (v.a lahendamata OCR-kood „PMVIIIR“, rõngas 140410).
Koondist **puudu 52 lindu, keda pole üheski digitaalses allikas**: STUVUL −11, TURMER −10, TURILI −7, ERIRUB −6,
TURPHI −4, TURPIL −4, GALGAL −2, ACCNIS, ANAPLA, CURCOM, FICHYP, FRICOE, PHYSIB, SAXTRA, SYLBOR, TROTRO −1.
Hüpotees: osa mitte-x seeriate kirjeid puudus juba trükitud aruandest või Koond on koostatud muudest paberitest.

Allikate kombinatsioonid: X+ACRO+TERJE+OCR 2 082 · X+TERJE+OCR 1 109 · X+TERJE 106 · ACRO+TERJE+OCR 65 · X+ACRO+TERJE 29 ·
TERJE+OCR 25 · OCR 20 (p-seeria 40182–40200 jt; Terje neid ei sisestanud) · X+OCR 8 · ACRO+TERJE 2 · TERJE 2.
→ **99 % lindudest on kinnitatud vähemalt kahe allikaga.**
| 2026-12-07 | rclone gdrive (read-only); 12 sheeti → raw/sheets (gitist väljas); Terje 1991 kaasatud; OCR-duplikaatide reegel | §12.7 |

### 12.8 Koondi päritolu (Kristjan, 2026-12-07)
Koond (kõigi aastate koondtabel) on kokku kirjutatud **välipäevikutest**. Järeldused:
* Koond ja aruanne/DBF on **erineva päritoluga** allikad: Koond = päevikud, X/ACRO DBF + OCR + Terje = rõngastusaruande liin.
* 1991 aruandeliinist puudub 52 päevikus olevat lindu (peamiselt mitte-x seeriad: kuldnokk, rästad, punarind).
  Need ei ole kaotatud digiteerimisel, vaid **puudusid juba rõngastuskeskusele saadetud aruandest**.
* Kirjetasemel saab neid taastada ainult päevikutest (skann/sisestus). Kuni seda pole, märgitakse aasta kokkuvõttes
  „päevikus olemas, aruandes puudub“ ja Koondi arv jääb liigi-aasta taseme ainsaks allikaks.
* Artikli jaoks: aruandeliini täielikkus 1991 = 3 448 / 3 500 = 98,5 %.
| 2026-12-07 | Koond = välipäevikud; 52 puuduvat lindu 1991 puudusid juba aruandest | §12.8 |

## 13. 1992 (2026-12-07)

### 13.1 Allikad
| Allikas | Fail | Kirjeid | Märkus |
|---|---|---|---|
| X | X92.DBF | 6 196 (5 tühja rida) | kõik liigid; liigiti praktiliselt = Koond |
| ACRO | ACRO92.DBF | 3 908 | *Acrocephalus*, ilma biomeetriata; ainus ACRARU allikas DBF-ides |
| TERJE | „1992 terje“ (Põhi / Suured rõngad / Taaspüügid) | ~6 600 | |
| OCR | „Vaibla iidsed“ → leht „1992 skänn“ | 6 207 andmerida | toores OCR; veerud rõngas, liik, **sugu+vanus ühes veerus**, kell, kuupäev |
| (OCR2) | `ocrid/vb92aruanne_c` (FineReader 2020, puhastatud) | 6 215 | **ei kasutata**: langeb X92-ga kokku 100 % (kuupäev 99,98 %, kell 100 %) → parandatud DBF-i järgi / DBF-ist tuletatud, mitte sõltumatu. „Sugu“ veerus on tegelikult vanusetäht. |
| (import) | `ocrid/1992 import` | 6 215 | PlutoF-i impordifail, tehtud vb92aruanne_c-st → tuletis, ei kasutata |
| (test) | `vaibla92_1.xlsx`, `…readiris.xlsx` | 10 lk | OCR-mootorite katsetus (1 veerg), ei kasutata |

Aruande kaaskiri (lk 1): andmed rõnganumbrite järjekorras, 100 kaupa lehel; *„Kui mõni seeria on poolik — st on kasutatud
eelmise aasta rõngaste jääki või jäetud lõpust 1993 aastaks…“*; *„Aruanne kattub osaliselt varemsaadetuga“*;
koodid samad mis 1991 (J = 1a, A = 1a+, E/I = sugu, tühi = LV); *„Kellaaeg on päikeseaeg.“*

### 13.2 Uued reeglid (kehtivad kõigile aastatele)
> **Parandus, vt §15:** „83 kordust 1991-st“ ja „60 OCR-i valelugemist“ olid minu OCR-i jada-reegli artefaktid.
> Pärast parandust on mõlemad 0. Kordusreegel jääb koodi alles, aga 1991–1993 ei rakendu.

* **OCR kordab teise aasta aruannet:** OCR-rõngas, mis on sama liigiga teise aasta DBF-is ja mitte selle aasta
  sõltumatutes allikates → välja (1992: 83 kirjet, nt CARERY 1494601–14 = 1991. a linnud). 1991-s: 4 kirjet (OCR-i valelugemised, mis juhtumisi
  langesid kokku 1990/1992 rõngaga — tulemus sama, põhjendus täpsem).
* **Ainult-OCR kirje paarireegel** laiendatud: võrdlus kõigi DBF/Terje-ga kinnitatud lindudega (mitte ainult nendega, kel OCR puudub).
* **Aasta ümbertõstmine (`move_out`)**: Terje 1992 lehel 36 lindu rõngastega **1470357–1470392** (aug.) — puuduvad X92-st ja OCR-ist;
  nende liigijaotus (SAXTRA 11, PANBIA 6, LOCFLU 5, CYASVE 2, ANTTRI 2, MOTFLA 2, PARMAJ 2, LOCNAE, LUSLUS, TROTRO, MOTALB, POEMON, MUSSTR 1)
  **võrdub täpselt Koondi 1993 arvudega** ja X93 koondtabeliga → tegelikult **1993. a linnud** (Terje 1993 lehel neid ei ole).
  1992-st välja, lisatakse 1993 töötlemisel. → Kinnitada Kristjaniga.
* Uus vana kood: PYRPYR → PYRULA.

### 13.3 Tulemus
* **6 378 lindu** (Koond 6 377; ainus erinevus CARCAR +1 — X92-s ja Terjel 1 ohakalind, Koondis 0), **1 140 taaspüüki**.
* Kinnitatud ≥2 allikaga: **99,8 %** (ainult X: 5, ainult Terje: 6 — viimased kärbitud suurte rõngastega 7, 8 raudkull, 37, 39 täpikhuik, 53, 54 händkakk).
* Väljajäetud: 83 OCR-i kordust 1991. a-st, 60 OCR-i valelugemist, 22 „puudub“, 36 tõstetud 1993-sse.
* Käsitsi kontrolliks 9 välja: 1494643 sugu (X M, Terje F); 1494838–39 Terje aasta 1993/1994 (sisestusviga);
  1494859–74 ja 1495092 Terje kellaajad rea võrra nihkes (DBF valitud).
* Terje sisestusvead, mille enamus lahendas: plokid 1450413–17 ja 1450513–17 vahetuses (ACRRIS ↔ PHYLUS), 1470860/61 liigid vahetuses jms.

### 13.4 Allikate täpsus vs X92 (`scripts/20_ocr_accuracy.py 1992`)
> **OCR-i rida on aegunud, vt §15** (parandatud: liik 100 %, sugu 97,55 %, vanus 99,92 %, kuupäev 99,97 %, kell 99,23 %; n = 5 993).

| | liik | sugu | vanus | kuupäev | kell |
|---|---|---|---|---|---|
| OCR (1992 skänn), n = 5 851 | 99,76 % | 97,91 % | 96,91 % | 92,91 % | 85,68 % |
| Terje, n = 6 140 | 99,76 % | 97,48 % | 89,87 %* | 99,56 % | 99,31 % |

\* Terje vanuse „erinevused“ on peamiselt tühi (LV) vs J: Terje jättis J-linnud sageli tühjaks (EMBSCH 234, CYACAE 151) ja vastupidi;
ühendamine võtab täidetud väärtuse, infot ei kao.
OCR-i rõnganumbrite parandus: jada-põhine 1 651, DBF-iga sobitus 441.
| 2026-12-07 | 1992 töödeldud; OCR2 tuvastatud tuletisena; aasta-ümbertõste ja teise aasta korduse reeglid | §13 |

## 14. 1993 (2026-12-07)

### 14.1 Allikad
* **Terje 1993** („Põhi“ 944 rida + „Suured rõngad“) on **ainus kirjetasemel allikas**. X93.DBF on ainult liigiti koondtabel
  (982 + 4 „puudub“), OCR-i 1993 kohta pole.
* Lisaks on 36 lindu Terje 1992 lehelt (1470357–1470392, §13.2), Kristjan kinnitas („Jah, 1993“). Seadistus `move_in`,
  kuupäev 1992-… → 1993-…, logis.

### 14.2 Terje lohistamisega täitmise viga (uus reegel, kehtib kõigile aastatele)
Terje lehtedel on kuupäevaplokke, kus päev ja kuu on õiged, aga aasta kasvab iga reaga (1993 → 1994 → … → 2002).
See on tabelarvutuse lohistamisega täitmise artefakt. Reegel: Terje aasta-*Y* lehel parandatakse kuupäev, mille aasta on
vahemikus (*Y*, *Y*+15], aastaks *Y*, kui jada algab realt, mille päev ja kuu on samad mis eelmisel real. Kogu valeaastaga jada
parandatakse, kuni aasta jälle õige on. 1993-s parandati 24 rida, 1992-s 25 rida (sh varasem `needs_review` 1494838–39).
Kõik parandused on failis `ocr_parandused.csv`, reegel „drag-fill year increment“.

### 14.3 Väiksemad parsimisparandused Terje lehtedel
* Täistunnid xlsx-ist kujul „10.0“ normaliseeritakse („10“). Varem tekitas see 1992-s ~80 võltskonflikti.
* Päeva murdosa (0.4166…) teisendatakse endiselt kellaajaks. Väärtusi „0“ ja „1“ ei tõlgendata enam murdosana (0 h / 1 h).

### 14.4 Terje liigikoodi sisestusvead
Terje kood, mida pole teadaolevate koodide hulgas, viiakse lähima teadaoleva koodini (lev ≤ 2, logis). Ainus juhtum: „Mos str“
→ MUSSTR (1470380, üks 36-st ümbertõstetud linnust). Koond 1993 MUSSTR = 1, seega klapib.

### 14.5 Üks rõngas kahel linnul
Kui algne DBF (X või ACRO) sisaldab sama rõngast kahel real eri liikidega, on väljundis **kaks lindu** märkusega
„SAMA RÕNGAS KAHEL LINNUL“ ja konfliktifailis `needs_review`. Varem jäi üks neist enamusotsusega välja.
Terje üksi seda ei käivita, sest tema plokivahetused (1992: 1450413–17 ACRRIS ↔ PHYLUS) on sisestusvead ja enamus lahendab need.
1991: rõngas 1470232 (FICHYP + SYLBOR, kõigis allikates, ka paberil). → KASITSI 91-2.

### 14.6 Tulemus
* **1001 lindu** (Koond 1000), taaspüüke 0 (Terje 1993 lehel taaspüükide lehte pole).
* Liigiti erinevused Koondist: ACRRIS +2, PHYCOL +2, ACRSCI +1, ACRSCH −1, PHYLUS −2, ERIRUB −1. Ilmselt Terje liigivead
  roolindude ja lehelindude vahel. Teist kirjetasemel allikat pole, seega jäävad need käsitsi kontrolliks (KASITSI 93-1).
* 1 `needs_review`: 1496958 ERIRUB kahe kuupäevaga (21.08 / 29.08), Koondis 2 punarinda (KASITSI 93-2).

## 15. Parandus: OCR-i rõnganumbri jada-reegli viga (2026-12-07)

**Leid.** Kristjani küsimus („kas varemsaadetuga kattuvate ridade andmed on samad?“) viis kontrollini
`scripts/21_check_repeats.py`. Ükski 83-st „1991. a kordusest“ ei olnud identne: kuupäevad erinesid kõigil.
Põhjus oli **minu puhastusreeglis**. „Jada-tuletus“ (oodatud = eelmine + 1, kui loetud number on ≤2 märgi kaugusel)
rakendus ka ploki piiril, kus paberil on tühi rida ja rõngaste jadas hüpe (1494600 → tühi rida → 1494615). Loetud 1494615 tehti
1494601-ks ja kogu järgmine plokk nihkus. Selle tagajärjel:
* nihkunud OCR-read langesid kokku teise aasta rõngastega („83 kordust“);
* teised said vale linnu kuupäeva/kella („60 OCR-i valelugemist“, sajad `ocr_misread`-konfliktid);
* OCR-i täpsus tundus kuupäeva ja kella osas kehv (92 % / 86 %).

**Parandus** (`load_ocr`):
1. tühi rida OCR-tabelis = ploki piir, jada ei jätku üle selle;
2. loetud numbrit ei asendata oodatavaga, kui järgmine rida loeb `loetud + 1` (loetud number alustab oma jada, see on hüpe, mitte viga);
3. lahtris tühikuga eraldatud võõrmärk („1495420 l“, „l 1470010“) ei ole rõnga osa: võetakse ainus vähemalt 4-kohaline osa;
4. rida, mille liigikood jääb lahendamata, on OCR-i prügi ja jäetakse logiga välja. Varem tekitas 1991-s rida „14Q^41Q PMV1 11R“
   (paberil 1495419 PHYLUS) võltslinnu 140410.

**Mõju:**

| | enne | pärast |
|---|---|---|
| 1991 linde | 3 448 | 3 446 (võltslind 140410 läks välja, 1470232 on nüüd 2 lindu) |
| 1991 väljakonflikte | 473 | 233 |
| 1991 OCR vs X: kuupäev / kell | 92,0 % / 81,4 % | **96,5 % / 98,6 %** |
| 1992 väljakonflikte / `needs_review` | 1 546 / 9 | **105 / 1** |
| 1992 „OCR kordab 1991“ / „OCR-i valelugemine“ | 83 / 60 | **0 / 0** |
| 1992 OCR vs X: kuupäev / kell / vanus | 92,9 / 85,7 / 96,9 % | **99,97 / 99,23 / 99,92 %** |
| OCR-i rõngaste jada-tuletusi (1991 / 1992) | 462 / 1 651 | 169 / 3 |

**Järeldus artikli jaoks:** OCR-i kvaliteet (FineReader, 1991–1992 trükitud aruanded) on **väga hea** (≥ 96,5 % kõigil väljadel,
1992-s ≥ 97,5 %). Varasemad madalad numbrid tulid järeltöötluse veast. Õppetund: heuristiline järeltöötlus peab
arvestama paberi struktuuri (plokid, tühjad read) ja iga reegli mõju tuleb mõõta eraldi sõltumatu allika vastu.

**1991 puuduvad linnud** (§12.8 „52“ → nüüd **54**, sest võltslind läks välja ja SYLBOR-i topeltrõngas arvestati ümber)
on liigiti KASITSI.md-s (91-1). Kõik 72 skannitud lehekülge on OCR-tabelis olemas. Suurte rõngaste leht (viimane) on
läbi vaadatud: sellel on 30 lindu ja puuduvad kuldnokad/rästad ei ole paberaruandes. Skannidest puuduvad aga mõned x-seeria
lehed (KASITSI 91-5). 1991 OCR-tabelis on leht 1494201–250 kaks korda (36 identset rida, jäetakse välja reegli §11.9 järgi).

Uued abiskriptid: `scripts/21_check_repeats.py <aasta>` (teise aasta korduste väljade võrdlus),
`scripts/22_ocr_gaps.py <aasta>` (OCR-ist puuduvad rõngaplokid = skannimata lehed). Uus väljund `vaibla_<aasta>_duplikaadid.csv`.

## 16. Kellaaeg: päikese-/vööndiaeg vs tänapäevane suveaeg (lahtine)

Kristjan (2026-12-07): 1992 kaaskirja „päikeseaeg“ = päikese- ehk vööndiaeg, ilmselt tunniajase nihkega praeguse suveajaga,
sest tollal kella ei keeratud. Samas võis veel kehtida Moskva aeg. **Kõigi aastate kellaajad tuleb viia ühtsele alusele**,
et rände dünaamikat (ööpäevane püügirütm, aastatevahelised võrdlused) saaks võrrelda.

Seni: **kellaaegu ei teisendata**. Väljundis on kell nii, nagu allikas. Teisendus tehakse hiljem eraldi veeruna,
kui iga aasta ajasüsteem on kindel. Kontrollida tuleb (allikaga, mitte mälu järgi):
* millal läks Eesti NSV Moskva ajalt (UTC+3, suvel UTC+4) üle Ida-Euroopa ajale (UTC+2/+3). Arvatavasti 1989. a kevadel;
* kas Vaiblas kirjutati tegelikult vööndiaega (UTC+2), kohalikku päikeseaega (26,075° E ≈ UTC+1:44) või kehtivat ametlikku aega;
* aastad, mil Eestis suveaega ei kasutatud (arvatavasti 2000–2001, oluline 2001–2008 andmete jaoks);
* mida ütlevad 1987–1991 kaaskirjad ja päevikud.
→ KASITSI Ü1.

| 2026-12-07 | 1993 töödeldud (Terje + 36 ümbertõstetud) | §14 |
| 2026-12-07 | OCR-i jada-reegli viga leitud ja parandatud; 1991–1992 uuesti; OCR-i täpsus ümber arvutatud | §15 |
| 2026-12-07 | Käsitsi kontrolli nimekiri `docs/KASITSI.md`; kellaaja küsimus | §16 |

## 17. 1990 (2026-12-07)

### 17.1 Allikad
| Allikas | Fail | Kirjeid | Märkus |
|---|---|---|---|
| X | X90.DBF | 10 506 | kõik liigid peale ACRARU ja suurte rõngaste; sugu olemas, biomeetria enamasti puudub |
| ACRO | VAIBLA90.DBF | 5 282 | *Acrocephalus*-projekt (ACRSCH, ACRRIS, ACRSCI, ACRARU, ACRDUM) koos biomeetriaga; 41 tühja liigiga rida = „puudub“. VASUPER-i 1990 osa on sellega identne (§11.3), SUPER lisab ainult Häädemeestet |
| TERJE | „1990“ (Põhi / suured rõngad / Taaspüügid) | 10 405 + 285 + 793 | |
| OCR | — | — | 1990 aruande skanni ei ole |

### 17.2 Tulemus
* **10 747 lindu** (Koond 11 646, **−899**), **2 650 taaspüüki**; väljakonflikte 31, käsitsi 8 (KASITSI 90-3, 90-4).
* Allikad: X+ACRO+TERJE 5 100 · X+TERJE 5 303 · ACRO+TERJE 182 (ACRARU) · ainult Terje 102 (suured rõngad: rästad,
  jäälinnud, rähnid, 215951–216044 jt; DBF-ides neid pole) · ainult X 60 (kadakatäks 31, leevike 29: Terje jättis need sisestamata).
  → **99,4 % lindudest on kinnitatud ≥2 allikaga.**
* **Terje vs X90 kokkulangevus** (n = 10 403): liik 100 %, sugu 99,99 %, vanus 99,93 %, kuupäev 99,95 %, kell 99,83 %,
  tiib/mass/rasv 100 %. See on palju kõrgem kui 1991–1992. Tõenäoliselt sisestas Terje 1990 DBF-ist trükitud puhtast aruandest,
  seega on ta 1990 jaoks pigem sisestuskontroll kui sõltumatu ümberkirjutus.
* **Nahkhiired:** X90-s on kaks linnurõngaga nahkhiirt (1381639 „VesNil“, 1381927 „PleAur“). Uus reegel `NON_BIRDS`:
  need jäetakse lindude failist välja (`valja_jaetud.csv`). Koond = 0.
* Terje vead: 1 taaspüügi aasta 1993 → 1990 (lohistamisega täitmine, §14.2); „acc gem“ → ACCGEN.

### 17.3 Puuduvad 899 lindu: 1990 kevad puudub aruandeliinist
Aruandeliini (X90, VAIBLA90, Terje) **varaseim kuupäev on juuli 1990**. 1991 ja 1992 sisaldavad ka aprilli–juuni kirjeid.
Suurimad puudujäägid on pesakasti- ja kevadliigid: rasvatihane −468, must-kärbsenäpp −152, punaselg-õgija −31 (0 kirjet),
siisike −30, sabatihane −24, karmiinleevike −20, väänkael −16, piiritaja −4 (0 kirjet).
Hüpotees: **1990 kevade (pesakastide) rõngastused on päevikutes ja Koondis, aga mitte digiteeritud aruandes**.
Kasutamata rõngaplokid 1351001–1351750 ja 1352001–1352700 (1990–1993 andmetes pole ühtegi) võivad olla selle kevade rõngad.
Kontrollida 1989 töötlemisel ja päevikust (KASITSI 90-1).

| 2026-12-07 | 1990 töödeldud; nahkhiired välja; kevade lünk | §17 |

## 18. 1989 (2026-12-07)

### 18.1 Allikad
* **VARIA'89.DBF** (2 720 kirjet): ainult **543 kasutatavat kirjet**, ülejäänud on nullidega täidetud (rikutud). Leht „89_vigane“
  („Vaibla iidsed“) sisaldab samu 543 kirjet teises järjekorras, seega ei ole see parem koopia. Väljad KUU/PAEV/KELL/RONGAS/VANUS/SUGU/
  RASV/TIIB/KAAL/TAASP, aasta on kaudne. Uus laadija `load_varia`:
  * nullidega read jäetakse vahele;
  * rikutud baidid liigi/vanuse/soo väljades → tühi (logis);
  * kirje, millel on ainult rõngas (nt „7“) → välja;
  * TAASP võib sisaldada **mitut taaspüügikuupäeva** („24.7 28.7 10.8 01.9“), igaüks eraldi taaspüügi reaks.
* **Terje 1989**: põhi 5 864 + suured rõngad 160 rõngastust, taaspüüke 1 016.
* Vanad koodid: HIPCAL → IDUCAL (väike-käosulane; VARIA HIPCAL = Terje IDUCAL = Koond 1), PARCAE/SYLCUR/SYLNIS/LUSSVE/PARCRI
  nagu varem. MYODAS on nahkhiir → `NON_BIRDS`.

### 18.2 Tulemus
* **6 022 lindu** (Koond 6 396, **−374**), **1 021 taaspüüki**. VARIA+TERJE 539, ainult TERJE 5 482, ainult VARIA 1
  (1300962 CYACAE). 24 välja käsitsi (KASITSI 89-2 … 89-5).
* VARIA'89 vs Terje (n = 539): liik 100 %, sugu 98,1 %, vanus 98,0 %, kuupäev 99,4 %, tiib 99,8 %, rasv 100 %,
  kell 97,6 % (pärast §18.3).
* Kõik aruandeliini kirjed on 23.07–september. Puudu on kevad (pesakastid) ja sügis (tihased, siisike), nagu 1990-l (§17.3).

### 18.3 Kellaaeg: pooltunnid ja ümardamine (uus reegel, kõik aastad)
VARIA'89 KELL oli 148 linnul täpselt tund suurem kui Terjel. Põhjus **ei ole ajavöönd**: Terje lehel on täpne aeg
(nt 22:30) ja VARIA on pooltunni üles ümardanud (23). Reegel: kui Terjel on minutid ≥ 30 ja DBF-i tund = Terje tund + 1,
loetakse need kokkulangevaks. Väljundisse läheb **Terje täpne aeg HH:MM** (impordimalli „Kellaaeg“). Varem kirjutati alati HH:00.
See muudab ka 1990–1993 väljundi kellaaegu (minutid on nüüd sees), lindude arvud jäävad samaks.

## 19. Koond = ainult rõngastused; aastatevaheline kontroll (2026-12-07)
Kristjan: Koondi tabelites on alati ainult rõngastused, taaspüüke pole sinna kunagi pandud (kui pole eraldi veerus).
Kõik võrdlused (`kokkuvote.csv`) loevad ainult rõngastusi (ühendatud linde), taaspüügid on eraldi failis. Kontrollitud: 1989–1993
väljundites **ei esine ühtegi varasema aasta rõngast uue rõngastusena**. Ainsad aastatevahelised kordused:
* lühikesed numbrid ilma seeriatäheta (52, 53, 54: 1989 punaselg-õgija vs 1990 kanakull / 1992 händkakk) → eri seeriad (KASITSI Ü4);
* 1470250 (1991 ACRDUM vs 1992 rasvatihase poeg) → 1991 kirje tõenäoliselt vale number (KASITSI 91-6).

| 2026-12-07 | 1989 töödeldud (VARIA'89 + Terje); pooltundide reegel; Koond = rõngastused, aastatevaheline kontroll | §18–19 |

## 20. 1987 (2026-12-07)

### 20.1 Allikad: üks kirjetasemel allikas
* **„Vaibla 1987 kõik koos“** (`ocrid/acroproject87/`, leht Sheet1): 1987. a *Acrocephalus*-projekti aruande tabel,
  1 128 rida. Veerud: Rõnga nr | Liik (vana kood, nt ACRSCH, SYLCOM) | Vanus (1a+, 1a, lv) | Sugu (emane, isane) |
  Kuupäev (xlsx seerianumber) | Kell (päeva murdosa) | Taaspüügid ja märkused. Suured rõngad on kujul „H-181053“.
  Uus laadija `load_tab` (algul `load_tab87`), allika tähis **TAB** (prioriteet X > ACRO > TERJE > TAB > OCR2 > OCR).
* **Terje 1987** (Leht1) ja **„Vaibla tabel 1987“** (leht „Koond (kõik)“, tänapäevase aastatöövihiku mall) sisaldavad
  **samu 1 128 rõngast samas järjekorras**. Need on „kõik koos“ tabeli koopiad, mitte sõltumatud sisestused:
  rõngad 1 128 = 1 128, liik 1 125 (3 erinevust on ainult koodi uuendus: SAXRUB → sax tra ×2, PARCRI → lop cri),
  kellaaeg 1 127, vanus 699/415/14 = 699/415/14. Seepärast **neid ei ühendata tõendina** (`"terje": False`).
* Leht Sheet2 on päevade × liikide koondtabel veeruga **„Vana kokkuvõte“** (vana aruande kokkuvõttelehe arvud):
  kokku 1 131 vs nimekirjas 1 128. Vana kokkuvõte = Koond liikides ACRSCI 132, CARERY 44, CURCUR 7, FICPAR 1, EMBSCH 62,
  seega puudub nimekirjast vähemalt 5 aruandes olnud lindu (ACRDUM 1, ACRSCI 1, CARERY 2, CURCUR 1, FICPAR 1) ja
  EMBSCH-e on nimekirjas üks rohkem. Veergu oli keegi juba märkinud „?“.
* Uued koodid: vanus `1a+`→4, `1a`→3, `lv`→2; sugu `emane`→F, `isane`→M (`ref/age_codes.csv`, `ref/sex_codes.csv`).
* acroproject87 FineReaderi lehepilte ei ole eraldi OCR-itud: „kõik koos“ on nende tulemus.

### 20.2 Tulemus
* **1 127 lindu** (Koond 1 205, **−78**), **2 taaspüüki** (H-181053 01.08; 1085471 05.08, vt §21.2 reegel).
* Kõik kirjed on 29.07–19.08.1987 (projekti välilaager). Puudu: PARMAJ 19 (0/19), ERIRUB 10 (8/18), POEPAL 7 (1/8),
  TURMER 5, ACRDUM 4, PHYCOL 4, SYLATR 4, ACRRIS 3, CURCOM 3, LANCOL 3, PHYLUS 3 jt. Muster on sama mis 1988–1990:
  laagrivälised (kevadised pesakastid, sügis) linnud on ainult Koondis (päevikutes).

## 21. 1988 (2026-12-07)

### 21.1 Allikad
* Ainult **Terje 1988**: „põhi“ 1 908 (x-seeria, ilma täheta; 1 rida tähega E), „H rõngas“ 149 (H 148 + „MH“ 1),
  „P rõngas“ 18 (P 17 + T 1), „Taaspüügid“ 281 (H 61, P 14, ilma täheta 206). Kokku 2 075 rõngastuse rida.
* Kuupäevad 23.07–september 1988.

### 21.2 Uued reeglid
* **Seeriatäht.** Terje lehe „Rõngakood:tähed“ (1988 H/P/E/T/MH; 1992–1993 suurte rõngaste P/H) ja 1987 „H-“ eesliide
  lähevad väljundi veergu „Rõngakood:tähed“ (märkusega). Põhilehtede „X“ (1992–1993) = vaikimisi x-seeria = tühi.
  Ühendamine käib endiselt rõnganumbri järgi (DBF-idel tähte pole); kui samal numbril on kaks eri tähte, on need kaks lindu.
* **Üks allikas aastas** (`one_source`, 1987 ja 1988): häälteenamust pole, seega on iga rida lind, välja arvatud
  sama rõnga, liigi ja tähega **hilisema kuupäevaga rida → taaspüük** (nt 1125693 ACRSCH 29.07 ja 30.07 samade
  mõõtmetega). Eri liigid või sama liik samal päeval → eraldi linnud, märgitud `needs_review` (KASITSI 88-2 … 88-5).
  1993-le seda reeglit ei rakendatud (seal on üks juhtum, KASITSI 93-2).
* **Taaspüükide lisainfo** (kõik aastad): Terje taaspüügilehe kellaaeg läheb väljundisse; kui rõngastust samal aastal
  pole, võetakse liik/vanus/sugu taaspüügilehelt ja otsitakse rõngastust **varasemate aastate väljunditest**
  (märkus „rõngastatud … (1987. a väljund, Acr sch)“, liigi erinevusel „LIIK ERINEB“). Sobitamine ainult numbri järgi.

### 21.3 Tulemus
* **2 070 lindu** (Koond 2 444, **−374**), **280 taaspüüki**, 24 `needs_review`.
* Puudu: PARMAJ 168 (29/197), FICHYP 42 (5/47), SPISPI 26 (47/73), ERIRUB 25 (23/48), POEMON 12, POEPAL 12, PHYCOL 10,
  JYNTOR 9 (1/10), FRICOE 9, TURPHI 7, APUAPU 6, STUVUL 6 (0/6), SYLATR 6, REGREG 5 jt. Sama muster: kevad (pesakastid,
  väänkael, kuldnokapojad) ja sügis (siisike, tihased, pöialpoiss) puuduvad aruandeliinist.
* Taaspüükidest 10 (7 rõngast) on 1987. a rõngad, liik klapib v.a 1085247 (1987 MOTALB / 1988 MOTFLA).
  12 taaspüügil (11 rõngast) pole rõngastuskirjet üheski väljundis: H 197373, 197377, 197379, 197381, 197388 ACRARU on
  1988 H-rõngaste vahemikus (197362–197400) → rõngastus puudub Terje lehelt; H 173905 ACRARU, 112048 EMBSCH,
  112683 ACRSCI, 990486 ACRSCH; H 1733944 ja H 1917211 ACRARU võivad olla võõrad rõngad. P 22054 ACRARU on 1987 tabelis ilma täheta → 1987 suurte rõngaste numbrid on P-seeria (Ü2/Ü4).

### 21.4 Aastatevaheline kontroll 1987–1993 (täiendab §19)
Uus reegel (kõik aastad): kui rõngas on **sama numbri, tähe ja liigiga** juba varasema aasta väljundis, ei ole see uus lind,
vaid taaspüük (rida liigub korduspüükidesse, märgitud `needs_review`). Ainus juhtum: **985187 ACRSCH** — 1987 tabelis
29.07.1987, Terje 1988 rõngastuslehel 24.07.1988. 1989–1993 ei muutunud. Ülejäänud aastatevahelised kordused on eri linnud:
* H 43729–43750: 1988 H-rästad/rähn vs 1992 ACRARU ilma täheta → eri seeriad (1992 ACRARU ilmselt P), KASITSI Ü4;
* **H 186121**: 1987 LANCOL 18.08.1987 ja 1988 DENMAJ 04.09.1988 — sama täht, eri liik → üks on vale number (KASITSI 88-8);
* 52–54 ja 1470250 nagu §19.

### 21.5 Muutused 1989–1993 väljundis (uuesti jooksutatud, lindude ja taaspüükide arv sama)
* „Rõngakood:tähed“: 1992 92 lindu, 1993 22 lindu (P/H Terje suurte rõngaste lehelt).
* 1989: 43 taaspüügil, millel rõngastust pole, on nüüd liik Terje taaspüügilehelt; Terje taaspüükidel kellaaeg.
* `kokkuvote.csv` ja `konfliktid.csv`: uus veerg TAB (1989–1993 tühi).

| 2026-12-07 | 1987 („kõik koos“ tabel, Terje = koopia) ja 1988 (Terje) töödeldud; seeriatähed; ühe allika reegel; taaspüükide varasema aasta otsing | §20–21 |

## 22. 2001–2008 (2026-12-08)

### 22.1 Allikad
* Drive `orn/Vaibla/vanad/2000d`: 8 xls-faili (2001 „Vaibla2001kõikviimane“, 2002–2004 „kõik koos“, 2005–2008
  „rõngastusaruanne“). Toorfailid `raw/xls2000/` (gitist väljas, nagu `raw/sheets/`); Excel (makrod keelatud) → xlsx
  `data/interim/xlsx2000/` → samm 03 → `data/interim/xls2000_csv/`.
* Kõigil sama „kõik koos“ vorming nagu 1987 tabelil: Rõnga nr | Liik | Vanus | Sugu | Kuupäev | Kell | Taaspüügid
  [ja märkused] (2001 lisaks Märkused; 2007 veerud teises järjekorras). Laadija `load_tab` (1987 laadija üldistus,
  veerud päise nime järgi), allika tähis TAB, `one_source`.
* Koond 2001–2008 → `ref/koond_2001_2008.csv` („Vaibla püügiarvud 1987–2026“, leht Koond; 1987–1993 veerud
  võrdlesin olemasoleva `ref/koond_1987_1993.csv`-ga: 0 erinevust).

### 22.2 Tulemus: tabel = Koond
| Aasta | Linde | Koond | Taaspüüke (sama hooaeg) | Kuud |
|---|---|---|---|---|
| 2001 | 4 600 | 4 600 | 563 | VII–X |
| 2002 | 5 992 | 5 992 | 1 079 | VII–X |
| 2003 | 466 | 466 | 59 | VII–VIII |
| 2004 | 3 761 | 3 761 | 733 | VII–VIII |
| 2005 | 3 618 | 3 618 | 414 | VII–VIII |
| 2006 | 4 403 | 4 403 | 661 | VII–VIII |
| 2007 | 3 691 | 3 691 | 460 | VII–VIII |
| 2008 | 2 968 | 2 968 | 531 | VII–VIII |

Koguarv klapib iga aasta täpselt; liigiti erineb ainult 2001 POEMON/POEPAL ja 2002 ACRRIS/ACRSCI ühe linnu võrra
(KASITSI 00-1). Järeldus: **2001–2008 Koond on loetud nendest samadest tabelitest** (erinevalt 1987–1993, kus Koond
tuli päevikutest ja aruandeliinis on lünki). Taaspüügid on ainult hooaja sees (taaspüügiveerust).

### 22.3 Reeglid ja parandused
* Rõngas koos seeriatähega: „P-43775“, „U473415“, „MH 21343“, „VA 07701“ → täht veergu „Rõngakood:tähed“.
  Seeriad: 2001–2004 7-kohaline x (1990ndate jäägid) + P/H/U/T/R/MH; XB alates 2003; V 2005; VA 2006–2008; XC, PA 2007–2008.
* Pole lind → välja (`valja_jaetud.csv`): „kadunud“ 8 (2001), „katki“ 11 (2002) + 1 (2004), nahkhiir „suurkõrv“ 1 (2001).
* Vanad koodid: CARFLA → ACAFLA, HIRRUSXDELURB / DELXHIR → HIRDEL (hübriid), PORANA → PORPOR; vanus `pull`/`pull.` → 1.
* **Taaspüügiveerg** (`recapture_dates`): „24.7.,25.7.“, „24.7;25.7“, „22. ja 23.08.“ (päev saab kuu järgmiselt
  kuupäevalt), „20.07.03.“, xlsx seerianumbrid; muu tekst („haudelaik“, „üks pesakond 3/3“, „ssp europaeus“) → Märkused.
* 2007 soo veerus olevad märkused → Märkused.
* **2005 vale aasta:** 23 rida kuupäevaga 2006/2007, päev ja kuu sobivad rõngajärjekorda → hooaja aasta (KASITSI 00-2).
* Aastatevaheline kontroll 1987–2008: uus kordus ainult 1471729 (1993 ACRSCI / 2001 ACRDUM, KASITSI 00-3); 32001
  (1988 P / 2007 VA) on eri seeriad.

| 2026-12-08 | 2001–2008 töödeldud (8 tabelit, = Koond); Koond 2001–2008 ref; üldine tabelilaadija ja taaspüügiveeru parser | §22 |

## 23. Häädemeeste (Pulgoja linnujaam) eraldi (2026-12-08)

Otsus §11.2: SUPER.DBF-i KOHT=H kirjed korrastatakse samade reeglitega, kuid **eraldi väljundiks**
`data/out/haademeeste/<aasta>/haademeeste_<aasta>_{rongastused,korduspyygid,kokkuvote}.csv`,
skript `scripts/11_build_haademeeste.py`. Vaibla väljunditega neid ei segata.

### 23.1 Koht
Perm, T. lõputöö (TÜ, juh. M. Leivits; Drive) „Roolindude (*Acrocephalus* sp) püügiefektiivsust mõjutavad
tegurid Häädemeeste Pulgoja linnujaamas sügisrände perioodil“: Pulgoja linnujaam **58°06'N, 24°28'E**
(→ 58.10000, 24.46667), osa üleeuroopalisest „Acrocephalus“-projektist, töötas 1990–2011 (Leivitsad, Vilbaste jt).
Sama töö järgi kasutati seal 1990–2005 väikestel roolindudel seeriat **XB** ja rästas-roolinnul **P**. DBF-is tähti
ei ole, seega jääb „Rõngakood:tähed“ tühjaks (KASITSI H-2).

### 23.2 Andmed ja väljade tähendus
* 7 591 kirjet, ainult *Acrocephalus*-projekti liigid: ACRSCH 4 327, ACRSCI 2 191, ACRRIS 833, ACRARU 210, ACRDUM 29,
  ACROLA 1. Aastad 1991 (2 710; 26.07–03.09), 1993 (2 025; 22.07–31.08), 1994 (2 856; 25.07–29.08). 1992 puudub.
* **KUUP ja TP1–TP6 on päevaseerianumbrid ajastuga 1899-12-30** (Excel/Lotus). Kontroll SUPER-i Vaibla-osaga (KOHT=V):
  7 460 / 7 460 kuupäeva = X90/X91 kuupäev. AKUP = päev aasta algusest, lugedes nullist (kõigil 7 591 real KUUP−1.1);
  AASTA = aasta kaks viimast numbrit (klapib kõigil).
* KAALYM (ümardatud mass), KATASA, TBTASA, KOEF, POORD, PENT (pentaad) on 1990ndate analüüsi tuletatud väljad → väljundisse
  ei lähe. SUGU-välja pole → sugu U. KELL = täistund → „HH:00“ (ajastandard vt §16).
* Tühi/puuduv: TIIB 0, KAAL 0, RASV 9 → tühi (§11.3). Vanus: J→3, A→4, tühi→2 (15 lindu).
* Rõngad on unikaalsed (0 kordust) ega kattu ühegi Vaibla rõngaga (SUPER V-osa ja kõik väljundid 1987–2008).

### 23.3 Taaspüügid
TP-d on ainult 1994 (537 linnul 647 TP-väärtust, 27.07–29.08). 1991 ja 1993 TP-väljad on tühjad: kas neil aastatel
taaspüüke ei sisestatud, on lahtine (KASITSI H-3). Nagu Vaiblas: **üks rida iga erineva (rõngas, kuupäev) kohta**.
16 linnul on sama kuupäev mitmel TP-väljal (15× kaks, 1× kolm korda, kokku 17 liigset väärtust); need on üheks reaks märkusega „sama kuupäev N korda“ → **630 rida**.
11 taaspüüki on rõngastamise päeval (märkusega); 1 on enne rõngastust (5916616, KASITSI H-4).

| Aasta | Linde | Taaspüüke |
|---|---|---|
| 1991 | 2 710 | 0 |
| 1993 | 2 025 | 0 |
| 1994 | 2 856 | 630 |
| **Kokku** | **7 591** | **630** |

Kontrollitavad read: `data/out/haademeeste/haademeeste_kontrolli.csv` (4 rida, KASITSI H-4…H-6).

| 2026-12-08 | Häädemeeste (SUPER KOHT=H) eraldi väljundiks; kuupäevaseeria ajastu kontrollitud V-osaga; asukoht Permi lõputööst | §23 |

## 24. Rõngaseeriate järjestuse kontroll (2026-12-08)

Tänapäevaste Tabel-lehtede „vahemikud“ skripti eeskujul: `scripts/23_ring_gaps.py` → `data/out/kontroll/rongaplokid.csv`
ja `rongalyngad.csv`. Kõik 1987–2008 rõngastused pannakse kokku seeria kaupa (täht + numbrikohtade arv) ja sorditakse.
Kui naabernumbrite vahe on ≤ 10 (`max_gap`), on need üks plokk (koos kasutatud rõngasjada). Ploki sees puuduvad numbrid
loetakse lünkadeks: kirja panemata kadunud või katki rõngas, puuduv linnukirje või trükiviga numbris. Plokkide vahelisi auke ei
loeta: rõngad olid isiklikud ja neid kasutati ka mujal.

Tulemus (max_gap 10): 160 plokki, 60 272 rõngast, **186 puuduvat numbrit 39 ploki sees**. Neist 179 on ühe aasta ploki
sees (1987 9, 1988 60, 1989 17, 1990 43, 1991 6, 1992 23, 1993 2, 2001 8, 2002 11) ja 7 kahe aasta piiril.
Suured x-jadad on peaaegu täielikud (1370001–1375000: 4 983 kasutatud, 17 puudu; 1380001–1385000: 4 975 ja 25).
Järelikult ei ole 1988 ja 1990 puuduvad linnud (Koond − väljund, §17, §21) üksikud augud jadades. Need on terved
rõngasjadad (või -lehed), mida allikates pole. 1988-s on lünki kõige rohkem (H- ja väikesed jadad; Terje leht on ainus allikas).

## 25. Väljavõte: pääsukesed 1987–2026 (Anita uurimistöö jaoks, 2026-12-08)

`scripts/30_extract_species.py paasukesed_1987_2026 HIRRUS RIPRIP DELURB` → `data/out/valjavotted/` (gitist väljas:
tänapäevastes ridades on rõngastajate nimed). Ainult rõngastused. Allikad: 1987–2008 selle repo väljundid; 2015–2026
live-tabel „Kõik Vaibla rõngastused 2015-2026“ (IMPORTRANGE eri aastate Tabelitest), rclone'iga xlsx-iks eksporditud
(valemite asemel väärtused) → samm 03 → `data/interim/modern/`. Ekspordis on kuupäev Exceli seerianumber ja kellaaeg
päevamurd: teisendatud ISO kuupäevaks ja HH:MM-iks.
* Kontroll Koondi vastu (liik × aasta, kõik 27 hooaega): **kõik klapivad**, v.a HIRRUS 1990 518 vs 524 (−6). Ka
  2015–2026 live-ekspordi kõik aastad klapivad, seega importrange'i valemid olid ekspordis täielikult arvutatud.
* Google Sheet „Vaibla pääsukesed 1987-2026 (rõngastused) – Anita“ (Drive, Vaibla kaust): lehed Kokkuvõte (COUNTIFS
  aasta × liik × vanus, suhe 3/4), Rõngastused (59 284 rida), Info. Asukoha veerg jäeti välja, sest kõigil ridadel on
  sama väärtus (Drive'i üleslaadimise 10 MB piir). Hübriidid (HIRDEL, HIRRIP, RIPDEL; 18) ei ole sees.
* 1987: kõigi pääsukeste vanus „lv“ → 2. Noor/vana suhet 1987 kohta arvutada ei saa.

| 2026-12-08 | Häädemeeste eraldi; rõngaseeriate lünkade kontroll; pääsukeste väljavõte 1987–2026 | §23–25 |

## 26. Aastatabelid Google Sheetsis ja parandustabel (2026-12-08)

Eesmärk: iga vana aasta jaoks tänapäevaste „Vaibla tabel YYYY“ failide sarnane Sheet, kus andmed on uusima malli
„Rongastusaruande_pohi_20260921_rongastajale“ kujul (kõik abitabelid ja valideerimised alles), ning käsitsi parandused
jõuavad väljunditesse automaatselt.

### 26.1 Ehitus

* `scripts/12_year_sheets.py <aastad>` → `data/out/sheets/<aasta>/{rongastused,korduspyygid,koond,info}.tsv` (gitist väljas).
  Liik teisendatakse malli `_Liigid` id-ks („<nimetus> <EURING>“, `_Liigid` CSV veerg 6). Kuus liiki, mida mall teisiti
  nimetab, on `ref/template_species_override.csv`-s (sh *Hir del* → „suitsu- ja räästapääsukese hübriid 90100“). Read on
  sorditud rõngakoodi järgi (tähed, number arvuna, kuupäev). Rõngakood:numbrid on mallis arvuveerg, seega eesnull kaob;
  see märgitakse Märkustesse. Kõigil 15 aastal ei jäänud ühtegi teisendamata liiki.
* `scripts/12_year_sheets_excel.ps1 <aastad>` (Excel COM) avab malli ainult lugemiseks ja täidab Rõngastused ja
  Korduspüügid alates teisest reast. Tekst kirjutatakse tekstivormingus, arvud (numbrid, koordinaadid, mass, tiib)
  arvudena. Lisatakse lehed **Info** (esimeseks: allikad, arvud, märkused, aasta KASITSI read ning hoiatus „ära paranda
  siin“), **Koond** (Koondi arv liigi kaupa vs `COUNTIF` andmetest, vahe; KOKKU rida) ja tühi **DailyPivot**.
  Tulemus: `data/out/sheets/<aasta>/Vaibla_tabel_<aasta>.xlsx`.
* Drive: kaust „Vaibla tabelid 1987-2008 (ühtlustatud)“ Vaibla kaustas. xlsx laaditi üles Google Sheetsiks pealkirjaga
  „Vaibla tabel YYYY (ühtlustatud)“. Kõik id-d on failis `ref/drive_tabelid.csv`.
* DailyPivot (lisatud Sheetsis, valemid): B3 `QUERY({Liik, ISO-kuupäev}, "… group by Col1 pivot Col2")`, kus kuupäev on
  tekstist dd.mm.yyyy tehtud yyyy-mm-dd, et veerud oleksid ajajärjekorras (tühi kuupäev → veerg „kuupäev puudub“).
  A4 `MAP(COUNTIF)` annab lindude arvu liigi kohta. Rida 1 `BYCOL(COUNT)` annab liikide arvu päevas, rida 2 `BYCOL(SUM)`
  lindude arvu päevas. A1/A2 on liike ja linde kokku.
* Kontroll: kõigi 15 faili DailyPivot A1/A2 = kohalik liikide ja ridade arv (1987 38/1127 … 2008 59/2968). Kuupäevad on
  järjekorras ja vigu ei ole. Koondi leht arvutub (1993 kontrollitud: 1000 vs 1001).
* Leitud: kolmel rõngastusel puudub kuupäev (KASITSI Ü7).

### 26.2 Parandused: üks parandustabel, mitte aastatabelid

Aastatabelid on **väljund**: need ehitatakse iga kord uuesti, seega neis tehtud käsitsi muudatused läheksid kaduma.
Parandused tehakse Google Sheetis „Vaibla vanad andmed – parandused“ (id `19t4wg7VUvtSC-KDbRDRBacOGMTzeZ0obutdz2poR8OA`).
Selles on lehed Juhend, Parandused ja Lisatud linnud ning valideerimised (aasta, leht, väli, staatus).
* `scripts/05_fetch_corrections.sh` ekspordib tabeli rclone'iga ja kirjutab `ref/parandused/Parandused.csv` ning
  `ref/parandused/Lisatud linnud.csv`.
* `10_build_year.py` (`apply_corrections`) loeb need iga aasta ehitamisel:
  * Lind leitakse aasta, lehe, tähe ja numbri järgi (eesnullid ei loe), soovi korral ka kuupäeva järgi.
  * Väli on malli veeru nimi või KUSTUTA. Staatus „ootel“ jäetakse vahele.
  * Kui „Vana väärtus“ on antud ja ei klapi, rida ei rakendata.
  * Liigi võib anda koodina (HIRRUS / Hir rus).
  * Rakendatud muutus lisab Märkustesse „käsitsi parandus: …“.
  * Lisatud linnud lisatakse vastavale lehele.
  * Aruanne kirjutatakse faili `data/out/<aasta>/vaibla_<aasta>_kasitsi_parandused.csv`.
* Tabel on praegu tühi. Kõigi aastate uuesti ehitamisel jäid lindude ja taaspüükide arvud samaks.

### 26.3 Värskendamine (lingid jäävad samaks)

1. Lisa parandused tabelisse.
2. `PARANDUSED_ID=… bash scripts/05_fetch_corrections.sh`.
3. `10_build_year.py` aastad järjest (1987 → 2008), seejärel `12_year_sheets.py` ja `12_year_sheets_excel.ps1`.
4. Drive'is ei saa faili sisu asendada, seega uut faili üles laadida ei tohi: link muutuks. Selle asemel:
   * laadi xlsx üles ajutise Sheetina;
   * kopeeri selle lehed Rõngastused, Korduspüügid, Koond ja Info olemasolevasse aastatabelisse
     (`copy_sheet_to_another_spreadsheet`);
   * asenda andmed väärtustena (`copyPaste PASTE_VALUES`);
   * kustuta ajutised lehed.

   DailyPivoti valemid jäävad alles ja arvutuvad uuesti.

### 26.4 Viga: OCR-liigi lähim kood ei olnud deterministlik

`clean_species` valis lähima teadaoleva koodi `min(KNOWN, …)` abil. KNOWN on hulk, seega võrdse kaugusega kandidaatidest
otsustas Pythoni sõnede räsi järjekord, mis muutub käivituskorrast käivituskorrani. 1988 Terje Taaspüügid rida 100
„mot lab“ on mõlemast kandidaadist kaugusel 2: ühel käivitusel tuli MOTALB, teisel MOTFLA. Nüüd sorteeritakse kandidaadid
ja võrdsuse korral võetakse tähestikus esimene. Aruandesse (`ocr_parandused`) kirjutatakse „TIE MOTALB/MOTFLA … check“.
„mot lab“ → MOTALB sobib ka 1987. a rõngastusega (1085247 *Mot alb*). Kontroll: kõik 15 aastat ehitati kahe eri
`PYTHONHASHSEED`-iga ja väljundid olid baidi täpsusega samad. Juba üles laaditud 1988. a Sheetis parandati see üks rida
(liik linavästrik, märkusest kadus „LIIK ERINEB“).

| 2026-12-08 | Aastatabelid 1987–2008 Sheetsis (mall + Info/Koond/DailyPivot); parandustabel ja `apply_corrections`; OCR-liigi võrdsuse deterministlik valik | §26 |

## 27. Rõngaseeria tähed (Rõngakood:tähed) vanadel rõngastel (2026-12-08)

Kristjani tähelepanek: 1990. aastate ja 2000. aastate alguse failides puudub rõngastel sageli seeriatäht.

### 27.1 Seeriate põhimõte (Kristjan, 2026-12-08)

* Kõige väiksemate rõngaste seeria **X** oli tegelikult ilma täheta. Need rõngad võivad igal pool olla ilma täheta.
  Neid pandi kõigile väikestele lindudele, käblikust ja pöialpoisist kuni rasvatihaseni.
* Järgmine suurus oli **P** (puukoristaja, rästas-roolind, punaselg-õgija jt). Tänapäeval on selle asemel PA ja
  terasest PT, kuid vanu P-rõngaid on pandud ka viimastel aastatel.
* Järgmine suurus oli **H**, tänapäeval HK, jne.
* Esimene täht on suurus. Teine täht **T** tähendab terast (PT, HT …). Erand on eriseeria **MH**, mis on alati olnud
  kahetäheline.
* Tänapäevased seeriad ja liikidele lubatud suurused on Sheetis „Seeriad“ (`1MQ2J8cZf6SFxc5LfxEPsg4Blu_9wPzmbWHyxr2y2P-k`,
  lehed Seeriad ja Liigid). Need eksporditi Windowsi rclone'iga (`rclone backend copyid gdrive: <id> <kaust>
  --drive-export-formats xlsx`, sest WSL-i rclone on vana) ja puhastati failideks `ref/seeriad.csv` (28 seeriat) ja
  `ref/seeriad_liigid.csv` (404 liiki: EURING, 3+3, nimed, lubatud seeria(d)).

### 27.2 Otsingu järjekord (`scripts/13_ring_letters.py`)

Allikas kirjutatud tähte ei muudeta kunagi. Tõendiks sobivad ainult **allikas kirjutatud** tähed: kõigi vanade aastate
väljundid (selle sammu lisatud tähed loetakse tühjaks) ja tänapäevane tabel „Kõik Vaibla rõngastused 2015–2026“
(`data/interim/modern`, §25). Viimases on palju vanu suurte rõngaste seeriaid, mis on siiani kasutusel.

| Reegel | Tingimus | Täht |
|---|---|---|
| K | käsitsi tabel `ref/rongatahed_kasitsi.csv` (praegu: 1989 punaselg-õgijad 51–69 → P, Kristjan; KASITSI Ü4) | tabelist |
| X1 | 7-kohaline number | X |
| X2 | 6-kohaline number 950000–999999 kuni 1988 (X-seeria enne 1 000 000; jätk 1046501 … 1987) | X |
| B | sama rõngarida: tähega rõngas, sama kohtade arv, ≤10 numbri ja ≤15 hooaja kaugusel. Eelistatakse sobivat kandidaati (sama liik või liigile lubatud suurus); muu liigi rõngas ainult siis, kui sobivat pole 1000 numbri sees | kandidaadi täht |
| S | sama seeria lähedal: tähega rõngas, sama kohtade arv, ≤50 000 numbri ja ≤15 hooaja kaugusel, sama liik või liigile lubatud suurus; lähim võidab | kandidaadi täht |
| J | eelnevalt lahendatud rõngarea jätk (≤10 numbrit, ≤5 hooaega; korduvalt) | sama |
| L | ainult liigi järgi, kui liigile lubatud suurused on kõik üks perekond ja see pole X (nt täpikhuik → MH); numbrit pole kinnitatud | perekonna täht |

* Suuruse perekond on esimene täht. Erandid: MH; X, C ja V loetakse X-perekonnaks; SA.
* Naabrireeglid (B, S, J) nõuavad vähemalt 4-kohalist numbrit. 1–2-kohalised numbrid (Acc gen 52, Str ura 53–54,
  Acc nis 7–8) andsid valesid naabreid.
* Märkused, kui midagi on kahtlast (`kontrolli`):
  * seeria perekond ei sobi liigile ja tõendiks on muu liigi rõngas;
  * lähedal on ka teise sobiva seeria rõngas („lähedal ka seeria …“);
  * X-rõngas liigil, kellel on alla 5 X-rõngaga linnu („liik või number vale?“).
* Väljund `ref/rongatahed.csv` (ainult mitte-X read: aasta, number, liik, täht, reegel, tõend, kontrolli). X-reeglid
  on koodis (`x_rule`). Teine käivitus annab sama tabeli (püsipunkt).
* `10_build_year.py` (`apply_ring_letters`) täidab tähe Rõngastustes ja Korduspüükides. Mitte-X täidetud tähe kohta
  lisatakse Märkustesse „rõngatäht P tuletatud (S: …)“ ja vajaduse korral „– KONTROLLI: …“. Vana märkus „rõngaseeria vana
  tähis teadmata (mitte x)“ eemaldatakse. Aruanne kirjutatakse faili `data/out/<aasta>/vaibla_<aasta>_rongatahed.csv`.
* Terje 1992–93 lehtedel oli X-seeria kirjutatud „X“-ina, teistes allikates tühjana. Nüüd on kõik X-rõngad ühtlaselt
  tähega X, mis vastab mallile ja tänapäevasele kasutusele.
* Toorandmete vahefailid (`data/interim`) jäid muutmata, et päritolu oleks jälgitav. Tähed lisatakse ainult väljundisse:
  impordi-CSV-d, aastatabelid ja Sheetsid.

### 27.3 Tulemus

* 47 320 rõngast said tähe:

  | Reegel | Rõngaid |
  |---|---|
  | X1 | 45 991 |
  | X2 | 659 |
  | S | 588 |
  | B | 46 |
  | K | 19 |
  | J | 6 |
  | L | 2 |

* Mitte-X tähti oli 661 (reeglid K, B, S, J ja L): P 391, H 252, MH 8, U 6, T 3, R 1.
* Kontrollida tuleb 18 rida (KASITSI Ü8).
* Tähe saamata jäi 9 rõngast (`data/out/kontroll/rongatahed_lahtised.csv`):
  * 1988 98474 ja 98478 on ilmselt X 980474 ja 980478; 112048 ja 112683 on 7-kohalised numbrid, millest puudub
    number (KASITSI Ü9);
  * 1990 Acc gen 52, 1992 Str ura 53–54 ja Acc nis 7–8: liigile sobib mitu suurust ja number on liiga lühike.
* Uuesti ehitamisel jäid read ja kõik muud väljad samaks. Muutusid ainult Rõngakood:tähed ja Märkused.
* `23_ring_gaps.py` loeb rõngaplokid nüüd koos tähtedega. Plokid liitusid mõistlikult (P 43551–43800 1991–2001;
  U 473401–473419; T 27301–27305; MH 21331–21344; R 8251–8255). Lünki jäi 192 (KASITSI R-1).
* Tänapäevases tabelis 2015–2026 on 157 vana 7-kohalist rõngast ilma täheta. Neid ei muudetud, sest see tabel ei
  kuulu selle töö väljundisse.

### 27.4 Sheetsi värskendamine

* Aastatabelite Info lehele lisati rida „Rõngakood:tähed“. Seal on lühidalt reeglid ja viide KASITSI Ü4, Ü8 ja Ü9-le.
* `scripts/14_refresh_book.ps1 <out.xlsx> <aastad>` teeb ainult andmetega töövihiku, kus iga aasta kohta on lehed
  R<aasta> (Rõngastused), K<aasta> (Korduspüügid) ja I<aasta> (Info). Ühised funktsioonid on failis
  `scripts/sheets_common.ps1`.
* Viga parandatud: `Read-Tsv` tagastas ühe reaga failist (ainult päis, 1993 Korduspüügid) rea asemel lahtrid. Seetõttu
  oli 1993 Sheeti Korduspüükide A-veerus päise tähed. Värskendus tühjendab lehe ja kirjutab selle üle.
* Värskendusfailid laaditi Drive'i ajutise Sheetina. Iga aasta lehed kopeeriti olemasolevasse aastatabelisse, andmed
  kleebiti väärtustena (`PASTE_VALUES`) ja ajutised lehed kustutati. Lingid jäid samaks.

| 2026-12-08 | Rõngaseeria tähed vanadel rõngastel: `13_ring_letters.py` (K/X1/X2/B/S/J/L), `apply_ring_letters`; ref/seeriad*; 47 320 tähte, 9 lahtist, 18 kontrollida; Sheetsid värskendatud samade linkidega | §27 |
