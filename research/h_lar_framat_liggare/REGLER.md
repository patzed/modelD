# Liggare för H-LAR-FRAMAT-1: de gissningar som sparades först

Låst 2026-12-31, före den första riktiga månadskörningen. Den låsta förregistreringen i `../h_lar_framat_1/` ändras inte.

## Varför
`framat.py` räknar om alla gissningar varje månad, och domen i februari 2029 räknas på kurser som hämtas då. Koden är låst och tränar bara på det som var färdigmätt före varje månad, så modellen kan inte titta framåt. Men Yahoo kan ha ändrat gamla kurser under tiden. Domen är därför ett **efterhandsprov med låst kod, inte ett realtidsprov**, och ska märkas så. Liggaren visar om svaret står sig med de gissningar som sparades först.

## Det som sparas samma dag som varje månadskörning
| Fil | Innehåll | Var |
|---|---|---|
| `_manad.tar.gz` | Alla gissningar hittills, poäng och loggar | Drive |
| `_femminuter.tar.gz` | Femminuterskurserna | Drive |
| `_kurser.tar.xz` | Hela hämtningen från Yahoo, så att gissningarna går att göra om | Se nedan. Delas inte öppet |
| `_kvitto.json` | Tid för hämtning, körning och kvitto, kodversion, hash för varje paket och prisserie, saknade serier | Drive och `kvitton/` här |

**Råkurserna** är ungefär 8 MB per månad, och kopplingen till Drive tar bara emot 7,5 MB per fil. Tills ägaren har valt hur de ska sparas finns bara hashen för varje prisserie, i kvittot. Liggaren fungerar utan dem, men då går gissningarna inte att göra om exakt.

Inget paket ändras, skrivs över eller tas bort. Filens skapelsetid i Drive och tiden för överföringen till GitHub är två klockor som koden inte styr.

## Tre klasser
För varje index, dag och horisont, efter när gissningen först sparades:
- **Före:** körningen var klar innan börsen öppnade nästa vardag. Bara de här gissningarna är gjorda i realtid.
- **Pågående:** facitperioden hade börjat men var inte slut.
- **Efter:** facit fanns redan. Gissningen är rekonstruerad med låst kod.

Motorn körs en gång i månaden. Ungefär en dag per månad blir därför "före". De flesta månadsgissningarna blir "pågående" och de flesta endagsgissningarna "efter".

## Vid domarna i februari 2028 och februari 2029
`forst_sparade.py` redovisar fyra saker bredvid den låsta domen:
1. Det låsta domprogrammet en gång till, på de först sparade gissningarna med samma facit.
2. Effekten för varje klass och horisont, utan dom.
3. Hur mycket gissningarna har flyttat sig från först sparade till slutfilen.
4. Luckor: missade månader, dagar som aldrig sparades och paket som inte stämmer med sitt kvitto.

**Regel:** den låsta domen gäller. Blir någon dom en annan på de först sparade gissningarna redovisas den som "håller inte på de först sparade gissningarna". Bara klassen "före" får kallas prövad i realtid.

## Luckor
En missad månad räknas om i efterhand och hamnar då i "pågående" eller "efter". Ett paket som inte stämmer med sitt kvitto används inte. Saknas kvittot används paketet, men det anges.

## Kontroll före låsningen
`sjalvtest_liggare.py` prövar programmet på påhittade paket med känt svar: klasserna, en missad månad, ett ändrat paket, att den först sparade gissningen gäller och att domarna blir exakt desamma när inget skiljer. Koden är min egen och är inte granskad av någon annan.
