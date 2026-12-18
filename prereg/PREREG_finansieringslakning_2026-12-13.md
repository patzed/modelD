# Förregistrering: läkning av finansieringsstress i Modell D

- **Datum:** 2026-12-13
- **Status:** förregistrerad, inte körd. Inga utfall för varianterna nedan har räknats fram.
- **Märkning:** efterhand. Se avsnitt 2 och 9.
- **Produktion:** ingen ändring, vilken dom som än faller. Se avsnitt 8.
- **Föregångare:** `PREREG_lakning_2026-12-09.md` med tillägg 1 och `RESULTAT_lakning_2026-12-09.md`. Där fick V1 och V2 domen *stöds ej*, och H gäller.

## 1. Bakgrund

I förra testet (V1, V2) läkte sprickan när kreditspreaden SP (Baa − 10y) hade gått tillbaka mot nivån före chocken. Domen blev *stöds ej*. Båda varianterna gav ett djupare fall 1973–74 (−15,2 % mot −10,7 % för H).

En granskning av rapporten (”Kommentarer till Claudes forskning”, 13 dec 2026, avsnitt 5) invänder att spreaden inte mäter hela finansieringsrisken. Spreaden kan falla medan företagens absoluta lånekostnad stiger. Då har finansieringsförmågan inte återställts, även om spreaden ser läkt ut. Granskningen föreslår därför att återinträde prövas som ett eget problem, med den absoluta finansieringskostnaden vid sidan av spreaden (prioritet 1 och 3).

Det här testet prövar den invändningen med de data som Modell D redan har.

## 2. Framåtblickande skäl (skrivet före körning)

Exit och återinträde är olika ekonomiska frågor. En spricka signalerar att finansieringsläget försämras. Återinträde bör kräva att försämringen har upphört i två avseenden:
1. Riskpremien (spreaden) är tillbaka under nivån som utlöste sprickan.
2. Den absoluta kostnaden för ny företagsfinansiering (Baa-räntan) är inte högre än när sprickan startade.

Det första villkoret ensamt (V2) läker även när lånekostnaden stiger, till exempel när statsräntan drar upp Baa-räntan medan spreaden faller. Det andra villkoret ska stänga just det fallet, och bara det. Efter stora chocker gör det ingen skillnad, eftersom H:s villkor (fall på 0,5 pp från toppen) finns kvar.

Varianten V4 prövar dessutom granskningens andra iakttagelse: att ett kvarstående tillstånd inte ska behandlas som en ny händelse. Efter en finansieringsläkning ska en ny spricka kräva en ny spreadökning från läget efter läkningen, inte från lägsta nivån före den gamla chocken.

## 3. Definitioner (låsta)

- **SP(m):** BAA10YM i datamånad m.
- **LR(m):** GS10 i datamånad m.
- **Y(m) = LR(m) + SP(m):** Baa-räntan, alltså företagens absoluta lånekostnad. BAA10YM är definierad som Baa − GS10, så Y(m) är Moodys Baa-ränta. Ingen ny serie läggs till.
- **s:** månaden då sprickan startade.
- **M0:** lägsta SP under de 24 månader som slutar i s, som i förra förregistreringen. Den låses vid starten.
- **Y0 = Y(s):** Baa-räntan i startmånaden. Den låses vid starten.
- **PE:** högsta SP under episoden, uppdaterad varje månad som i dag.
- **L:** den senaste månaden då en spricka läkte genom finansieringsvillkoret F nedan, och inte genom H:s villkor. Används bara av V4.
- Allt annat är oförändrat mot `lib/model.js`: varningsflaggorna, utlösaren (minst 3 flaggor och SP − min24 ≥ 0,4), etiketten ”Läkning börjar”, rangordningen efter förväntad avkastning, de två bästa ej flaggade tillgångarna med 50/50-vikt, hävstången 1,5 utan kassa och 1,0 med kassa, och kostnaderna.

