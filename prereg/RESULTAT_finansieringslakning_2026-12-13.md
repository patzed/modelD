# Resultat: läkning av finansieringsstress i Modell D (V3, V4)

- **Förregistrering:** `PREREG_finansieringslakning_2026-12-13.md` (sha256 `37f53dd9…1defb`, commit `eacd432`).
- **Körning:** 2026-12-13. Kod: `kod/test_finansiering.mjs` och `kod/eval_finansiering.py`. Fullständig utdata: `kod/utdata_finansiering_2026-12-13.txt`.
- **Datagrund:** som förregistrerad. Data hämtad 2026-12-13, slumpfrö 20261213, 5 000 dragningar i blockbootstrap per år.

## Kontroll före körning

| Kontroll | Resultat |
|---|---|
| Förra körningen (`utdata_2026-12-09.txt`) med data hämtad 2026-12-13 | Identisk, tecken för tecken |
| H:s fasmaskin mot `model.js` | 0 avvikelser |
| H och V2 i den nya koden mot förra körningen | Identiska faser, allokeringar och avkastningar |

## Dom (domperiod 1973-01 till 2024-12)

| Variant | ΔCAGR mot H | 90 % intervall | p | Holm-gräns | Δ worst36 | Δ es12 | Värsta krasch-försämring | Dom |
|---|---|---|---|---|---|---|---|---|
| V3 (finansieringsläkning) | +0,97 pp/år | [+0,13; +1,91] | 0,026 | 0,0125 | 0,0 pp | +0,5 pp | 0,0 pp | **Oavgjort** |
| V4 (V3 + ny händelse) | +0,55 pp/år | [−0,82; +1,76] | 0,237 | 0,025 | −20,9 pp | −1,0 pp | 1973–74: −18,9 pp | **Stöds ej** |

Holm över familjen V1–V4, i stigande ordning: V3 (p 0,026 mot 0,0125) klarar inte sin gräns, så prövningen stoppar där. V2 (0,076), V4 (0,237) och V1 (0,599) klarar inte heller sina gränser.

- **V3:** skyddet håller i alla fem stora fall och ΔCAGR är över +0,20 pp, men p-värdet klarar inte familjens gräns.
- **V4:** fallet 1973–74 blir −29,7 % mot −10,7 % för H, och worst36 försämras med 20,9 pp.

**Enligt förregistreringen gäller H. Ingen ändring görs och ingen variant följs i skuggläge.**

## Redovisas utan egen dom

| Period | V3 mot H | V4 mot H | Kommentar |
|---|---|---|---|
| 1980–2024 | +1,04 pp/år, p 0,045 | +1,08 pp/år, p 0,033 | Skyddet håller för båda. |
| 1973–1997 | +2,30 pp/år | +1,32 pp/år | Hela vinsten ligger här, som för V2. |
| 1998–2024 | −0,23 pp/år | −0,16 pp/år | Ingen skillnad, eller en liten förlust. |
| 2025-01 till 2026-10 (efterhand) | +7,94 pp/år | +7,94 pp/år | Båda hade tagit tillbaka aktier i juli 2025, samma månad som V2. |

**Sekundära mått, 1973–2024**

| | Månader i *Spricka* | Episoder | Månader med aktievikt (av 624) |
|---|---|---|---|
| H | 194 | 21 | 420 |
| V2 | 118 | 25 | 468 |
| V3 | 130 | 22 | 456 |
| V4 | 118 | 21 | 468 |

## Var villkoret Y ≤ Y0 binder

Varje gång V2 läker genom spreadvillkoret, 1955 och framåt. Y − Y0 är Baa-räntan i läkningsmånaden minus Baa-räntan när sprickan startade. Ett positivt värde betyder att V3 inte läker där.

| Start | V2 läker | Y − Y0 (pp) | | Start | V2 läker | Y − Y0 (pp) |
|---|---|---|---|---|---|---|
| 1957-01 | 1957-06 | +0,14 | | 1984-10 | 1985-02 | −0,71 |
| 1960-03 | 1963-04 | −0,38 | | 1995-08 | 1996-04 | +0,00 |
| 1966-05 | 1966-07 | +0,20 | | 2018-11 | 2019-12 | −1,34 |
| 1970-02 | 1970-05 | +0,20 | | 2022-03 | 2022-04 | +0,37 |
| 1973-09 | 1974-01 | −0,15 | | 2022-05 | 2022-12 | +0,47 |
| **1974-02** | **1974-03** | **+0,09** | | 2023-05 | 2023-06 | −0,02 |
| 1979-06 | 1979-08 | −0,03 | | **2025-04** | **2025-06** | **−0,03** |

Inom domperioden har V3 en annan allokering än V2 i två episoder (12 månader):

- **1974 (1974-04 till 1974-06):** V2 läker sprickan som startar 1974-02 redan i 1974-03 och tar tillbaka aktier inför fallet under 1974. V3 väntar till 1975-03, eftersom Baa-räntan ligger 0,09 pp över startnivån. **Hela skillnaden i skydd mellan V2 och V3 avgörs alltså av 9 räntepunkter i en enda månad.**
- **2022–23 (2022-05 och 2023-01 till 2023-09):** Baa-räntan steg kraftigt under 2022 (+0,37 och +0,47 pp över startnivån när V2 läker). V3 ligger därför kvar i *Spricka* som H, fram till 2023-09. Det förklarar varför V3 är något sämre än V2 efter 1998 (−0,23 mot −0,08 pp per år mot H). Här gjorde villkoret det det var tänkt att göra, att hålla modellen ute när lånekostnaden stiger, men det kostade avkastning.

I den pågående episoden läker V3 i 2025-06 (datamånad), med Baa-räntan 0,03 pp under startnivån. Även den marginalen är mycket liten.

## Varför V4 misslyckas

V4 läker den första sprickan 1973–74 via F i 1974-01. Den nya sprickan i 1974-02 räknas då som kvarstående stress och blockeras, eftersom spreaden inte har stigit 0,4 pp från läget efter läkningen. V4 ligger därför kvar i aktier genom hela fallet under 1974. Den andra vågen 1974 var verklig, inte en rest av den första. Regeln om ny händelse blockerar också 1979-11 och 2020-02. Kravet på en ny ökning på 0,4 pp efter läkning är för trögt när en kris kommer i två steg.

## Tolkning (bedömning, inte dom)

- V3 är den första läkningsvarianten som håller skyddet på domperioden. Det stöder granskningens tanke att återinträde kräver mer än att spreaden faller.
- Beviset är svagt, av tre skäl som förregistreringen angav i förväg och som utfallet bekräftar:
  1. Skyddsvinsten mot V2 hänger på en enda episod (1974) och en marginal på 0,09 pp. Det andra tillfället där villkoret binder (2022–23) kostade avkastning. Villkoret Y ≤ Y0 formulerades med kännedom om att 1973–74 fällde V1 och V2. Det går inte att skilja en ekonomisk mekanism från anpassning när utfallet avgörs av en enda månad.
  2. Vinsten ligger helt före 1998. Efter 1998 är V3 något sämre än H.
  3. p-värdet klarar inte familjens gräns.
- V4 visar att granskningens andra idé, att skilja kvarstående stress från ny stress, inte fungerar i den enkla form som prövades. Den tar bort skyddet i en kris som kommer i två steg.
- Enligt förregistreringen var detta den sista prövningen av läkningsregeln på historiken. Därefter återstår bara framåtspårning. Om V3 ska följas framåt på papper, som T28, är ett beslut för användaren. Det följer inte av domen.
