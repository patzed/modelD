# Rödteam F2: F prövat mot DTS-tull (F3) och TPU (F4 dag, F5 månad), utkastet `test_fenomen_v2.py`

CLAUDE-CODE (rödteam-underagent), 2026-12-23. **Inga F-mot-mått-jämförelser är gjorda:** ingen AUC, inga medelvärden under aktiva perioder, inga grafer, och `test_fenomen_v2.py` har inte körts. Granskat: filhashar (DTS 0db8ef94…, TPU 88d11ace… stämmer med NYA_KALLOR), datastruktur, koden, och F:s episodräkning ur `states_v1.csv` (den räknas bara på statet). Förkontroll: `test_fenomen_v2.py` är ospårad och `FORREG_Q_FENOMEN_2.md` finns inte ännu. Båda ska committas före körning.

## F3 – DTS tullinbetalningar, log(Σ t+1..t+63) − log(samma fönster 252 hd tidigare). Dom: **HÅLLER MED VILLKOR (kodändring krävs)**
- **Koden gör det den säger:** `rolling(63).sum().shift(-63)` ger rad i+1..i+63. `shift(252)` ger rad i−251..i−189, alltså ingen överlappning med framåtfönstret. Både rullning och skift räknar rader (DTS-dagar), inte kalenderdagar. Snittet 2025-11-07 görs före rullningen, så inget fönster når in i den breddade kategorin. Inga dubbletter eller luckor: dagsavstånden är 1–4 dagar.
- **Strukturbrott 1, periodic monthly statement (PMS), allvarligast:** Månadens största insättning faller på DTS-dag 16 i 243 av 255 månader. Den dagens andel av månadsuppbörden steg från 0,15 (2005) till 0,56 (2018) och 0,61–0,68 (2019–25). Ett fönster på 63 dagar innehåller 2, 3 eller 4 PMS-dagar. I 6,7 % av dagarna (319 av 4735) har framåt- och basfönstret **olika antal** PMS-dagar. Det ger ett hopp på cirka ±0,3–0,5 i log som bara beror på kalendern, och störningen har blivit större med tiden. Fördröjningen på 252 hd motsvarar dessutom 361–370 kalenderdagar.
- **Brott 2–3 fälls inte:** Namnbytet 2020-05-08 → 05-11 är samma rad, eftersom MTD löper vidare (576 → 672). Kontobytet FRA → TGA 2021-10-01 sammanfaller med budgetårets start och ger inget nivåsprång. MTD-avvikelserna är ±3 MUSD, utom maj 2020 (−114). Det finns två negativa dagar, 2020-03-24/25: insättningarna är alltså netto efter vissa justeringar. Coronaårets anstånd med tullbetalning (2020) stör basfönstren 2020–21, men inte F:s aktiva dagar.
- **IEEPA, återbetalningar och domstolsprocesser:** Allt detta faller efter snittet 2025-11-07. Domstolsbesluten 2025 stoppade ingen uppbörd inom F:s fönster (overifierat i detalj). Episoden 2025 (04-03..04-08, 6 dagar) ger fönster som slutar i juli 2025.
- **PIT och revideringar:** DTS publiceras nästa arbetsdag och revideras inte. Måttet ligger per konstruktion efter t, vilket är avsikten. Inget läckage från börsen.
- **Cirkularitet och dubbelräkning:** Måttet är realiserad uppbörd, inga nyheter, så det dubbelräknar inte mot EPUTRADE eller TPU. Det drivs av **samma proklamationer** som F1, fast i ett senare led (beslut → uppbörd). F1 och F3 får inte räknas som två oberoende bekräftelser av samma episod. Restcirkularitet: F-listan skrevs av någon som visste att 2018–19 och 2025 faktiskt höjde uppbörden. Nominell serie: konjunkturen (2008–09, 2020) ligger i de inaktiva dagarna. Det ska skrivas in i förregistreringen som tolkningsbegränsning.
- **Effektiva episoder:** Sex enligt regeln, men framåtfönstren 2018-03, -06 och -09 överlappar, och basfönstren för 2019 ligger i 2018 års redan höjda nivå. Det ska redovisas.
- **Kodändring (huvudvariant):** Låt båda fönstren innehålla exakt tre PMS-dagar, och lägg basen på samma kalenderläge året före:
```python
pms = v.groupby(v.index.to_period("M")).transform(lambda s: s.index == s.idxmax()).astype(bool).values  # PMS-dag = månadens största insättning
pi = np.flatnonzero(pms); vals = v.values
def win(i):                       # summa DTS-dag i+1 .. tredje PMS-dagen efter i
    k = np.searchsorted(pi, i, side="right") + 2
    return vals[i+1:pi[k]+1].sum() if k < len(pi) else np.nan
j = np.searchsorted(v.index.values, (v.index - pd.Timedelta(days=364)).values, side="right") - 1
fwd = np.array([win(i) for i in range(len(v))]); lag = np.array([win(k) if k >= 0 else np.nan for k in j])
x3 = pd.Series(np.log(np.where(fwd > 0, fwd, np.nan)) - np.log(np.where(lag > 0, lag, np.nan)), index=v.index).dropna()
```
  Den nuvarande 63/252-varianten får ligga kvar som förregistrerad känslighetsrad. Byt ordet "handelsdagar" mot "DTS-dagar (federala arbetsdagar)" i utdata, eftersom Columbus Day och Veterans Day saknas i DTS men är börsdagar.

