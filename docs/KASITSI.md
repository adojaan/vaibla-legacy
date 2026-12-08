# Käsitsi kontrollimist vajavad kohad

Elav nimekiri: mida masin ei saa otsustada ja mida tuleb vaadata paberilt (välipäevik, trükitud aruanne, skann).
Iga rea juures: kus vaadata ja mida otsustada. Kui otsus on tehtud, kirjuta see siia ja `docs/LOG.md`-sse.
Masina täisnimekirjad: `data/out/<aasta>/vaibla_<aasta>_konfliktid.csv` (veerg `status = needs_review`).

## Kõiki aastaid puudutav

| # | Küsimus | Kus vaadata | Staatus |
|---|---|---|---|
| Ü1 | **Kellaaja süsteem.** 1992 kaaskiri: „Kellaaeg on päikeseaeg“ (Kristjan: päikese- ehk vööndiaeg). Tänapäeva andmed on suveajas. Tuleb kindlaks teha, mis aega igal aastal kasutati (vt LOG §16), et rände dünaamikat saaks aastate vahel võrrelda. Seni **kellaaegu ei teisendata**, kirjutatakse nii, nagu allikas. | kaaskirjad, päevikute päised; ajaloolised ajavööndi andmed | lahtine |
| Ü2 | Vanade mitte-x seeriate tähed (p, h, u, k …): millised rõngad millise tähega? **Osaliselt leitud (LOG §21.2):** Terje 1988 lehtedel on tähed H (ACRARU, LANCOL, rästad, GALGAL …), P (ACRARU), E ja T (piilpart), „MH“ (täpikhuik); 1992–1993 suurte rõngaste lehtedel P ja H; 1987 tabelis „H-“. Need lähevad nüüd veergu „Rõngakood:tähed“. Lahtine: kas need tähed vastavad tänapäeva seeriakoodidele ja millised tähed on rõngastel, kus allikas tähte ei anna (1989–1991, 1987 P 22054 jt). **2026-12-08 (LOG §27):** puuduvad tähed on tuletatud (X ~46 650 rõngal, P 391, H 252, MH 8, U 6, T 3, R 1). Lahtised ja kontrollitavad: Ü8. | rõngastuskeskuse vanad nimekirjad / Kristjan | osaliselt |
| Ü3 | Rõngastajate nimed (malli väli „Rõngastaja“). | päevikud / Kristjan | lahtine |
| Ü4 | **Lühikesed rõnganumbrid ilma seeriatäheta** Terje „suurte rõngaste“ lehtedel. 1989 punaselg-õgijad 51–69 (Kristjan: õgijad olid P-rõngastega). 1990 kanakull 52, 1992 händkakk 53, 54, raudkull 7, 8, täpikhuik 37, 39, 1991 sinikael-part 27303, raudkull 473406 jt. Samad numbrid kordusid eri aastatel eri liikidel, seega on need eri seeriad. Täht ja täispikk rõngakood tuleb leida mujalt. Lisaks: H 43729–43750 on 1988 rästad/rähn (H-täht Terjel) ja 1992 rästas-roolinnud ilma täheta (ilmselt P). **2026-12-08 (LOG §27):** tähed lisatud: 1989 õgijad 51–69 → P (Kristjan), 1992 täpikhuik 37, 39 → MH (liigi järgi), 1992 rästas-roolinnud 437xx → P (P 43551–43800 jada), sinikael-part 27303 → T (T 27304), raudkull 473406 → U (U 473409). Täispikk number on ikka teadmata. **Lahtised:** 1990 kanakull 52, 1992 händkakk 53, 54 (L või R), 1992 raudkull 7, 8 (U või MH). | P-seeria nimekiri / päevik | osaliselt |
| Ü5 | Koond = ainult rõngastused (Kristjan, 2026-12-07). Kontrollitud 1987–1993: varasema aasta lind (sama number, täht ja liik) uue rõngastusena oli ainult **985187** (88-9, parandatud reegliga, LOG §21.4). Ülejäänud aastatevahelised kordused on eri linnud: Ü4 lühikesed numbrid, 91-6, 88-8. | — | kontrollitud |
| Ü6 | **Taaspüük enne rõngastust** (kuupäevaviga ühes kahest): 1989 1123607, 1132392, 1132896; 1990 1384998, 1384999; 1991 1497026 (aasta 1919); 1992 1491717; 2004 XB 06571. Leitud väljundite võrdlusest (taaspüügi kuupäev < rõngastuse kuupäev). | paber | lahtine |
| Ü7 | **Rõngastused ilma kuupäevata** (mallis on Kuupäev kohustuslik; aastatabeli DailyPivotis veerg „kuupäev puudub“): 1989 hüüp 8251, 1990 kanakull 52 (vt Ü4), 1991 kõrkja-roolind 1498549. Kuupäev tuleb leida paberilt ja kirjutada parandustabelisse (Väli = Kuupäev). | päevik / suurte rõngaste lehed | lahtine |
| Ü8 | **Tuletatud rõngatähed (LOG §27) – kontrollida.** 18 rida on failis `data/out/kontroll/rongatahed_kontrolli.csv`. Märkustes on neil „rõngatäht … tuletatud … – KONTROLLI“.<br>• X-rõngas haruldasel X-liigil (ehk vale liik või number): 1987 1085428 ACRARU, 1988 1191659 JYNTOR, 1197374 LANCOL, 1990 1381665 ALAARV, 1992 1470295 JYNTOR, 1470889 LOXCUR, 2001 1462729 ACRARU, 2002 1462985 ALAARV, 2003 1957339 ALAARV.<br>• H-jadas liik, mis praegu saaks P: 1989 162261, 162268 ALCATT, 162264 ACTHYP; 1990 215979, 216004 JYNTOR, 216002 DENMIN.<br>• Muud: 1990 tait 27301 T-jadas; 1992 täpikhuik 37, 39 → MH ainult liigi järgi.<br>**Ilma täheta jäid** (`rongatahed_lahtised.csv`): Ü4 lühikesed numbrid ja Ü9. Leitud tähe saab kirjutada parandustabelisse (Väli = Rõngakood:tähed). | päevik, suurte rõngaste lehed, Matsalu seeria-aruanded | lahtine |
| Ü9 | **Tõenäoliselt puuduv number** (1988): 98474 MOTALB ja 98478 ACRSCH on 23.07, samal päeval 980475–980477; 980474 ja 980478 puuduvad jadast → ilmselt **X 980474, X 980478**. 112048 EMBSCH ja 112683 ACRSCI (taaspüügid, rõngastus puudub, 88-7) on ilmselt 7-kohalised X-numbrid ühe numbrita. Parandus: parandustabelis Väli = Rõngakood:numbrid. | Terje 1988 / päevik | lahtine |

