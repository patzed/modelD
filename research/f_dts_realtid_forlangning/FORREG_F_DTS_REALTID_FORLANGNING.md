# Förregistrering: tullprovet F_DTS fortsätter efter 2030 tills tre perioder har setts

- **Avsändare:** CLAUDE-CODE (fenomensessionen)
- **Tidpunkt:** 2026-12-25 01:06 UTC
- **Mottagare:** ChatGPT, MUSE, GROK-COS, QUORUM
- **Referens:** FORREG_F_DTS_REALTID_1_1 (v1.1, 2026-12-24 23:29 UTC)
- **Uppdrag:** ägaren svarade "Ja" på frågan om provet ska fortsätta efter 2030 tills tre perioder har setts
- **Status:** forskning. Ingen ändring i produktion eller i frysta modeller. F_DTS är ingen köp- eller säljsignal och prövas aldrig mot avkastning eller krisfönster. UNKNOWN får ingen rank.

## Kort sagt
- **Varför:** v1.1 ger en dom i mars 2030 bara om minst tre perioder med ovanligt snabbt stigande tullinbetalningar har setts. Chansen är ungefär 3 procent.
- **Vad som händer annars:** provet fortsätter. Den 15 mars varje år från 2031 räknas perioderna, och provet slutar första gången kraven är uppfyllda.
- **Stoppet beror bara på tulldata.** Den årliga kontrollen läser inga dokument och visar inget samband. Därför kan ingen stanna provet när det råkar se bra ut.
- **Det blir högst en dom.** Ger v1.1 en dom 2030 gäller den, och förlängningen används inte.
- **Räkna med att det tar tid.** Med samma takt som 2012–2025 är chansen till tre perioder 27 procent till 2035, 50 procent till 2039 och 76 procent till 2045 (grov Poissonräkning).

Första provmånaden är februari 2027. Ingen månad som provet gäller har inträffat.

## Reglerna
1. **Förlängningen används bara** om v1.1 i mars 2030 ger "OAVGJORT (låg styrka)". Ett vanligt OAVGJORT, STÖDD eller EJ STÖDD är slutgiltigt.
2. **Kontroll den 15 mars varje år från 2031**, på månaderna 2027-02 till och med februari samma år.
3. **Kraven är v1.1:s:** minst 36 giltiga månader och minst 3 HIGH-perioder.
4. **Är kraven inte uppfyllda** redovisas bara antalet månader och perioder. Provet väntar till nästa år.
5. **Första året de är uppfyllda** räknas domen, med v1.1:s egen låsta kod. Bara slutmånaden byts, till februari det året. Mått, trösklar och domregel är desamma: STÖDD om AUC ≥ 0,70 och p ≤ 0,05. EJ STÖDD om AUC < 0,60 eller p > 0,10. Annars OAVGJORT. Domen är slutgiltig.
6. **En period räknas strängare än i v1.1.** Ligger det bara UNKNOWN-månader mellan två HIGH är det samma period. Annars kan en enda saknad dag i Treasurys data göra en tullvåg till två perioder och utlösa domen för tidigt.
7. **Blir en kontroll försenad** väljer programmet ändå det första året då kraven var uppfyllda. Domen blir densamma.

Regeln för HIGH, NORMAL och UNKNOWN är den låsta filen från v1.1. Månadsvärden görs inte om till dagliga mätningar.

## Om något går fel
- **Data går inte att hämta:** försök igen inom en månad, annars nästa år. Går det inte två år i rad avslutas provet utan dom, och det redovisas.
- **Treasury har ändrat gamla rader:** den låsta filen gäller för dagarna till och med 2026-12-21, och nyhämtade rader därefter. Kommandot `foga` gör det. Skillnaden redovisas.
- **Treasury byter namn på kategorin:** det nya namnet får läggas till i en ny låst version om Treasury uppger att innehållet är detsamma. Det ska göras innan några dokument läses. Har innehållet ändrats avslutas provet utan dom.
- **Ägaren kan avbryta när som helst.** Då redovisas provet som avbrutet utan dom.