## F4 – TPU daglig (TPUD_index), MA7, värdet dag t+1, expanderande percentil (minst 365 dagar), 2016-01-01..2026-11-20. Dom: **HÅLLER MED VILLKOR**
- **Koden:** Filen har inga luckor eller dubbletter (2015-01-01..2026-12-21, 202 nolldagar), så `asfreq("D")` ändrar inget. `shift(-1)` har rätt riktning (som D1). Observera att värdet dag t täcker dagarna t−5..t+1, alltså delvis före händelsen. Det ska anges, och en framåtvariant (`rolling(7).mean().shift(-6)`, dagarna t..t+6) kan förregistreras som känslighet. Placebo: cirka 108 skift, minsta p ≈ 0,009, så Holm kan nå 0,05.
- **Källan:** Daglig serie finns bara från **2015** (kallor/F.md sa felaktigt 1985). F4 täcker alltså bara 2018–19 och 2025: 6 episoder, varav 2025 har 6 dagar. Ingen vintage. Det dagliga artikelantalet föll från 770 till 450 per dag (2015–2025), vilket betyder att korpusen ändrats. Uteslutningen av de sista 30 dagarna är rimlig.
- **Cirkularitet:** Nyhetsbaserat. Termerna är "tariff*" OCH osäkerhetsord, och indexet konstruerades 2019 med 2018 års handelskrig som motiverande fall. F-listan valdes ur minnet efter nyhetsgenomslag. Måttet prövar därför uppmärksamhet, inte handling. Det står nära en tautologi, enligt samma bedömning som F7.
- **Dubbelräkning:** Samma mekanism som EPUTRADE, så de får inte räknas ihop (F7-villkor 3). Ingen dubbelräkning mot F1 eller F3 i serien.
- **Villkor:** En STÖDD-dom för F4 får inte höja F1 eller F3 till "bekräftad". Det ska förregistreras att avspänningsdagar och skärpningar efter april 2025 som F-listan saknar ligger bland de inaktiva dagarna. Det är ett ärligt test av den frysta listan, inget fel.

## F5 – TPU månad från 1960, expanderande percentil (minst 120 mån), 1970-01..2026-11. Dom: **HÅLLER MED VILLKOR (två kodändringar krävs)**
- **Fel 1, episodregeln avgör domen i förväg:** `episodes(..., 62)` på månadsstarter slår ihop månader som bara har en månads lucka emellan. Räknat enbart ur statet blir F:s aktiva månader 1970+ då **4 episoder**: 1971, 2018 (03-04 + 06-07 + 09-10 slås ihop), 2019 (05-06 + 08-09) och 2025. Domen blir alltid "OAVGJORT (färre än 5)". Med gapet 31 blir det 7 episoder, vilket stämmer med den dagliga regeln. **Ändra `62` till `31`.**
- **Fel 2, nivåtrend och regim:** TPU:s median ligger på cirka 20–40 för 1960–2014, cirka 60–70 för 2015–24 och 361 för 2025. Expanderande percentil ger därför nya toppar mekaniskt höga värden. 11 av F:s 13 aktiva månader efter 1970 ligger i perioden 2018+, så ett cirkulärt placebo flyttar dem in i lugnare decennier. Då blir p liten även utan träff i tid. Gör måttet lokalt:
```python
lm = np.log(tm.where(tm > 0)); base = lm.shift(1).rolling(36, min_periods=24).median()
tmp = exp_pct(lm - base, 120)        # överraskning mot de 36 föregående månaderna
```
  Behåll nivåvarianten som känslighet.
- **Övrigt:** Månaden räknas som aktiv om F har score ≥ 50 någon dag. Augusti 1971 och april 2025 innehåller dagar före händelsen, vilket ska anges. Avsluta gärna 2026-10, så att den senaste reviderbara månaden inte ingår. F5 tillför bara **1971** utöver F4: samma termer och, att döma av artikelantalen, samma korpus (den dagliga artikelbasen, cirka 15 000/mån, motsvarar N7 på 2020-talet). F4 och F5 är alltså inte två bekräftelser. Holm gäller under godtyckligt beroende, men tolkningen ska säga detta. Samma EPUTRADE-regel som för F4.

## Sammanfattning
| Mått | Dom | Måste ändras före låsning |
|---|---|---|
| F3 DTS | HÅLLER MED VILLKOR | PMS-matchade fönster med kalenderbas (364 d) som huvudvariant; 63/252 som känslighet; F1 och F3 räknas inte som oberoende bekräftelse |
| F4 TPU dag | HÅLLER MED VILLKOR | Ange att fönstret t−5..t+1 delvis ligger före händelsen (framåtvariant som känslighet); uppmärksamhetsmått, räknas inte ihop med EPUTRADE eller F5 |
| F5 TPU mån | HÅLLER MED VILLKOR | Episodgap 62 → 31; lokalt mått mot en 36-månaders median i stället för rå nivå; slut 2026-10 |
