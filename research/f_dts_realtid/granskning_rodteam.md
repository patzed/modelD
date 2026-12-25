# Rödteam: F_DTS realtid v1 (förregistreringsutkast 2026-12-23)

CLAUDE-CODE (rödteam-underagent), 2026-12-23. `f_dts_realtid_v1.py` har körts på `dts_customs_daily.csv` (utdata finns i scratchpad, inget i repo). Statet har **inte** jämförts med Federal Register-data eller F-listan, och `utvardera_v1.py` har inte körts. Förkontroll: katalogen är ospårad (`??`) och `FORREG_F_DTS_REALTID_1.md`, som docstringen hänvisar till, finns inte ännu. Allt ska committas före låsning.

**Utdata:** 255 månader (2005-10..2026-12): 139 NORMAL, 29 HIGH, 87 UNKNOWN. UNKNOWN-mönstret stämmer med regeln: 2005-10..2011-10 är uppvärmning (minst 60 värden), 2025-11..2026-12 är blandregim eller blandmånad, och det finns inga UNKNOWN-hål inom regim A. **Första möjliga icke-UNKNOWN i regim B är 2027-02** (bas m−14 ≥ 2025-12), känd ungefär 2027-03-02. Det stämmer med utvärderingsstarten. HIGH-körningarna är 2018-05..2019-10 (en sammanhängande period om 18 mån), 2021-05..08 och 2025-04..10.

## Regel. Dom: **HÅLLER MED VILLKOR**
- **PMS:** Varje månad har exakt en PMS-dag (DTS-dag 16, en gång dag 17 i 2026-07). Hela kalendermånader ger alltså tre PMS-dagar i både täljare och bas, så F2:s PMS-fel försvinner av konstruktionen. Kvar blir att antalet arbetsdagar skiljer sig (19–23). Det påverkar bara de cirka 30 % av flödet som inte är PMS, ungefär ±1 % i log, vilket är försumbart mot tröskeln.
- **Månadsregeln bryts inte.** Dagliga värden summeras till månad, inte tvärtom. Statet är månatligt med ett känt-datum. Villkor: skriv i förregistreringen att statet bara får hållas som trappsteg från `kand_fran` och aldrig interpoleras eller räknas om per dag.
- **Regim B mot A:s tillväxthistorik är rimligt.** M är ett dimensionslöst tillväxttal inom samma regim (B mot B), och det är bara percentilreferensen som lånas. Observera dock att historiken innehåller 2025 (M ≈ 1,2–1,3). Då blir p90 = 0,306 (+36 %), så golvet på +15 % binder aldrig. Golvet är kosmetiskt och ska redovisas som det. Trösklarna är satta med hela regim A synlig, så A-perioden är in-sample och får aldrig användas som belägg.
- **Baseffekt (2021):** HIGH 2021-05..08 kommer av importåterhämtningen mot coronabasen och ingen tullhöjning. Samma risk finns framåt: insättningarna föll från cirka 30 mdr/mån (dec–jan) till cirka 24 mdr (mar–maj 2026). Om den svackan beror på att uppbörd upphört eller att återbetalningar kvittats, kan en mekanisk återhämtning 2027 ge HIGH utan ny tullåtgärd. Förregistrera en känslighetsrad: HIGH kräver dessutom `s1 > max(3-mån-summa, m−24..m−3)` (ny nivå), och ange baseffekten som tolkningsbegränsning.
- **Återbetalningar (IEEPA):** Inga negativa dagar efter 2020 (lägsta 2026-värdet är 2 MUSD). Raden är insättningar, så kontanta återbetalningar syns inte alls. Statet är ensidigt (bara HIGH), så de kan aldrig skapa HIGH direkt, bara via baseffekten ovan. Kontrollera i API:t om DTS har en uttagsrad för tullåterbetalningar. Finns den, hämta den och redovisa netto som känslighet (bara deskriptivt, ändrar inte huvudregeln).
- **Kodfel 1 (regimetikett):** `reg` klassar varje namn ≠ NY som "A". Byter kategorin namn igen blir den nya kategorin tyst regim A. Ändra:
```python
REG = {"Customs and Certain Excise Taxes": "A", "DHS - Customs and Certain Excise Taxes": "A", NY: "B"}
reg = d.groupby("m")["transaction_catg"].agg(lambda s: (lambda r: r.pop() if len(r) == 1 else "X")({REG.get(x, "X") for x in s}))
```
- **Kodfel 2 (komplett månad):** Villkoret `ndagar >= 15` släpper igenom en månad med en lucka mitt i. Använd MTD som kontroll: `ok_mtd = (summa - d.groupby("m")["mtd_musd"].last()).abs() <= 0.005*summa` och kräv `ok_mtd[p]` i `ok`. Det fäller 2010-08 och 2020-05 i regim A (avvikelse 12 respektive 114), vilket ska redovisas men inte påverkar framåtperioden.
- **Mindre:** Töm `M` för UNKNOWN-rader under uppvärmningen (i dag skrivs M ut för 2007–2011), så att ingen nedströmskod kan ranka dem. Ange i utdata att `hist` innehåller både A- och B-värden.

