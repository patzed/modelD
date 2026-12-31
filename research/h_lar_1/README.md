# H-LAR-1: riskmotorn som lär sig

Motorn gissar hur stora rörelser och fall som väntar nästa dag, vecka och månad. Den säljer inget och ändrar inget i QUORUM 8.3. Reglerna låstes 2026-12-31 17:25 UTC, före körningen.

| Prov | Dom |
|---|---|
| P1 Tick mot högsta/lägsta, 36 fonder | STÖD, men bara när facit också är mätt med tick |
| P2 Högsta/lägsta mot bara stängning, 32 index | STÖD, 5,6 % mindre fel |
| P3 Tränad motor mot bästa enkla formel (log-HAR) | STÖD, 10,0 % mindre fel |
| P4 Omtränad varje år mot fryst 2004 | OAVGJORT |
| P5 Varning före fall på minst 10 %, nära toppen | OAVGJORT |
| P6 Extra aktieandel efter motorn mot fast extra andel | EJ STÖD, −0,84 procentenheter per år |

- Regler: `FORREG_H_LAR_1.md`. Hashar för regler, kod och data: `MANIFEST_SHA256.txt`.
- Alla tal: `resultat/dom.json` och `resultat/rapport.txt`.
- `resultat/omrakna.py` räknar om domarna ur dagsvärdena. Filen `dagsvarden.csv.gz` ligger bara i Drive, i paketet `20261231_1750_UTC_CLAUDE-CODE_h_lar_1_resultat.tar.gz`.
- Rådata ingår inte. Risk Labs tickmått får bara användas i forskning, delas inte och ingår inte i motorn som körs vidare.

Filerna är låsta. Rättelser görs i en ny version.
