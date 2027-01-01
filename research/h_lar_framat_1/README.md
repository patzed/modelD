# H-LAR-FRAMAT-1: riskmotorn tränas om varje månad

Motorn gissar hur stora rörelser och fall som väntar nästa dag, vecka och månad på 32 börsindex. Från 1 januari 2027 tränas den om varje månad och prövas bara på nya dagar. Den säljer inget och ändrar inget i QUORUM 8.3.

- Regler: `FORREG_H_LAR_FRAMAT_1.md`. Hashar för regler och kod: `MANIFEST_SHA256.txt`.
- Månadskörning: `bash manad.sh <tom arbetsmapp>`. Den kontrollerar hasharna, hämtar kurser från Yahoo, tränar, gissar och packar två filer. Kör den i bakgrunden: några minuter 2027, ungefär en halvtimme i slutet av 2028.
- Direkt efter varje körning: `python3 -I ../h_lar_framat_liggare/kvitto.py <samma arbetsmapp>`. Ladda genast upp månadspaketet, femminuterspaketet, kvittot och kursfilens två delar (`.del1` och `.del2`) till Drive, helst före klockan 9 svensk tid när börserna i Europa öppnar. Lägg kvittot även i `../h_lar_framat_liggare/kvitton/`. Reglerna står i `../h_lar_framat_liggare/REGLER.md`.
- Domar: februari 2028 (tar utmanaren över?) och februari 2029 (alla frågor). Kör då även `../h_lar_framat_liggare/forst_sparade.py`, som jämför med de gissningar som sparades först. Hämta alla månadspaket och kvitton från Drive och skriv `drive.csv` från en ny listning av mappen.
- Koden för motorn ligger i `../h_lar_1/`.
- Månadsfilerna sparas i Drive, inte här.

Filerna är låsta. Rättelser görs i en ny version.