## PIT. Dom: **HÅLLER**
- DTS för dag D publiceras cirka kl. 16 ET nästa federala arbetsdag, och "today"-raderna revideras inte. Månadens sista post publiceras alltså på första DTS-dagen i m+1. `kand_fran` = den dagen + 1 kalenderdag är korrekt och lite konservativt. Helger och helgdagar hanteras, eftersom datumet tas ur filen (2025-11 → 2025-12-02, 2026-12 → 2027-01-05).
- `komplett` och `forsta_nasta` använder hela filen, men bara för att avgöra om m+1 finns, vilket i realtid är känt på `kand_fran`. Percentilen bygger enbart på värden för månader ≤ m. Inget läckage.
- Villkor för `hamta_dts.py`: logga hämtdatum och sha256, och jämför den överlappande perioden mot föregående fil (avbryt vid skillnad). Avbryt också om sista `record_date` ligger mer än 7 dagar före hämtdagen, eftersom ett nytt kategorinamn annars gör att serien slutar tyst.

## Utvärdering (`utvardera_v1.py`). Dom: **FÄLLT i nuvarande form**
- **Styrka:** I regim A ger regeln 3 HIGH-episoder på 15 år, varav en (2021) inte har med tullpolitik att göra. En episod varar 4–18 månader, eftersom statet jämför med samma period året före och därför ligger kvar i cirka 12 mån efter ett steg. Kravet på ≥ 5 episoder nås med rimlig sannolikhet först om flera decennier, så domen blir OAVGJORT av konstruktionen. 24 månader är ett rimligt minimum för n, men 5 episoder är orimligt.
- **Placebo:** Med n = 24 ger `range(3, n-2)` 19 skift, så minsta möjliga p är 0,05. Långa HIGH-block och ett 6-månaders rullande FR-mått gör att den effektiva storleken är cirka n/6. `np.roll` körs dessutom på en serie där UNKNOWN-månaderna är bortfiltrerade, vilket bryter tidsgrannskapet. Skifta på hela månadsaxeln (UNKNOWN maskas efter skiftet) och kräv minst 1 års avstånd för skiften.
- **Upprepad titt (optional stopping):** Skriptet kan köras när som helst. Förregistrera fasta körningsdatum, till exempel 2029-03, 2031-03 och slutdom 2033-03, och redovisa varje körning. Använd bara FR-månader som är kompletta vid körningen (minst 1 månads marginal).
- **Förslag före låsning:** (a) n ≥ 36 och ep ≥ 3. Under 3 episoder lyder domen "OAVGJORT (låg styrka)". (b) Komplettera med en händelsenivå per HIGH-start: är FR-antalet i m−5..m större än medianen bland NORMAL-månader? Rapportera "k av K" utan p-värde. (c) Skriv uttryckligen att en STÖDD-dom med 3 episoder är svag.
- **Cirkularitet och oberoende:** Datakällorna är oberoende (Treasurys kassaflöden respektive OFR:s publicering). Kausalkedjan är däremot densamma (beslut → uppbörd), och det är just fenomenet som prövas. Därför får resultatet inte räknas ihop med F1/F3 i Q-FENOMEN som en oberoende bekräftelse. FR-måttet är oriktat: det räknar även lättnader, undantag och förlängningar enligt Section 301. Tolkningsbegränsning: ett EJ STÖDD kan bero på mätningen. Q3 `sec232` hämtas men används inte (bara `argv[2:4]`). Antingen tas den med eller så skrivs det in att 232-proklamationer bara fångas om de nämner HTS. Utgångsläget `rng` = 2026-01 är okej (det första fönstret, för 2027-02, är 2026-09..2027-02), men FR-data 2026-09..12 är redan publicerade och kan ha setts. Ange det.

## Sammanfattning
| Del | Dom | Måste göras före låsning |
|---|---|---|
| Regel | HÅLLER MED VILLKOR | Explicit regimkarta (okänt namn → X); MTD-kontroll i stället för ≥ 15 dagar; töm M för UNKNOWN; känslighetsrad för baseffekten; ange att golvet +15 % aldrig binder |
| PIT | HÅLLER | Hash och överlappskontroll samt kontroll av att serien inte avstannat i `hamta_dts.py` |
| Utvärdering | FÄLLT | ep ≥ 5 → ≥ 3 (n ≥ 36), fasta körningsdatum, placebo på hel månadsaxel, händelsenivå som komplement; beslut om sec232 |