**Finansieringsvillkoret F(m):** SP(m) ≤ M0 + 0,4 **och** Y(m) ≤ Y0.

## 4. Varianter (låsta i förväg, inga fler prövas)

| Variant | Sprickan läker när | Ny spricka kräver |
|---|---|---|
| **H** (nuvarande, kontroll) | PE − SP ≥ 0,5 | Minst 3 flaggor och SP − min24 ≥ 0,4 |
| **V3** (finansieringsläkning) | PE − SP ≥ 0,5 **eller** F | Som H |
| **V4** (V3 + ny händelse) | PE − SP ≥ 0,5 **eller** F | Som H, **och** om den senaste läkningen skedde via F: dessutom SP − min(SP från L till m) ≥ 0,4 |

- V3 läker aldrig senare än H och aldrig tidigare än V2. Den skiljer sig från V2 bara när Baa-räntan ligger över Y0.
- V4 är identisk med V3 fram till den första läkningen via F. Därefter kan den gå in i en ny spricka senare än V3, men aldrig tidigare. Kravet på ny händelse upphör vid nästa läkning via H:s villkor.
- Villkoret ”Läkning börjar” (PE − SP ≥ 0,2 och sänkt T-bill-ränta) är bara en etikett och påverkar inte allokeringen. Det är oförändrat.

## 5. Data och genomförande

- **Datagrund:** samma som domen i tillägg 1 till förra förregistreringen, alltså den data som produktionen använder:
  - FRED: GS10, TB3MS, BAA10YM och CPIAUCNS.
  - CAPE: `data/cape.json`.
  - Guld: eco3min.
  - S&P 500: månadsavkastningar ur `lib/backtest.json`.
- Data hämtades 2026-12-13. Om FRED har reviderat någon serie sedan 2026-12-09 gäller den nya versionen. **Kontroll före körning:** H ska ge samma CAGR, worst36, es12 och krasch-djup för 1973–2024 som i `utdata_2026-12-09.txt`, på 0,01 pp när. Avviker H mer redovisas avvikelsen i ett tillägg innan varianternas utfall räknas fram.
- Proveniensundersökningen av 1973–79 (`PROVENIENS_1973-79_2026-12-13.md`) görs efter denna förregistrering. Den kan inte ändra datagrunden, domperioden eller domregeln.
- Beslutet för månad m fattas på datamånad m − 1, som i dag.
- **Kostnader som i dag:** 0,1 % per omsatt andel gånger hävstången. Hävstången finansieras till T-bill-räntan plus 1 % per år.
- Fasmaskinen startar 1955-01. Avkastningen räknas från 1973-01.
- Koden för varianterna bygger på `kod/test_lakning.mjs`. Bara läkningsvillkoret och, för V4, sprickvillkoret ändras.

## 6. Perioder

- **Domperiod:** 1973-01 till 2024-12, samma som i förra testet.
- **Redovisas men ingår inte i domen:** 2025-01 till senaste månad, märkt *efterhand*.
- **Delperioder för robusthet:** 1973–1997, 1998–2024 och 1980–2024. Ingen av dem ger en egen dom.

## 7. Mått och domregel

Varje variant V jämförs med H över domperioden. Mått, skyddsvillkor och bootstrap är desamma som i förra förregistreringen.

**Huvudmått**
1. **Avkastning:** ΔCAGR = CAGR(V) − CAGR(H), i pp per år.
2. **Skydd:**
   - Sämsta 36-månadersperiod (worst36).
   - Expected shortfall för 12-månadersperioder (es12).
   - Max drawdown i de stora fallen: 1973–74, 1987, 2000–02, 2007–09 och 2020. Varje fönster räknas från S&P 500:s topp till dess botten, som i `kod/eval.py`.

**Osäkerhet**
- Blockbootstrap per kalenderår med 5 000 dragningar och slumpfrö 20261213, för ΔCAGR.
- Ensidigt p-värde = andelen dragningar med ΔCAGR ≤ 0.