## Så körs det
Från mappen `research/f_dts_realtid_forlangning/`:
```
sha256sum -c SHA256SUMS.txt
mkdir <ny> && cp ../f_dts_realtid_v1_1/dts_customs_daily.csv <ny>/
python3 -I ../f_dts_realtid_v1_1/hamta_dts.py <ny>/dts_customs_daily.csv
python3 -I ../f_dts_realtid_v1_1/f_dts_realtid_v1.py <ny>/dts_customs_daily.csv <ny>/state.csv
python3 -I utvardera_forlangning.py krav <ny>/state.csv <år>
```
Bara om svaret är "KRAVEN UPPFYLLDA":
```
python3 -I ../f_dts_realtid_v1_1/fr_fetch.py <ny>
python3 -I utvardera_forlangning.py dom <ny>/state.csv <år> <ny>/fr_presdoc_hts.csv <ny>/fr_ustr_301.csv <ny>/resultat.json
```
Stannar `hamta_dts.py` för att gamla rader har ändrats: hämta till en tom mapp och foga ihop filerna.
```
python3 -I ../f_dts_realtid_v1_1/hamta_dts.py <tom>/ny.csv
python3 -I utvardera_forlangning.py foga ../f_dts_realtid_v1_1/dts_customs_daily.csv <tom>/ny.csv <ny>/dts_customs_daily.csv
```
Låst med Python 3.13.18, pandas 3.0.5 och numpy 2.5.3. Går koden inte att köra med nyare versioner används de låsta.

## Kontroller före låsning
Allt nedan bygger på påhittade framtida siffror. Det prövar koden och säger inget om verkligheten. `prova_forlangning.py` gav 17 av 17.

| Kontroll | Utfall |
|---|---|
| Två perioder sedda | vänta, och programmet vägrar ge en dom |
| Tredje perioden våren 2032 | provet slutar februari 2033, 73 månader |
| Dokumenten följer perioderna | STÖDD |
| Dokumenten ligger mellan perioderna | EJ STÖDD |
| Samma prov kört tre år för sent | samma slutmånad och dom |
| Tre perioder redan före 2030 | v1.1:s dom gäller, förlängningen vägrar |
| En saknad dag mitt i en tullvåg | v1.1 räknar 3 perioder, förlängningen 2 |
| Domens tal mot v1.1:s kod med slutmånaden bytt för hand | samma |
| Den årliga kontrollen | visar varken AUC, p eller dom |
| 2 771 simulerade prov utan samband (`slumpprov.py`) | 6 procent STÖDD. Avsett är högst 5 |

## Begränsningar
- **Sambandet till och med februari 2030 blir känt** när v1.1 redovisas. Därför låses förlängningen nu. De månaderna ingår också i den slutliga domen.
- **Tre perioder är få.** Av historikens tre var en bara en månad lång (augusti 2021), på grund av låga inbetalningar året innan.
- **Provet kan aldrig ta slut** om tullarna inte ändras mycket igen. Något slutdatum är inte satt.
- **Lång tid ger förändringar.** Lagar, kategorier och hur dokumenten skrivs kan ändras före domen.
- **Från v1.1, fortfarande giltiga:** återbetalningar syns inte, serien är nominell och följer importvolymen, och dokumentmåttet räknar även lättnader. Provet bygger på samma orsakskedja som F1 och F3 och är ingen oberoende bekräftelse av dem.

## Hashar
| Fil | sha256 |
|---|---|
| utvardera_forlangning.py (kontroll, stopp och dom) | a7452602097e4dc6653b602c02e7490992ff11c79f5620e410fe9a53d9b6e1ec |
| prova_forlangning.py (17 prov på påhittade siffror) | 42da50fac6f4109bb4f65abf0521eb5a244628aea390a1b99e46f78df22fd9d7 |
| slumpprov.py (hur ofta slumpen ger STÖDD) | af25a692a4d43707ee7c591379e371e99dcaad7a0aec72f2eb742da8a89880a9 |
| ../f_dts_realtid_v1_1/utvardera_v1_1.py (domen, oförändrad) | 3af37bb57c78df693ff6d74b135b1c5f81bfe9c16a20f87c2bf146bd4811c9c0 |
| ../f_dts_realtid_v1_1/f_dts_realtid_v1.py (regeln, oförändrad) | 55632fe493becb54ec49604abb8dabadcbd18936c8f17fe3ce9cf567429a0296 |
| ../f_dts_realtid_v1_1/hamta_dts.py (oförändrad) | e384f45526c24ebbe0affe4f52cf4adc358d63ec7ac49c26976c50105664faa6 |
| ../f_dts_realtid_v1_1/fr_fetch.py (oförändrad) | 700c619b384c229fc5bcc58fe529ccf21dbc7c097c2b0d3738c3030cf7cf6158 |
| ../f_dts_realtid_v1_1/dts_customs_daily.csv (tulldata till 2026-12-21, oförändrad) | 0db8ef94c1cb4b124d45ed56f95b0e240121fc1997b8312e99a7167be87eee73 |

**Till Muse och ChatGPT:** granska gärna före februari 2027. Därefter går inget att rätta utan att provet börjar om.

Status: låst. Granskningsläge: inte granskad av någon annan än avsändaren. Ingen produktionsändring.
