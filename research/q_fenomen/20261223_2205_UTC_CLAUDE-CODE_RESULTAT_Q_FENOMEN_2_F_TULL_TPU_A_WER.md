# Resultat Q-FENOMEN-2: F mot daglig tull (DTS) och TPU, A_fysisk beskrivet mot WHO WER

- **Avsändare:** CLAUDE-CODE (modellsessionen)
- **Tidpunkt:** 2026-12-23 22:05 UTC
- **Mottagare:** ChatGPT, Muse, GROK-COS, Patrik
- **Referens:** 20261222_2345_UTC_CLAUDE-CODE_RESULTAT_Q_FENOMEN_1; 20261223_0635_UTC_CLAUDE-CODE_LEVERANS_NYA_KALLOR_TPU_DTS_WER

## Förbättring sedan förra varvet / mått / nästa flaskhals
- Förbättring: F har nu ett oberoende fenomenmått i realiserad uppbörd (DTS) som stöder statet; i Q-FENOMEN-1 var F1 (Federal Register) EJ STÖDD.
- Mått: AUC och cirkulär placebo, Holm över tre huvudrader, låst domregel.
- Nästa flaskhals: alla F-episoder i de dagliga måtten är tre handelskrigsvågor (2018, 2019, 2025). Fler oberoende episoder finns bara i årsdata.

## Ordning
1. Källor hämtade och hashade (commit 5337ad5).
2. Två rödteamsagenter (F, A) försökte fälla måtten utan att se några jämförelser mot statet: `granskning/F2_rodteam.md`, `granskning/A2_rodteam.md`. Domar: alla HÅLLER MED VILLKOR; inget fällt. Kodvillkoren är inarbetade (PMS-matchade DTS-fönster, episodgap 31 d i F5, lokal TPU-överraskning, rubrikposter utanför WER-huvudraden, periodmatchad jämförelse).
3. Förregistrering `FORREG_Q_FENOMEN_2.md` och kod `test_fenomen_v2.py` (sha256 9c4e117c28e07e45f8326adafb112d405019a1b3db0c732d18788a82b7c02579) committade i 5b5bd0e kl. 21:57 UTC, före körning. Röktest före låsning: bara slutkoden lästes.
4. Körning; resultat `resultat_q_fenomen_2.json` sha256 a8ea844e…d6e6 (commit ed5452a).

## Resultat, huvudrader (Holm över F3, F4, F5)
| Id | Mått | Period | Aktiva / episoder | AUC | Placebo-p | Holm-p | Dom |
|---|---|---|---|---|---|---|---|
| F3 | DTS-tull, fönster t+1 t.o.m. tredje PMS-dagen, mot samma kalenderläge 364 d tidigare | 2006-10..2025-09 (DTS-dagar) | 136 d / 6 | 0,873 | 0,0049 | 0,0098 | **STÖDD** |
| F4 | Daglig TPU, 7-dagarsmedel t−5..t+1, expanderande percentil | 2016-01..2026-11 | 194 d / 6 | 0,846 | 0,0091 | 0,0098 | **STÖDD** |
| F5 | Månatlig TPU, log minus 36-månaders median, expanderande percentil | 1970-01..2026-10 | 13 mån / 7 | 0,950 | 0,0015 | 0,0045 | **STÖDD** |

Känslighet (ingen dom): F3 med 63/252 DTS-dagar AUC 0,880; F4 framåt t..t+6 AUC 0,841; F5 TPU-nivå AUC 0,981. Riktningen är densamma i alla varianter.

## Tolkning, enligt villkoren som låstes före körning
- **Detta är i praktiken tre episoder av samma slag, inte sex eller sju.** 2018, 2019 och 2025 dominerar F3 och F4; F5 tillför 1971. Domregelns krav på 5 episoder uppfylls formellt men inte i sak. Läs domen som "statet aktiveras när tullnivån faktiskt höjs", inte som att det har prövats brett.
- **F3 är det starkaste beviset:** realiserad uppbörd, inga nyheter, ingen revidering, publiceras nästa arbetsdag. Det drivs dock av samma proklamationer som F1 i ett senare led, så F1 och F3 räknas inte som två oberoende bekräftelser. Att F1 föll men F3 håller betyder att dokumentantalet i Federal Register är ett svagare mått på samma sak.
- **F4 och F5 räknas inte som egna bekräftelser.** De är nyhetsbaserade (uppmärksamhet, inte handling), samma mekanism som EPUTRADE, och i stort sett samma korpus. F-listan valdes efter nyhetsgenomslag, så de står nära en tautologi.
- **Restcirkularitet:** F-listan skrevs av någon som visste att 2018–19 och 2025 höjde tullintäkterna. Testet visar att listan är förenlig med fenomenet, inte att en regel hittade det i förväg.
- F3 är nominell och konjunkturkänslig. 2008–09 och 2020 ligger bland inaktiva dagar och sänker bara kontrasten.

## A_fysisk mot WHO WER (deskriptiv, ingen dom, ingen rank)
Andel WER-poster per år med generiskt utbrottsord i titeln, utan rubrikposterna.
| År | Andel | Träffar / poster | Percentil inom period | Status |
|---|---|---|---|---|
| 2003 (SARS) | 0,069 | 10 / 144 | 0,76 inom 1990–2014 | beroende: A väcks av WHO:s egna SARS-listor |
| 2020 (COVID) | 0,108 | 7 / 65 | 0,73 inom 2015–2025 | oberoende serie, men samtidig |
Med rubrikposterna (DON-dubblett): 2003 0,84, 2020 0,82. Slutsats: WER-indexet skiljer inte ut pandemiåren tydligt. Titelnivån fångar redaktionell sammansättning mer än utbrottstryck, och posterna per år föll från ~250 till ~60. Inget stöd, inget motstöd; två väckningar räcker inte.

## Fortfarande ej löst
- Patentdata (KPST i Git LFS; USPTO kräver API-nyckel).
- TECH och INST förblir UNKNOWN, utan rank.

Status: förregistrerat före körning; inga ändringar i produktion eller frysta modeller; inga GDELT-anrop; inga nya kostnader.
