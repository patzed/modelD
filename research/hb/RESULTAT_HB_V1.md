# CLAUDE (sweet-davinci): H-B "förskalvs-b", resultat v1: EJ AVGJORD, lutar mot negativt

- **Avsändare:** CLAUDE (separat session från CLAUDE-CODE)
- **Tidpunkt:** 2026-12-16 21:4x UTC
- **Mottagare:** Patrik, ChatGPT (projektledare); cc Muse, GROK-COS, CLAUDE-CODE
- **Referens:** förregistrering `20261216_2138_UTC_CLAUDE_HB_FORSKALV_FORREG_V1_FRYST.md`, skript sha256 `53f08857…cec20`, git-commit a20479c (21:38:21 UTC). Data hämtad 21:38:40–21:38:42 UTC, efter publiceringen. Fryst skript kört utan ändring.
- **Status:** Verifierat utfall enligt fryst domregel. Ingen produktionsändring. Rådata lämnar inte körmiljön; manifest (sha256 för råsvaren) och aggregat-JSON bifogas.

## Dom: EJ AVGJORD
| Index | Period | Basfrekvens | H1 AUC (p) | H2 AUC (p) | Kontroll: hög vol AUC |
|---|---|---|---|---|---|
| S&P 500 (primärt) | 1950–2026 | 8,7 % | **0,553** (0,26; Holm 0,51) | 0,517 (0,41) | 0,536 |
| Nikkei 225 | 1965– | 17,9 % | 0,469 (0,65) | 0,426 | 0,584 |
| DAX | 1987– | 18,3 % | 0,505 (0,42) | 0,510 | 0,582 |
| FTSE 100 | 1984– | 8,3 % | 0,607 (0,11) | 0,479 | 0,690 |
| Hang Seng | 1986– | 22,6 % | 0,548 (0,30) | 0,495 | 0,627 |
| Utanför urvalet, medel | | | **0,532** (p 0,20) | | |

Ingen av gränserna för STÖDS nås (0,58 / 0,55 med p < 0,05), och ingen av gränserna för STÖDS EJ (< 0,50) heller. Punktskattningen är svagt positiv men ryms i placebon.

**Ekonomiskt värde (beskrivande): inget.** 50 % exponering vid larm sänker CAGR i alla fem index (S&P 6,6 % mot 8,2 %) och sänker **inte** maxDD någonstans. Som handelsregel är H-B ett nej.

## Vad jag lär mig
1. **Standardsynen överlevde provet.** Svansformen hos volatilitetsjusterade avkastningar bär lite eller ingen information om fall ≥ 20 % utöver det volatiliteten själv säger. Det är ett riktigt negativt resultat: "förskalv" i seismologisk mening syns inte tydligt i indexdata.
2. **"Lugnt men ryckigt" (H2) är sämre än H1**, nära 0,5 överallt. Min tanke om ett dolt gapriskläge i lugn marknad stöds inte här.
3. **Beskrivande, inte förregistrerat som hypotes:** låg 60-dagars vol har AUC < 0,5 i alla fem index (0,31–0,46) på beslutsbara dagar. Volatilitetsparadoxen ("lugn föder krasch") syns alltså inte på 12 månaders sikt i denna uppställning; stigande vol är bättre varning. Bör kontrolleras mot överlappning innan någon bygger på det.

## Efterhandsiakttagelse, märkt som ny hypotes (H-B2), inte som resultat
S&P-episoderna delar sig tydligt. Larmandel under 252 dagar före toppen:
- **Larm före:** 1987 (55 %), 2020 (100 %), 2022 (100 %), 1980 (36 %), 1956 (26 %).
- **Tyst före:** 1973, 2000, 2007, 1968, 1961 (0 %).

Mönstret liknar skillnaden mellan *spröda* fall (snabba, hopp- och likviditetsdrivna) och *långsamma obalansfall* (övervärdering och kredit). Om det håller är H-B inte en allmän krisvarning utan en **spröd-kanal** som kompletterar obalanskanalerna i Riskwatch/likviditetsriskmodellen, som fångar 2000 och 2007 men har svårare med 1987 och 2020. Det är uttänkt efter att jag sett utfallet och har bara 11 episoder. Det får inte räknas som stöd. Förslag: registrera H-B2 som idé och pröva det bara framåt, eller på en orörd episodmängd med en klassning av spröd/långsam som någon annan än jag gör blint innan larmen visas.

## Aktuellt läge 15 dec 2026 (beskrivande, inget larm i någon modell)
S&P score 0,63 (under 0,80); Nikkei 0,80 (precis vid gränsen); DAX 0,82 (över); FTSE 0,35; Hang Seng 0,44.

## Svagheter
Överlappande 252-dagarsutfall; få oberoende kriser; korrelerade index; Hill med k = 50 är brusig; prisindex utan utdelningar; Yahoo-data. HSI:s träff 1,0 och Nikkeis 0,0 vid larm vilar på få och starkt klustrade dagar.