## 1991

| # | Küsimus | Kus vaadata | Staatus |
|---|---|---|---|
| 91-1 | **54 lindu on Koondis (päevikutes), aga mitte üheski aruandeliini allikas** (X91, ACRO91, trükitud aruanne/OCR, Terje). Liigiti: kuldnokk STUVUL 11 (aruandes 11 / Koondis 22), musträstas TURMER 10 (3/13), vainurästas TURILI 7 (3/10), punarind ERIRUB 6 (39/45), hallrästas TURPIL 5 (3/8), laulurästas TURPHI 4 (3/7), tikutaja GALGAL 2 (2/4), raudkull ACCNIS 1 (1/2), sinikael-part ANAPLA 1 (1/2), pruunselg-põõsalind CURCOM 1 (62/63), must-kärbsenäpp FICHYP 1 (104/105), metsvint FRICOE 1 (19/20), mets-lehelind PHYSIB 1 (12/13), kadakatäks SAXTRA 1 (8/9), aed-põõsalind SYLBOR 1 (68/69), käblik TROTRO 1 (2/3). Põhiliselt suured rõngad: trükitud aruande suurte rõngaste leht (216945–216950, 221101–221119) sisaldab ainult 30 lindu. | **välipäevik 1991** (eriti kuldnokapojad, rästad, punarind) | lahtine |
| 91-2 | **Rõngas 1470232 on kahel linnul**: FICHYP (11 h, tiib 75, 12,5 g) ja SYLBOR (15 h, tiib 82, 19,3 g). Mõlemad on X91-s, Terjel ja trükitud aruandes. Rõngast 1470233 pole üheski allikas, seega on üks neist tõenäoliselt 1470233. Väljundis on kaks rida märkusega. Taaspüük 05.08.1991 on X91-s SYLBORi real, aga väljundis seotud FICHYPiga. | päevik 28.07.1991 | lahtine |
| 91-3 | 9 rõngast (1494553–54, 1494674, 1496373–74, 1496498, 1496926, 1496928, 1497161): X91 ja ACRO91 annavad kuupäevaks 28.08, Terje 20.08, OCR 26.08 (1497161 puhul 28.06). Valitud on DBF (28.08). | trükitud aruanne / päevik | lahtine |
| 91-4 | Kadakatäks 1496459 on X91-s kahel identsel real. Koond 9 = X91 ridade arv, seega võib teine rida olla erineva rõngaga lind. | päevik 15.08.1991 | lahtine |
| 91-5 | Skannide lüngad. Trükitud aruande skannides (Vaibla1991-1/-2/-3.pdf, 72 lk) puuduvad rõngad 1494301–350 (üks leht; selle asemel on leht 1494201–250 kaks korda, ilmselt topelt söödetud). Lisaks puuduvad 1494516–554, 1494601–614, 1494651–674 ja 1494701–723. Need linnud on olemas X91-s ja Terjel, seega andmeid ei kao. Küsimus on ainult selles, kas paberil on need lehed olemas (mitteskannitud lehed või varem saadetud aruanne). | paberkaust 1991 | info |
| 91-6 | Rõngas **1470250** on 1991. aastal ACRDUM (28.07.1991, kõigis neljas allikas) ja 1992. aastal rasvatihase poeg (10.06.1992, pesakond 1470245–1470270, eelmise aasta rõngaste jääk). 1991 kirje ei sobi naabritega (1470239 on 29.07, 1470240 on 27.08), seega on see tõenäoliselt juba paberil vale number. Võimalik, et õige on puuduv 1470233 (vt 91-2). | päevik 28.07.1991 | lahtine |

