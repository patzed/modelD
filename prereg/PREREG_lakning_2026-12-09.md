# Förregistrering: relativ läkning av sprickan i Modell D

- **Datum:** 2026-12-09
- **Status:** förregistrerad, inte körd. Inga utfall för varianterna nedan har räknats fram.
- **Märkning:** efterhand. Hypotesen formulerades efter att den pågående episoden (spricka sedan april 2025) hade setts. Episoden ingår därför inte i domen (se avsnitt 6).
- **Produktion:** ingen ändring, vilken dom som än faller. Se avsnitt 8.

## 1. Bakgrund

Stegmodellen i `lib/model.js` går in i fasen *Spricka* när minst tre varningsflaggor är aktiva och kreditspreaden SP (Baa − 10y, BAA10YM) ligger minst 0,4 pp över sin lägsta nivå på 24 månader. Under *Spricka* flaggas aktier (EQ) och får ingen vikt. Fasen räknas som läkt först när spreaden har fallit minst 0,5 pp från sin högsta nivå under episoden (PE).

Iakttagelse som motiverar testet: utlösaren kräver en ökning på 0,4, men läkningen kräver ett fall på 0,5. Om spreaden bara steg lite måste den därför falla förbi nivån före chocken för att läka. I april 2025 steg spreaden från 1,41 till 1,90, alltså +0,49. Läkningsgränsen 1,40 ligger då under nivån före chocken. Det är den enda av 30 episoder sedan 1955 där det gäller. Modellen har därför inte haft någon aktievikt sedan maj 2025.

## 2. Framåtblickande skäl (skrivet före körning)

En kreditspricka är ett tecken på att finansieringsläget försämras. Har spreaden gått tillbaka till en nivå nära den före chocken har just den försämringen upphört, oavsett hur stor den var. En absolut gräns på 0,5 pp är rimlig efter stora chocker som 2008, då spreaden steg 4,45 pp. Efter små chocker blir den orimligt sträng, eftersom den kräver att krediten blir bättre än före chocken. En läkningsregel som skalar med chockens storlek bör därför korta episoder som utlösts av små, övergående chocker, utan att ändra något efter stora chocker.

## 3. Definitioner (låsta)

- **SP(m):** BAA10YM i datamånad m.
- **M0:** den lägsta nivån för SP under de 24 månader som slutar i månaden då sprickan startade. M0 låses vid starten och ändras inte under episoden.
- **PE:** högsta SP under episoden. Den uppdateras varje månad som i dag.
- Allt annat är oförändrat: varningsflaggorna, utlösaren (minst 3 flaggor och SP − min24 ≥ 0,4), etiketten "Läkning börjar", rangordningen efter förväntad avkastning, de två bästa ej flaggade tillgångarna med 50/50-vikt, hävstången 1,5 utan kassa och 1,0 med kassa, och kostnaderna.

## 4. Varianter (låsta i förväg, inga fler prövas)

| Variant | Sprickan läker när | Kommentar |
|---|---|---|
| **H** (nuvarande, kontroll) | PE − SP ≥ 0,5 | Den regel som används i produktion i dag. |
| **V1** (halva vägen tillbaka) | PE − SP ≥ 0,5 **eller** SP ≤ M0 + 0,5 · (PE − M0) | Läker när halva spreadökningen har gått tillbaka. Skiljer sig från H bara när PE − M0 < 1,0. |
| **V2** (symmetrisk med utlösaren) | PE − SP ≥ 0,5 **eller** SP ≤ M0 + 0,4 | Läker när spreaden är tillbaka under utlösningsnivån. Skiljer sig från H bara när PE − M0 < 0,9. |

Båda varianterna innehåller H:s villkor, så ingen av dem kan läka senare än H.

## 5. Data och genomförande

- Samma kod, data och avkastningsserier som `lib/backtest.json`. Beslutet för månad m fattas på datamånad m − 1.
- **Kostnader som i dag:** 0,1 % per omsatt andel gånger hävstången. Hävstången finansieras till T-bill-räntan plus 1 % per år.
- Fasmaskinen startar 1955-01 som i dag. Avkastningen räknas från 1973-01.
- Ingen trimning av serierna och inga andra regeländringar.
- Koden för varianterna skrivs och granskas mot H innan någon avkastning räknas fram. Kontrollen är att H ger exakt samma allokeringar som `lib/backtest.json` i alla månader.

## 6. Perioder

- **Domperiod:** 1973-01 till 2024-12. Den slutar före den episod som motiverade testet.
- **Redovisas men ingår inte i domen:** 2025-01 till senaste månad, märkt *efterhand*.
- **Delperioder för robusthet:** 1973–1997 och 1998–2024.

## 7. Mått och domregel

Varje variant V jämförs med H över domperioden.

**Huvudmått**
1. **Avkastning:** ΔCAGR = CAGR(V) − CAGR(H), i pp per år.
2. **Skydd:**
   - Sämsta 36-månadersperiod (worst36).
   - Expected shortfall för 12-månadersperioder (es12).
   - Max drawdown i de stora fallen: 1973–74, 1987, 2000–02, 2007–09 och 2020. Varje fönster räknas från S&P 500:s topp till dess botten.

**Osäkerhet**
- Blockbootstrap per kalenderår med 5 000 dragningar och slumpfrö 20261209, för ΔCAGR.
- Ensidigt p-värde = andelen dragningar med ΔCAGR ≤ 0.
- Holm-korrigering över två försök: den bästa varianten prövas mot p ≤ 0,025, den andra mot p ≤ 0,05.

**Domregel** (per variant)
- **Stöds:** Holm-korrigerat p klarar sin gräns, ΔCAGR ≥ +0,20 pp per år, och skyddet håller:
  - worst36 försämras med högst 2,0 pp,
  - es12 försämras med högst 1,0 pp,
  - inget av de fem stora fallen blir mer än 3,0 pp djupare.
- **Stöds ej:** ΔCAGR ≤ 0, eller något av skyddsvillkoren bryts.
- **Oavgjort:** i alla andra fall.

**Sekundära mått** (beskrivande, ingen dom)
- Antal månader i fasen *Spricka*.
- Antal spricke-episoder och deras längd.
- Antal månader från S&P 500:s botten tills aktievikten kommer tillbaka.
- Längsta tid under vatten för varianten, och för S&P 500 som referens.
- Resultat per delperiod.

## 8. Vad domen leder till

- **Stöds:** varianten följs i skuggläge vid sidan av H på sidan, bara visad, under minst 12 månader. Ett byte i produktionen kräver ett eget beslut därefter.
- **Oavgjort eller stöds ej:** H gäller. Resultatet redovisas i forskningsöversikten.
- Ingen kombination eller justering av varianterna görs efter att resultaten setts. En ny idé kräver en ny förregistrering.

## 9. Kända begränsningar

- Hypotesen är formulerad efter att den pågående episoden setts. Att episoden utesluts från domen minskar men tar inte bort problemet, eftersom iakttagelsen om asymmetrin är allmän.
- Antalet episoder är litet (30 sedan 1955, 21 som startar inom domperioden), och få av dem har små spreadökningar. Testets styrka är därför låg.
- Historiken för Modell D har redan använts när modellen byggdes. Det enda rena provet är framåt.
