# Resultat: relativ läkning av sprickan i Modell D

- **Förregistrering:** `PREREG_lakning_2026-12-09.md` (sha256 `ec0f3ef5…49d3`).
- **Tillägg:** `PREREG_lakning_2026-12-09_tillagg1.md` (sha256 `ca902771…90f5`).
- **Körning:** 2026-12-09. Koden och den fullständiga utdatan finns i `kod/`.
- **Datagrund:** enligt tillägg 1, med slumpfrö 20261209 och 5 000 dragningar i blockbootstrap per år.

## Dom (domperiod 1973-01 till 2024-12)

| Variant | ΔCAGR mot H | 90 % intervall | p | Δ sämsta 3 år | Δ ES12 | Värsta krasch-försämring | Dom |
|---|---|---|---|---|---|---|---|
| V1 (halva vägen tillbaka) | −0,12 pp/år | [−0,81; +0,45] | 0,599 | −3,8 pp | 0,0 pp | 1973–74: −4,4 pp | **Stöds ej** |
| V2 (under utlösningsnivån) | +0,84 pp/år | [−0,12; +1,81] | 0,076 | −3,8 pp | +0,5 pp | 1973–74: −4,4 pp | **Stöds ej** |

Båda varianterna bryter skyddsvillkoren:
- Sämsta 3-årsperiod försämras med mer än 2,0 pp.
- Fallet 1973–74 blir mer än 3,0 pp djupare: −15,2 % mot −10,7 % för H.

V2 klarar inte heller Holm-gränsen 0,025.

**Enligt förregistreringen gäller H. Ingen ändring görs.**

## Redovisas utan egen dom

| Period | V1 mot H | V2 mot H | Kommentar |
|---|---|---|---|
| 1980–2024 (robusthet, tillägg 1) | +0,14 pp/år, p 0,335 | +1,14 pp/år, p 0,031 | Skyddet håller för båda. V2 skulle varit oavgjord (p > 0,025). |
| 1973–1997 | −0,09 pp/år | +1,85 pp/år | Hela V2:s vinst och hela skyddsförlusten ligger här. |
| 1998–2024 | −0,16 pp/år | −0,08 pp/år | Ingen skillnad. |
| 2025-01 till 2026-10 (efterhand) | +0,53 pp/år | +7,94 pp/år | V2 hade tagit tillbaka aktier i juli 2025, V1 i juni 2026. H har inte gjort det. |

**Sekundära mått, 1973–2024**

| | Månader i *Spricka* | Episoder | Månader med aktievikt (av 624) |
|---|---|---|---|
| H | 194 | 21 | 420 |
| V1 | 144 | 26 | 442 |
| V2 | 118 | 25 | 468 |

## Tolkning (bedömning, inte dom)

- V2 ökar avkastningen, men enbart under 1973–97, och den köps med sämre skydd 1973–74. Från 1998 gör läkningsregeln ingen skillnad.
- Skyddsförlusten ligger under 1973–79. Det är den period där H avviker från `backtest.json` på grund av dataversion (tillägg 1). Domen gäller ändå som den är förregistrerad.
- Asymmetrin i läkningsregeln finns kvar. Den pågående episoden är fortfarande den enda där läkningsgränsen ligger under nivån före chocken.
- En ny idé kräver en ny förregistrering. Det enda rena provet är framåt.