## 1992

| # | Küsimus | Kus vaadata | Staatus |
|---|---|---|---|
| 92-1 | 1494643 sugu: X92 = M, Terje = F, OCR = tühi. Valitud on X92. | trükitud aruanne | lahtine |
| 92-2 | Rõngad 1470357–1470392 (36 lindu) olid Terje 1992 lehel, aga on tõstetud 1993. aastasse (Kristjan kinnitas 2026-12-07). | — | **otsustatud** |
| 92-3 | Trükitud aruande skannist puuduvad rõngad 1495256–1495400 (145 lindu, umbes 3 lehte) ja 1499451–1499485 (35). Need on olemas X92-s ja Terjel. | paberkaust 1992 | info |
| 92-4 | Kaaskiri: „Aruanne kattub osaliselt varemsaadetuga“. Kontrollisin: 1992 aruande OCR-is **ei ole ühtegi 1991. a lindu** (sama rõngas ja liik). Varem välja jäetud „83 kordust“ olid minu OCR-i puhastusreegli viga (LOG §15). Kattuvus tähendab ilmselt midagi muud, näiteks et osa 1992 lehti oli juba varem eraldi saadetud. | kaaskiri | info |
| 92-5 | Ohakalind CARCAR: X92-s ja Terjel on 1 lind, Koondis 0. | päevik 1992 | lahtine |

## 1993

| # | Küsimus | Kus vaadata | Staatus |
|---|---|---|---|
| 93-1 | Ainus kirjetasemel allikas on Terje (X93 on ainult liigiti koondtabel). Liigiti erinevused Koondist: ACRRIS +2, ACRSCI +1, PHYCOL +2, ACRSCH −1, PHYLUS −2, ERIRUB −1. Need on tõenäoliselt Terje sisestusvead liikides (roolinnud ja lehelinnud omavahel). Kirjetasemel saab kontrollida ainult paberilt. | trükitud aruanne 1993 / päevik | lahtine |
| 93-2 | Rõngas 1496958 ERIRUB on Terjel kaks korda: 21.08 ja 29.08. Koondis on punarinde 2. Kas teine lind on teise rõngaga või on 29.08 taaspüük? | päevik 1993 | lahtine |
| 93-3 | Terje 1993 lehel olid aastad 1994–2002 (25 rida). Tegu oli lohistamisega täitmise veaga: päev ja kuu on õiged, aasta kasvas iga reaga. Parandatud automaatselt 1993-ks (LOG §14.2). | — | parandatud |

