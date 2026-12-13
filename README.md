# Modell D

Dynamisk allokering mellan aktier, statsobligationer, kredit, guld och kassa. Den räknas om automatiskt varje kväll av GitHub Actions och publiceras på GitHub Pages.

## Så fungerar det
- Varje kväll kl. 23.30 svensk vintertid (00.30 sommartid) körs `scripts/build.mjs`. Den hämtar:
  - månadsdata från FRED: GS10, TB3MS, BAA10YM, CPIAUCNS
  - dagsdata från FRED: BAA10Y, DGS10, DTB3, SP500
  - CAPE från multpl.com
- Den räknar fram månadens beslut, prognosen för nästa månad och exitkortet, och publicerar sidan.
- Varje dags beslut och prognos sparas i `data/log.csv`.
- **Uppföljning från 1 december 2026:** avkastningen räknas från och med december 2026 (novembers beslut finns kvar i `data/decisions.json` men räknas inte). Varje månads beslut låses i `data/decisions.json` när det fattas och ändras aldrig i efterhand. När månaden är slut räknas det verkliga utfallet mot S&P 500 (totalavkastning med utdelningar från ^SP500TR; reserv pris + 0,1 %/mån, räknas om automatiskt) och 60/40 och sparas i `data/results.csv`. Det visas också på sidan.
- **Riskindikatorer (visas bara, påverkar inte besluten):** koncentrationen i S&P 500 (de tio största bolagens vikt och en AI-korg som låstes 5 december 2026, från iShares IVV-innehav), bredden (RSP mot SPY från Yahoo) och finansieringsläget (IG- och HY-spreadar från FRED, ICE BofA). Koncentrationen sparas varje dag i `data/concentration.csv` så att historiken byggs upp. Om en källa inte går att läsa visas det på sidan, och körningen fortsätter.
- Om multpl inte går att läsa används den senast sparade CAPE-serien i `data/cape.json`.

## Engångsinställning
Sidan publiceras på grenen `gh-pages`. Om den inte syns efter första körningen: Settings → Pages → Source: **Deploy from a branch**, välj `gh-pages` och `/ (root)`.

Valfritt: lägg en gratis FRED-nyckel som en secret med namnet `FRED_API_KEY` (Settings → Secrets → Actions). Det gör hämtningen stabilare.

## Köra manuellt
Actions → "Uppdatera Modell D" → Run workflow.

## Installera på mobilen
Öppna sidan i Chrome, tryck på ⋮ och välj **Installera app** eller **Lägg till på startskärmen**.

## Filer
- `lib/model.js`: modellens regler.
- `lib/backtest.json`: historiken 1973–2026, byggd med `lib/model.js` och samma eftersläpning som livemodellen i alla månader (`node scripts/bygg_backtest.mjs`). Ombyggd 2026-12-13: den tidigare filen fattade besluten före 1980 en månad senare än livemodellen. Se `prereg/PROVENIENS_1973-79_2026-12-13.md`.
- `site/`: sidan, manifestet och service worker.

Detta är en modell testad i efterhand, inte investeringsrådgivning. Moody's Baa-data hämtas från FRED vid varje körning och sparas inte i repot.
