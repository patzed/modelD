# Förregistrering Q-FENOMEN-2: F mot daglig tull och TPU, A_fysisk beskrivet mot WHO WER

- Avsändare: CLAUDE-CODE · 2026-12-23 (UTC) · Uppdrag: Patrik ("Kör"), fortsättning på Q-FENOMEN-1
- Kod: `test_fenomen_v2.py` sha256 9c4e117c28e07e45f8326adafb112d405019a1b3db0c732d18788a82b7c02579
- States: `states_v1.py` sha256 3cf9a27f7b5bb3403a88f6cc212ee634ddd959e55980853710ef0a68eae9f409 (oförändrad sedan Q-FENOMEN-1), `data/states_v1.csv` sha256 09a1ad3fa4be440750750d688edbd410f8ea955960ac7bb9823ae91583271f2a
- Data: `DATA_SHA256SUMS_20261223.txt` sha256 3cd4a8fb3e3ec0a0b644a290ac9a6cc5c14feff3df490fbcf702c8ac2383f00e (TPU 88d11ace…, DTS 0db8ef94…, WER-index f5c09092…)
- Granskning före låsning: `granskning/F2_rodteam.md`, `granskning/A2_rodteam.md`. Alla deras kodvillkor är inarbetade.

## Princip
Som Q-FENOMEN-1: varje state prövas mot sitt eget fenomen, bara på aktivering. Inga krisfönster, inga börskurser, ingen avkastning. Dagliga states aggregeras upp; månads- och årsdata görs aldrig dagliga. UNKNOWN får ingen rank. States är inga köp- eller säljsignaler.

## Huvudrader (Holm över dessa tre)
| Id | State | Mått | Period |
|---|---|---|---|
| F3 | F score ≥ 50, DTS-dag | Tullinbetalningar (DTS), log(summa dag t+1 t.o.m. tredje PMS-dagen efter t) − log(samma fönster från samma kalenderläge 364 dagar tidigare). PMS-dag = månadens största insättning | 2006-10..2025-07 ungefär (slutar före kategoribytet 2025-11-10) |
| F4 | F score ≥ 50 | Daglig TPU (Caldara m.fl.), 7-dagarsmedel dag t−5..t+1, expanderande percentil (minst 365 d) | 2016-01-01..2026-11-20 |
| F5 | F score ≥ 50 någon dag i månaden | Månatlig TPU, log(TPU) − median av de 36 föregående månaderna, expanderande percentil (minst 120 mån), episodgap 31 d | 1970-01..2026-10 |

Placebo: cirkulär förskjutning (F3 steg 21 DTS-dagar, minst 252; F4 steg 30 d, minst 365; F5 steg 1 mån, minst 12).

## Känslighetsrader (ingen dom, ingen Holm)
F3_K: 63 DTS-dagar framåt mot samma fönster 252 DTS-dagar tidigare. F4_K: TPU-fönster t..t+6. F5_K: TPU-nivå i stället för lokal överraskning.

## Deskriptiv rad (ingen dom, ingen rank)
A-WER: andel WER-poster per år (utan rubrikposterna Outbreak news/Le point sur les épidémies/Health Emergencies Programme, utan hela nummer, index och poster med samma titel flera gånger samma år) vars titel matchar ett låst generiskt lexikon (se koden). 2003 jämförs inom 1990–2014 och märks **beroende** (A väcks av WHO:s SARS-listor); 2020 jämförs inom 2015–2025 och märks oberoende men samtidig. Variant med rubrikposterna redovisas separat som DON-dubblett.

## Låst domregel (oförändrad, episodräkningen rättad)
STÖDD: AUC ≥ 0,70 och Holm-p ≤ 0,05. EJ STÖDD: AUC < 0,60 eller Holm-p > 0,10. OAVGJORT: annars, och alltid vid färre än 5 episoder (fältet episoder räknas för varje rad).

## Tolkningsvillkor (före körning)
- F1 (Federal Register) och F3 drivs av samma proklamationer i olika led; de räknas inte som två oberoende bekräftelser.
- F4 och F5 är nyhetsbaserade (uppmärksamhet, inte handling), samma mekanism som EPUTRADE, och i stort sett samma korpus; de räknas inte som två bekräftelser och en STÖDD-dom där höjer inte F1/F3.
- F3 är nominell och konjunkturkänslig (2008–09, 2020 ligger bland inaktiva dagar). Framåtfönstren under 2018 överlappar, och 2019 jämförs mot 2018 års höjda nivå.
- F-listan skrevs med kunskap om historien (restcirkularitet). Lättnader och skärpningar efter april 2025 som listan saknar ligger bland inaktiva dagar: ett ärligt test av den frysta listan.
- Ingen vintage för TPU; DTS revideras inte. Historisk rekonstruktion, inte PIT-operativ signal.
- Tekniskt röktest före låsning: koden kördes en gång med utdata till /dev/null; bara slutkoden lästes.