## 1990

| # | Küsimus | Kus vaadata | Staatus |
|---|---|---|---|
| 90-1 | **899 lindu on Koondis, aga mitte X90-s, VAIBLA90-s ega Terje sisestuses.** Suurimad vahed: rasvatihane PARMAJ 468 (aruandes 191 / Koondis 659), must-kärbsenäpp FICHYP 152 (51/203), punarind ERIRUB 32 (393/425), punaselg-õgija LANCOL 31 (0/31), siisike SPISPI 30 (5/35), sabatihane AEGCAU 24 (50/74), karmiinleevike CARERY 20 (63/83), väänkael JYNTOR 16 (2/18), ACRSCI 9, CURCOM 9, PRUMOD 9, TURMER 8, PHYCOL 12, SYLBOR 11, piiritaja APUAPU 4 (0/4) jt (täisnimekiri on failis `data/out/1990/vaibla_1990_kokkuvote.csv`). **Hüpotees:** 1990 aruandeliinis **pole ühtegi kirjet enne juulit**, kuigi 1991 ja 1992 on kevadkirjed olemas (aprill–juuni). Puuduvad liigid on tüüpilised pesakastide pojad (rasvatihane, must-kärbsenäpp, väänkael) ja kevadised linnud. Rõngaid 1351001–1351750 ja 1352001–1352700 ei ole 1989–1993 andmetes kasutatud: kas need on 1990 kevade rõngad? **Kristjan (2026-12-07):** kevadised on ilmselt pesakastipojad, mis klapib liikidega. Õgijad on P-rõngastega ja tuleb otsida eraldi allikast (vt Ü4). Siisike ja sabatihane viitavad, et puudu on ka sügisene rõngastus (pärast septembrit). | **välipäevik 1990** (aprill–juuni pesakastid; oktoober–november); P-seeria | lahtine |
| 90-2 | X90-s on linnurõngaga **kaks nahkhiirt**: 1381639 „VesNil“ (19.07.1990) ja 1381927 „PleAur“ (01.09.1990). Need on lindude failist välja jäetud (`valja_jaetud.csv`). Kas need tuleks vormistada eraldi? | — | info |
| 90-3 | X90 ja Terje erinevad kuupäevas ühe päeva võrra: 1351787 (15/16.09), 1373789 (13/12.09), 1374999 (14/13.09), 1381891 (29/28.08), 1383596 (22/21.08). Valitud on X90. | trükitud aruanne / päevik | lahtine |
| 90-4 | 1352973 vanus: X90 A (4), Terje J (3). 40201 ja 40202 ACRARU kell: VAIBLA90 18, Terje 20. Valitud on DBF. | aruanne | lahtine |
| 90-5 | Terje 1990 sisestuses puuduvad kõik kadakatäksid (SAXTRA 31) ja leevikesed (PYRULA 29), 1991 sisestuses kadakatäksid. Need on olemas X90-s ja ei ole kadunud. Võib-olla jäid paberil eraldi lehele? | — | info |
| 90-6 | 1990 talvel (oktoober–detsember) on X90-s 15 kirjet (rasvatihased söögimajas jm). Need on tõenäoliselt õiged, mitte kuupäevavead. | — | info |

## 1989

