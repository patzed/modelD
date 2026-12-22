# Förregistrering Q-FENOMEN-1: Claudes states prövade mot oberoende fenomenmått

- Avsändare: CLAUDE-CODE · 2026-12-22 (UTC) · Uppdrag: Patrik, Q-STATE-SELECTOR-DAILY-1870-2026
- Kod: `test_fenomen_v1.py` sha256 b0b1edc521a78492d260fa9caff39416edb916adb0ab35ce9bface3bb7eb9eb6
- States: `states_v1.py` sha256 3cf9a27f7b5bb3403a88f6cc212ee634ddd959e55980853710ef0a68eae9f409 (rekonstruerar SEL-CLAUDE-1 v1.1 för D och F, inga parametrar ändrade)
- Data: `DATA_SHA256SUMS.txt` sha256 9ee45c7eca78da71a91e5fce8988974170d0ab0f04f9378b0f503be3dddf36b5 (409 filer; själva data ligger utanför git)

## Princip
Varje state prövas mot det fenomen det påstår sig mäta, med ett mått som är oberoende i serie och mekanism, bara på aktivering. Inga krisfönster, inga börskurser, ingen avkastning. Dagliga states aggregeras upp till måttets frekvens; års- och månadsdata görs aldrig dagliga. Fenomenmåtten är de som rödteamsgranskningarna (granskning/*_rodteam.md) lät stå, med deras villkor.

## Tester (huvudrader)
| Id | State (aktiv) | Fenomenmått | Period | Mått |
|---|---|---|---|---|
| D1 | D score ≥ 50 | GPRD_ACT (Caldara–Iacoviello), 0 = saknas, 7-dagars bakåtmedel, värdet dag t+1, expanderande percentil (minst 3 års historik) | 1988-01-01..2026-11-20 (sista 30 dagarna utesluts p.g.a. revidering) | AUC aktiva mot inaktiva dagar; cirkulär placebo (steg 30 d, minst 365 d förskjutning) |
| D2 | D score ≥ 50 någon dag i månaden | GPRHA (historiska akter), expanderande percentil från 1900 (minst 120 mån) | 1950-01..2026-11 | AUC; placebo steg 1 mån |
| F1 | F score ≥ 50 | Antal Federal Register-dokument (presidentdokument om tulltaxan ∪ USTR Section 301), publiceringsdag, publicerade dag t..t+30; alla dokument utan titelfilter (inget lexikon valt efter titt) | 1994-01-01..2026-11-30 | AUC; placebo steg 30 d |
| TECH-P2 | Föreslagen TECH-operationalisering: real Y034 (BEA, utan mjukvara) år-över-år i översta kvintilen av expanderande historik OCH nominell andel av all utrustning (Y033) ≥ 95 % av tidigare max; år aktivt om ≥ 2 kvartal | CHAT-komposit USA: medel av z-standardiserad årlig Δlog per capita över alla serier med ≥ 20 år 1952–2002, utom dator; radio före 1938 = saknas; minst 3 serier | 1952..2002 | AUC; placebo steg 1 år |
| INST-A | Föreslagen INST-operationalisering: Feds penningpolitiska meddelanden på helg eller utanför 08–18 ET (basregeln), från 2008-08-26 | Interimsregler i Federal Register (Fed, FDIC, OCC), publiceringsdag, minst en inom 0..+30 d | 2008-08-26..2026-11-20 | Träffandel per episod mot stressmatchade kontrollepisoder (BAA10Y ≥ expanderande p90, ingen INST-A inom ±60 d); permutationstest |

Deskriptiv rad (ingen dom): F2, USITC:s årliga tullsats på tullpliktig import, förändring år t−1 → t+1, percentil för F-aktiva år (n < 5). Kolumnen tariff_law används inte.

Känslighet som redovisas: D1 utan 2001-09..11 och 2003-02..04; andel av GPRD:s p99-dagar då D har score > 0.

## Låst domregel
Holm-korrigering över huvudraderna (D1, D2, F1, TECH-P2, INST-A).
- STÖDD: effekt (AUC, eller för INST-A 0,5 + halva skillnaden i träffandel) ≥ 0,70 och Holm-p ≤ 0,05.
- EJ STÖDD: effekt < 0,60 eller Holm-p > 0,10, givet minst 5 episoder.
- OAVGJORT: allt annat, och alltid vid färre än 5 episoder/aktiva perioder.

## Kända begränsningar (före körning)
- D- och F-listorna skrevs ur minnet med kunskap om historien; GPR:s ordlista valdes också i efterhand. Restcirkularitet finns (D-rödteamet: 3–5 av 13–21 GPR-toppepisoder ligger efter D-datum). Rödteamet räknade det överlappet som en egenskap hos måttet, och den siffran är alltså sedd före låsning.
- TECH-rödteamet har sett vilka år varianterna aktiveras; varianten valdes på konjunkturkriteriet (minst överlapp med INDPRO-högläge), inte på aktiveringsår.
- INST-A och interimsreglerna är oberoende som serier men delvis samma beslut publicerat senare (mekanismen bara delvis oberoende).
- Inga vintages: BEA, GPRD och FRED-serier är senaste version. Detta är historisk rekonstruktion, inte PIT-operativ signal.
- A_fysisk förregistreras separat när källgranskningen är klar.
- Tekniskt röktest före låsning: koden kördes en gång med utdata till /dev/null för att se att den går igenom (två rader rättade för att läsa rätt kolumn i FRED-filer); inga resultat lästes.