**Multipla försök: hela testfamiljen.** V1–V4 prövar samma fråga, alltså om sprickan ska läka tidigare. De behandlas därför som en familj om fyra test med gemensam nivå α = 0,05, och Holm tillämpas över alla fyra:
- p-värdena för V1 (0,5990) och V2 (0,0764) är redan kända och ändras inte.
- De fyra p-värdena sorteras stigande och prövas mot 0,0125, 0,0167, 0,025 och 0,05 i den ordningen. Prövningen stoppar vid första p-värde som inte klarar sin gräns, och alla senare test klarar då inte heller gränsen.
- V1 och V2 behåller sin dom *stöds ej* oavsett utfallet här, eftersom de bryter skyddsvillkoren.

**Domregel** (per variant, V3 och V4)
- **Stöds:** p klarar sin Holm-gräns, ΔCAGR ≥ +0,20 pp per år, och skyddet håller:
  - worst36 försämras med högst 2,0 pp,
  - es12 försämras med högst 1,0 pp,
  - inget av de fem stora fallen blir mer än 3,0 pp djupare.
- **Stöds ej:** ΔCAGR ≤ 0, eller något av skyddsvillkoren bryts.
- **Oavgjort:** i alla andra fall.

**Sekundära mått** (beskrivande, ingen dom)
- Antal månader i fasen *Spricka*, antal episoder och antal månader med aktievikt.
- För varje episod där V3 eller V4 läker vid en annan tidpunkt än H och V2: startmånad, läkningsmånad enligt H, V2, V3 och V4, samt Y − Y0 i den månad där V2 läker. Det visar om villkoret Y ≤ Y0 faktiskt stänger de fall som det är tänkt att stänga.
- För V4: antal sprickor som V3 startar men V4 inte startar.
- Resultat per delperiod.
- När aktievikten kommer tillbaka i den pågående episoden, för varje variant.

## 8. Vad domen leder till

- **Stöds:** varianten följs i skuggläge vid sidan av H på sidan, bara visad, under minst 12 månader. Ett byte i produktionen kräver ett eget beslut därefter.
- **Oavgjort eller stöds ej:** H gäller. Resultatet redovisas i forskningsöversikten.
- Ingen kombination eller justering av varianterna görs efter att resultaten setts. En ny idé kräver en ny förregistrering. Detta är sista förregistreringen om läkningsregeln som prövas på historiken. Därefter återstår bara framåtspårning.

## 9. Kända begränsningar

- **Efterhand, i tre led.** Hypotesen formulerades efter att den pågående episoden setts, efter att V1 och V2 hade underkänts, och efter att det var känt att underkännandet kom från 1973–74. Det är allmänt känt att räntorna steg kraftigt 1973–74. Villkoret Y ≤ Y0 kan därför ha valts, medvetet eller inte, för att stänga just det fallet. Mätningen av hur ofta villkoret binder görs efter körningen och kan inte skilja ekonomisk mekanism från anpassning. Ett *stöds* här är svagare bevis än i ett test som formulerats före all data.
- **Låg styrka.** Det finns 21 sprickor som startar inom domperioden, och få har små spreadökningar. Familjekorrigeringen gör gränsen strängare än förra gången.
- **Ofullständigt mått på finansieringsförmåga.** Modell D har bara Baa-räntan, statsräntan och T-bill-räntan. Förfallostruktur, kassaflöden, säkerheter, tillgång till ny finansiering, marginalkrav och absorptionskapacitet, som granskningen också nämner, ingår inte. Kanalerna AT1 och europeisk bankfinansiering ingår inte heller.
- **Dataversion 1973–79.** H avviker från `backtest.json` i 19 månader under 1973–79 (tillägg 1). Domen gäller ändå på den låsta datagrunden.
- Historiken för Modell D har redan använts när modellen byggdes och i förra testet. Det enda rena provet är framåt.
