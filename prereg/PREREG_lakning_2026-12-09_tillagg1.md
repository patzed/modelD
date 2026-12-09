# Tillägg 1 till PREREG_lakning_2026-12-09.md

- **Datum:** 2026-12-09
- **Skrivet:** efter kontrollsteget i avsnitt 5, men före att något utfall för V1 eller V2 har setts.

## Kontrollen i avsnitt 5

Förregistreringen kräver att H ger exakt samma allokeringar som `lib/backtest.json` i alla månader.

| Kontroll | Resultat |
|---|---|
| Fasmaskinen för H mot `model.js` (1955 till senaste månad) | 0 avvikelser. Koden för läkningsvarianterna är korrekt. |
| Allokeringar för H mot `backtest.json` | 21 avvikelser av 646 månader: 19 under 1973–79, samt 2019-07 och 2019-08. |
| Ackumulerad nivå för H mot `backtest.json` | Största relativa avvikelse 29,9 %. Den kommer främst från 1970-talet. |

**Orsak:** avvikelserna kommer från data, inte från kod.
- `backtest.json` byggdes med en annan dataversion, via `dyn.py`.
- Under 1970-talet ligger flera tillgångars förväntade avkastning nära varandra, så små dataskillnader ändrar rangordningen.
- Guldserien kommer från en annan källa (eco3min, månadsdata) än den som användes för backtestet.
- Från 1980 och framåt avviker bara 2019-07 och 2019-08.

## Ändring

H, V1 och V2 räknas alla på **samma aktuella data**, alltså den som produktionen använder:
- FRED: GS10, TB3MS, BAA10YM och CPIAUCNS.
- CAPE: `data/cape.json`.
- Guld: eco3min.
- S&P 500: månadsavkastningar ur `lib/backtest.json`.

Kontrollen H i den här dataversionen är referens för domen. `backtest.json` används bara för att beskriva avvikelsen. Domperiod, mått, domregel, slumpfrö och Holm-korrigering är oförändrade.

**Robusthet:** domen redovisas även för 1980-01 till 2024-12, där H och `backtest.json` stämmer överens i allt utom två månader. Den robusthetsperioden ger ingen egen dom.