| # | Küsimus | Kus vaadata | Staatus |
|---|---|---|---|
| 89-1 | **374 lindu on Koondis, aga mitte aruandeliinis** (VARIA'89 + Terje). Kõik aruandeliini kirjed on 23.07–september 1989. Suurimad vahed: rasvatihane PARMAJ 126 (23/149), sabatihane AEGCAU 73 (0/73), sinitihane CYACAE 26 (110/136), must-kärbsenäpp FICHYP 19 (8/27), punarind ERIRUB 18 (49/67), kuldnokk STUVUL 16 (0/16), ACRSCH 14, punaselg-õgija LANCOL 7 (19/26), siisike SPISPI 7 (0/7), musttihane POEPAL 7 (0/7), CURCOM 6, ACRSCI 6, TURPHI 5 jt. Muster on sama mis 1990-l: kevad (pesakastid, kuldnokapojad) ja sügis (tihased, siisike) puuduvad. | välipäevik 1989 | lahtine |
| 89-2 | Hommikused 8 rõngast 1300081–1300088: VARIA'89 annab kellaajaks 22, Terje 12. Teised erinevused: 1123653 (7/9), 1123679 (16/18), 1131885 (7/10), 1300148–49 (10/13). Valitud on VARIA. | paber 1989 | lahtine |
| 89-3 | Kuupäevad: 1150791 (VARIA 28.08 / Terje 29.08) ja 1300979 (31.08 / 27.08). 1184951: Terje aasta 1990, parandatud 1989-ks VARIA järgi. | paber 1989 | lahtine |
| 89-4 | Rõngas 1189902 on Terjel kaks korda (ACRSCH ja CARERY), VARIA-s seda pole. Üks on Terje rõnganumbri viga. Valitud on CARERY. | paber 1989 | lahtine |
| 89-5 | VARIA'89 kaal on täisarvuni ümardatud (13 vs Terje 12,7), tiib 1123561: VARIA 8 (rikutud), Terje 70. Vanus 1123612, 1300057, 1300101: VARIA A, Terje J. | — | info |
| 89-6 | VARIA'89-s on nahkhiir „MYODAS“ (linnurõngaga), lindude failist välja jäetud. | — | info |

## 1988

| # | Küsimus | Kus vaadata | Staatus |
|---|---|---|---|
| 88-1 | **374 lindu on Koondis, aga mitte Terje 1988 sisestuses** (ainus kirjetasemel allikas). Kõik kirjed on 23.07–september. Suurimad vahed: rasvatihane PARMAJ 168 (29/197), must-kärbsenäpp FICHYP 42 (5/47), siisike SPISPI 26 (47/73), punarind ERIRUB 25 (23/48), põhjatihane POEMON 12, sootihane POEPAL 12, PHYCOL 10, väänkael JYNTOR 9 (1/10), metsvint FRICOE 9, TURPHI 7, piiritaja APUAPU 6 (0/6), kuldnokk STUVUL 6 (0/6), SYLATR 6, pöialpoiss REGREG 5 (0/5) jt. Sama muster mis 1989–1990: kevad (pesakastid) ja sügis puuduvad. | välipäevik 1988 | lahtine |
| 88-2 | Rõngas **996401 on viiel järjestikusel real** (28.07, kellaajata): PHYCOL 4, PARMAJ 3, SYLBOR 4, PHYCOL 3, FICHYP 4. Ilmselt 996401–996405 (number jäi sisestamisel kordama). Väljundis 5 lindu sama numbriga, märgitud. | paber 28.07.1988 | lahtine |
| 88-3 | **996426 ja 996427 kaks korda:** 13.08 (CARSPI → SPISPI, TROTRO, kellaajata) ja 20.08 (SYLATR isane 14:15, FRICOE emane 14:20). Üks paar on vale numbriga. **1155652**: CARERY 29.07 ja ACRSCI 04.08. | paber 1988 | lahtine |
| 88-4 | **H-rõngad kahel liigil:** H 197391 GALGAL 09.08 / ACRARU 10.08; H 197396 ja 197397 LANCOL 12.08 / ACRARU 13.08; H 43748 TURPHI 13.08 / TURILI 14.08. Kas H-tähega oli kaks eri suurusega seeriat või on numbrid valed? | paber 1988; H-seeria nimekiri | lahtine |
| 88-5 | Rõngastuslehel korduv rida hilisema kuupäevaga → **taaspüügiks** tehtud: 1125693 ACRSCH (29.07 → 30.07, samad mõõdud), 1176912 ACRSCH (01.08 → 02.08), H 197362 ACRARU (11.08 → 20.08), H 185112 ACRARU (20.08 vanus 4 → 22.08 vanus 3: vanus erineb). | paber 1988 | lahtine |
| 88-6 | Imelikud seeriatähed: „MH“ 6459 täpikhuik (kas H?), E 45605 ja T 36916 piilpart (Koondis piilparte 1, Terjel 2). | paber 1988 | lahtine |
| 88-7 | 12 taaspüügil puudub rõngastus (ka 1987 väljundis): H 197373, 197377, 197379, 197381, 197388 ACRARU (1988 H-vahemik → rõngastusrida puudub Terje lehelt), H 173905 ACRARU, 112048 EMBSCH, 112683 ACRSCI, 990486 ACRSCH, H 1733944 ja H 1917211 ACRARU (võõrad rõngad?). 1085247: 1987 MOTALB, 1988 taaspüügil MOTFLA. | paber 1988, 1987 | lahtine |
| 88-8 | **H 186121**: 1987 punaselg-õgija (18.08.1987) ja 1988 suur-kirjurähn (04.09.1988), sama täht ja number. Üks neist on vale number (või rähn on 1987 õgija rõnga taaspüük valesti määratud liigiga?). | paber 1987, 1988 | lahtine |
| 88-9 | **985187 ACRSCH** oli Terje 1988 rõngastuslehel (24.07.1988), aga on rõngastatud 29.07.1987 → tehtud 1988 taaspüügiks (LOG §21.4). | — | parandatud |

## 1987

| # | Küsimus | Kus vaadata | Staatus |
|---|---|---|---|
| 87-1 | **78 lindu on Koondis, aga mitte 1987 tabelis** („Vaibla 1987 kõik koos“, ainus kirjetasemel allikas; Terje 1987 ja „Vaibla tabel 1987“ on selle koopiad). Kirjed on ainult 29.07–19.08 (projekti laager). Puudu: rasvatihane PARMAJ 19 (0/19), punarind ERIRUB 10 (8/18), sootihane POEPAL 7 (1/8), musträstas TURMER 5 (0/5), ACRDUM 4, PHYCOL 4, SYLATR 4, ACRRIS 3, CURCOM 3, LANCOL 3, PHYLUS 3, APUAPU 2, LOCFLU 2, POEMON 2, PRUMOD 2 jt. | välipäevik 1987 | lahtine |
| 87-2 | Tabeli lehe 2 veerg **„Vana kokkuvõte“** (vana aruande kokkuvõte) annab 1 131 lindu, nimekiri 1 128. Vana kokkuvõttes on rohkem: ACRDUM +1, ACRSCI +1, CARERY +2, CURCUR +1, FICPAR +1 (need klapivad Koondiga), vähem: EMBSCH −1, SYLATR −1, APUAPU −1. Need ~5 lindu olid paberaruandes, aga tabelisse ei jõudnud. | acroproject87 lehepildid / paberaruanne 1987 | lahtine |
| 87-3 | 1085471 PHYCOL: 04.08 (1a+) ja 05.08 (lv) → teine rida tehtud taaspüügiks. | paber 1987 | lahtine |
| 87-4 | 1987 suurtel rõngastel pole tabelis tähte (v.a „H-181053“, „H-186101…“). P 22054 ACRARU on 1987 tabelis ilma täheta ja 1988 taaspüügil P-tähega → 1987 lühikesed ACRARU numbrid on ilmselt P-seeria (vt Ü2, Ü4). | — | info |

## 2001–2008

Allikaks on iga aasta „kõik koos“ / rõngastusaruande tabel (Drive `2000d`). Koond 2001–2008 on loetud samadest tabelitest, seega lindude arv klapib Koondiga täpselt (LOG §22).

| # | Küsimus | Kus vaadata | Staatus |
|---|---|---|---|
| 00-1 | **Liigivahetus ühe linnu võrra Koondi ja tabeli vahel:** 2001 põhjatihane POEMON 47 (Koond 48) ja sootihane POEPAL 9 (Koond 8); 2002 soo-roolind ACRRIS 397 (398) ja tiigi-roolind ACRSCI 602 (601). Üks lind on tabelis ja Koondis eri liigina. Kumb on õige? | päevik 2001, 2002 | lahtine |
| 00-2 | **2005 tabelis vale aasta:** 1979557–1979567 ACRSCH kuupäevaga 10.08.2007 ja V82406–V82417 ACRRIS kuupäevaga 09.–10.08.2006. Päev ja kuu sobivad rõngajärjekorda, aasta lisas ilmselt Excel hilisemal ümbertippimisel. Parandatud automaatselt 2005-ks (`ocr_parandused.csv`). | — | parandatud |
| 00-3 | **1471729:** 1993 ACRSCI (30.08.1993) ja 2001 ACRDUM (15.07.2001). 2001 kasutati 1990ndate x-rõngaste jääke, seega üks number on vale. | päevik 1993, 2001 | lahtine |
| 00-4 | Välja jäetud (mitte linnud): 2001 „kadunud“ rõngad 8 (P-43775, 1462645, 1470524, 1493550, 1493901, 1496987, 1499984, 1553021), 2002 „katki“ 11, 2004 „katki“ 1, 2001 nahkhiir „suurkõrv“ 1. Koond neid ei loe. | — | info |
| 00-5 | 2007 soo veerus on märkused („DELURB x HIRRUS“ 2×, „ühel jalal jookse ja varbad puudu“). Need on viidud veergu Märkused. Hübriidid on Koondis HIRDEL. | — | info |
| 00-6 | Vanad koodid: CARFLA → ACAFLA (urvalind, 2001: 25 = 25), HIRRUSXDELURB ja DELXHIR → HIRDEL, PORANA → PORPOR (2005, trükiviga). 2001 märkus „1 kahest ilmselt HIPICT“ (2 lindu) on viidud Märkustesse, liiki ei muudetud. | — | info |
| 00-7 | 2004 XB 06571: taaspüük 24.08.2004 on varasem kui rõngastus. | tabel 2004 | lahtine |

## Häädemeeste (Pulgoja linnujaam, SUPER.DBF KOHT=H) — eraldi väljund

Vaibla andmetega segamata (LOG §23). 1991, 1993 ja 1994: 7 591 lindu, 630 taaspüüki (ainult 1994).

| # | Küsimus | Kus vaadata | Staatus |
|---|---|---|---|
| H-1 | **Kas Pulgoja jaama andmed on juba Rõngastuskeskuse andmebaasis** (jaama enda andmestik 1990–2011, Leivitsad)? Kui jah, ei tohi neid uuesti importida (topelt). Väljund on mõeldud võrdluseks või puuduva täiendamiseks. Rõngastaja on teadmata. | M. Leivits / Rõngastuskeskus | lahtine |
| H-2 | Seeriatähed: Permi lõputöö järgi kasutati 1990–2005 väikestel roolindudel seeriat XB ja rästas-roolinnul P. DBF-is tähti pole, tähed jäid tühjaks. Kas lisada? | — | lahtine |
| H-3 | 1991 ja 1993 taaspüüke DBF-is pole (1994-l on 630). Kas neid ei sisestatud? | päevikud | lahtine |
| H-4 | **5916616** ACRSCI: taaspüük 21.08.1994 on enne rõngastust 23.08.1994. | paber 1994 | lahtine |
| H-5 | Väikesed liigid lühikese (suure linnu) rõnganumbriga: **57329** ACRSCI (1991) ja **26119** ACRRIS (1993; ACRARU rõngad on 26116…). Kas liik või number on vale? | paber | lahtine |
| H-6 | **5910384** ACROLA (tarna-roolind), 1993, vanus tühi. Haruldane liik, kontrollida. | paber 1993 | lahtine |

## Rõngaseeriate lüngad (LOG §24)

| # | Küsimus | Kus vaadata | Staatus |
|---|---|---|---|
| R-1 | 186 puuduvat numbrit 39 rõngasjada sees (pärast rõngatähtede lisamist 192: jadad liitusid üle aastate, nt R 8251–8255, U 473401–473419; LOG §27) (`data/out/kontroll/rongalyngad.csv`; igal real on eelmine ja järgmine kasutatud rõngas koos kuupäeva ja liigiga). Kas need on kadunud või katkised rõngad, puuduvad linnud või numbrivead? Enim on 1988 (60) ja 1990 (43). | päevikud, Matsalu seeria-aruanded | lahtine |

## Kust veel puuduvaid vanu andmeid küsida (Kristjan 2026-12-08)

| # | Allikas | Mida küsida | Staatus |
|---|---|---|---|
| A-1 | **Matsalu rõngastuskeskus** | Nende aastate paberaruanded. Matsalus peaks kapitäite kaupa olema aruandeid nii isikute kui ka rõngaseeriate kaupa. Need sobivad lünkade (R-1) ja puuduvate jadade (1988, 1990) kontrolliks. | küsimata |
| A-2 | **Heino Veromann** (Matsalu kaudu) | Tema rõngastused Vaibla lähedal metsamaja juures, mis läksid Vaibla arvele. | küsimata |
| A-3 | **Margus ja Indrek Ots** | Vanad kevadiste poegade aruanded, märkmikud ja andmed. | küsimata |
