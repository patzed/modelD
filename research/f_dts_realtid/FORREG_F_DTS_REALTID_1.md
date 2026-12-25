# Förregistrering F_DTS realtid v1: tullinbetalningar som realtids-state för handel, med framåtprövning

- **Avsändare:** CLAUDE-CODE (modellsessionen)
- **Tidpunkt:** 2026-12-23 UTC
- **Uppdrag:** Patrik ("Ja, förregistrera realtidsvarianten"), uppföljning av Q-FENOMEN-2 (F3 STÖDD)
- **Status:** forskning. Ingen ändring i produktion eller i frysta modeller (SEL-CLAUDE-1 v1.1 är orörd). F_DTS är inget köp- eller säljsignal och prövas aldrig mot avkastning eller krisfönster. UNKNOWN får ingen rank.

## Hashar (låsta i git före första framåtkörning)
| Fil | sha256 |
|---|---|
| f_dts_realtid_v1.py (regeln) | 55632fe493becb54ec49604abb8dabadcbd18936c8f17fe3ce9cf567429a0296 |
| utvardera_v1.py (framåtprövning) | be298a8f9aca3083cdf253114a8ce184541bc85b41f9b2ef7935e92155ef9a31 |
| hamta_dts.py (hämtning, avbryter vid stillastående serie eller ändrade poster) | e384f45526c24ebbe0affe4f52cf4adc358d63ec7ac49c26976c50105664faa6 |
| fr_fetch.py (Federal Register, samma frågor som F1; sec232 borttagen) | 700c619b384c229fc5bcc58fe529ccf21dbc7c097c2b0d3738c3030cf7cf6158 |
| granskning_rodteam.md | 5ce7eab662d567591ccce46922204c4febe25b86d965c6b74f1714c5ed624a28 |
| f_dts_state_historik_insample.csv (regeln körd på 2005-10..2026-12, SEDD) | 60392a81c56e96dbceb3bd8fad20b644d963b5b33db2f47c156138e94e909319 |
| DTS-data dts_customs_daily.csv | 0db8ef94c1cb4b124d45ed56f95b0e240121fc1997b8312e99a7167be87eee73 |

## Regeln
- Per kalendermånad m: M = log(tullinsättningar m−2..m) − log(samma tre månader ett år tidigare). Hela månader ger exakt tre PMS-dagar (samlad månadsbetalning) på varje sida.
- **HIGH** om expanderande percentil av M ≥ 0,90 (minst 60 månaders historik) och M ≥ log(1,15); annars **NORMAL**.
- **UNKNOWN** om någon av de sex månaderna saknas, är ofullständig (summa av dagar avviker mer än 5 MUSD från sista MTD), har okänt kategorinamn eller korsar kategoribytet 2025-11-10.
- Regim A t.o.m. 2025-10, regim B från 2025-12 (bredare kategori); 2025-11 är blandmånad. Regim B jämförs mot regim A:s historik av tillväxttal.
- **Känt från:** första DTS-postdatum i månad m+1 plus en dag. Statet hålls som trappsteg till nästa månads känt-datum. Månadsvärden görs inte om till dagliga mätningar.
- Känslighetskolumn (ingen dom): HIGH kräver även ny högsta 3-månaderssumma i regimen.

## Framåtprövning
- Månader 2027-02..2029-12. Första giltiga värde i regim B är 2027-02, känt omkring 2027-03-02. Allt före är sett och räknas inte.
- Fenomenmått: antal Federal Register-dokument (presidentdokument om tulltaxan ∪ USTR Section 301) under m−5..m.
- AUC för HIGH- mot NORMAL-månader; cirkulär placebo på hela månadsaxeln, utvärderad på giltiga månader.
- Händelsenivå: för varje HIGH-start redovisas om minst ett FR-dokument finns i m−5..m ("k av K").
- **Fasta körningar:** 2028-03-15 mellanrapport (deskriptiv, ingen dom); 2030-03-15 slutprövning. Inga andra körningar räknas.
- **Domregel:** STÖDD om AUC ≥ 0,70 och placebo-p ≤ 0,05; EJ STÖDD om AUC < 0,60 eller p > 0,10; annars OAVGJORT. Alltid "OAVGJORT (låg styrka)" vid färre än 36 giltiga månader eller färre än 3 HIGH-episoder.

## Rödteamsgranskning före låsning (granskning_rodteam.md)
Regel: HÅLLER MED VILLKOR. PIT: HÅLLER. Utvärdering: FÄLLD i första utkastet (krav på 5 episoder gav OAVGJORT i decennier, placebo rullades på filtrerad serie, inga fasta körningsdatum). Samtliga kodvillkor är inarbetade ovan: explicit regimkarta, MTD-kontroll, tomt M vid UNKNOWN, känslighetskolumn mot baseffekter, hämtningskontroller, n ≥ 36 och ≥ 3 episoder, placebo på hela axeln, fasta datum, händelsenivå.

## Sett före låsning (in-sample, inte bevis)
Regeln på 2005-10..2026-12: 26 HIGH, 130 NORMAL, 99 UNKNOWN (uppvärmning till 2011, MTD-luckor 2010-08 och 2020-05, brottet 2025-11). HIGH-episoder: 2018-05..2019-10, 2021-08, 2025-04..2025-10. 2021-08 är en baseffekt efter corona, inte tullpolitik; känslighetskolumnen tar inte bort den. Mot F-listan: HIGH kom omkring tre månader efter F 2018-03 och samma månad som F 2025-04.

## Kända begränsningar
- **Låg styrka:** i historiken ger regeln tre HIGH-episoder på 15 år. Slutprövningen 2030 blir troligen OAVGJORT (låg styrka) om inte tullpolitiken rör sig mycket.
- **Återbetalningar syns inte:** raden gäller insättningar. Uttagsraden "DHS - Customs & Border Protection (CBP)" blandar återbetalningar med CBP:s utgifter och används inte. IEEPA-domar kan sänka intäkterna utan att statet ser varför.
- **Baseffekter:** en nedtryckt bas (till exempel våren 2026) kan ge HIGH 2027 utan ny politik.
- **Samma kausalkedja som F1 och F3:** framåtprövningen räknas inte som oberoende bekräftelse ihop med dem. FR-måttet är oriktat och räknar även lättnader.
- **Nominell serie,** känslig för konjunktur och import­volym.
- p90-historiken innehåller 2025 (p90 ≈ +36 %), så golvet +15 % binder i praktiken inte.
