# Robusthetstest Modell D — protokoll (låst före körning, 2026-11-29)
Produktionens regler (lib/model.js) ändras inte. Parameteriserad kopia verifierad: 0 avvikelser mot model.js.
Avkastning: samma formler som scripts/build.mjs (par-obligation 10 år / Baa 20 år −0,5 %/år, lån T-bill+1 pp, växlingskostnad 0,10 %).
Aktier 1973–: backtestens S&P-serie. Före 1973: Shiller (månadsmedel) pris + utdelning/12.
Test:
1. Före urvalet: 1957-07–1972-12 mot S&P och 60/40. Inga ändringar av regler efter resultatet.
2. En parameter i taget: varje gräns ×0,75 och ×1,25 (heltal: stack 2/4, CAPE-pct 70/90, hävstång 1,25/1,75). Period 1973-02–2026-10.
3. Alla samtidigt: 1000 dragningar, varje gräns likformigt ×[0,75; 1,25], fast seed 1.
4. Utan kriser: resultat 1973–2026 när 1973–1982 respektive 2000–2009 utesluts.
5. Kostnader: växling 0,30 %, lån T-bill+2 pp.
Bedömning: maxnedgång och årsavkastning mot 60/40 och S&P; robust = D slår 60/40 i riskjusterad mening i merparten av varianterna.

## Köra
Lägg FRED-filerna (GS10, TB3MS, BAA10YM, CPIAUCNS som `<id>.csv`), guldet (`gold.csv`, eco3min.fr) och Shiller-data (`shiller.csv`, datasets/s-and-p-500) i `$W/data`, och kör sedan `W=<mapp> node research/robusthet/tests.mjs`. Rådata sparas inte i repot.
Testet påverkar inte produktionen: varken workflow eller sidan läser den här mappen.
