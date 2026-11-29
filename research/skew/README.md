# Skew-kanal: backtest

Testar om en optionsbaserad stresskanal minskar drawdown i kriser när den läggs till en riskkomposit, till en rimlig kostnad. Fristående från Modell D; ändrar inga signaler eller allokeringar.

## Varianter (frysta 2026-11-29)
- **A (huvud):** CBOE SKEW på percentil ≥ 90 (rullande 5 år) och prisvaghet (≥ 5 % under 252-dagarshögsta och under 200d MA). Av under percentil 70 eller när prisvagheten släpper. Från 1991.
- **B (kontroll):** VIX/VIX3M ≥ 1,0 tre dagar i rad. Av under 0,95. Från 2008.
- **C (naiv kontroll):** VIX på percentil ≥ 90. Av under 70. Slår A inte C tillför skew inget utöver vanlig VIX.

Signal vid stängning t, handel vid stängning t+1, 10 bp per växling, kassa i T-bill. Återinträde: minst 20 dagar ute (huvudregel), med R0 och R2 som känslighetsvarianter. Godkänt kräver alla fyra kriterierna i rapporten.

## Köra
- **GitHub:** Actions → "Skew-backtest (manuell)" → Run workflow. Rapporten finns under artefakten `skew-backtest`. Är `data/riskwatch.csv` committad används den automatiskt som baslinje.
- **Lokalt:** `node research/skew/backtest.mjs` (Node 18+). Skriver `out/rapport.md` och `out/signaler.csv`.
- **Egen data:** lägg `data/<NAMN>.csv` med kolumnerna `date,value` (NAMN = SPX, SKEW, VIX, VXV, BAA10Y, DTB3). Lokala filer går före nedladdning. `--offline` hämtar inget.
- **Riskwatch-baslinje:** `--baseline riskwatch.csv` med kolumnerna `date,alarm` (0/1). Utan den används en proxy (kredit: BAA10Y-ökning ≥ 0,50 p.e. på 63 dagar; värdering: CAPE ≥ 30 med 3 månaders eftersläpning + prisvaghet). Proxyn saknar funding-kanalen.

## Begränsningar
Få oberoende kriser, 2020 var ett hopp utan förvarning, och optionspriser innehåller riskpremier. Ändras trösklar eller episoder efter att resultaten setts är testet retrospektivt.
