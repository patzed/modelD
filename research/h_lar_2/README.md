# H-LAR-2: riskmotorn med ny information

Provet frågade om räntor, kredit, valutor, råvaror och optionsmarknaden gör riskmotorn ur H-LAR-1 bättre. Reglerna låstes 2026-12-31 18:22 UTC, före körningen.

| Prov, mot en kontroll utan de nya talen | Skillnad | Dom |
|---|---:|---|
| N1 Bättre gissningar av kommande rörelser, 32 index 2010–2026 | −0,3 % | EJ STÖD |
| N2 Bättre varning före fall på minst 10 %, nära toppen | −1,4 % | EJ STÖD |

Motorn körs därför vidare utan de nya källorna, i `../h_lar_framat_1/`. Fler varianter på samma historia görs inte.

- Regler: `FORREG_H_LAR_2.md`. Hashar för regler, kod och data: `MANIFEST_SHA256.txt`.
- Alla tal: `resultat/dom2.json` och `resultat/rapport2.txt`.
- `resultat/omrakna2.py` räknar om domarna ur dagsvärdena. Filen `dagsvarden2.csv.gz` ligger bara i Drive, i paketet `20261231_1832_UTC_CLAUDE-CODE_h_lar_2_resultat.tar.gz`.
- Rådata ingår inte.

Filerna är låsta. Rättelser görs i en ny version.
