# Liggare för H-LAR-FRAMAT-1: de gissningar som sparades först

Version 1.1, låst 2027-01-01. Version 1.0 låstes 2026-12-31. Båda är låsta före den första riktiga månadskörningen. Den låsta förregistreringen i `../h_lar_framat_1/` ändras inte.

## Varför
`framat.py` räknar om alla gissningar varje månad, och domen i februari 2029 räknas på kurser som hämtas då. Koden är låst och tränar bara på det som var färdigmätt före varje månad, så modellen kan inte titta framåt. Men Yahoo kan ha ändrat gamla kurser under tiden. Domen är därför ett **efterhandsprov med låst kod, inte ett realtidsprov**, och ska märkas så. Liggaren visar om svaret står sig med de gissningar som sparades först.

## Det som sparas samma dag som varje månadskörning
| Fil | Innehåll | Var |
|---|---|---|
| `_manad.tar.gz` | Alla gissningar hittills, poäng och loggar | Drive |
| `_femminuter.tar.gz` | Femminuterskurserna | Drive |
| `_kurser.tar.xz.del1` och `.del2` | Hela hämtningen från Yahoo, så att gissningarna går att göra om | Drive, delas inte öppet |
| `_kvitto.json` | Tid för hämtning, körning och kvitto, kodversion, hash för varje paket och prisserie, saknade serier | Drive och `kvitton/` här |

**Råkurserna** är ungefär 8 MB per månad, och kopplingen till Drive tar högst 7,5 MB per fil. `kvitto.py` delar därför filen i två delar. Ägaren godkände det den 1 januari 2027. Sätt ihop dem med `cat <namn>.del1 <namn>.del2 > <namn>`. Hashen ska vara den som står i kvittot.

Inget paket ändras, skrivs över eller tas bort. Filens skapelsetid i Drive och tiden för överföringen till GitHub är två klockor som koden inte styr.

## Tre klasser
För varje index, dag och horisont, efter när gissningen först sparades:
- **Före:** körningen var klar innan börsen öppnade nästa vardag, enligt motorns egen klocka.
- **Pågående:** facitperioden hade börjat men var inte slut.
- **Efter:** facit fanns redan. Gissningen är rekonstruerad med låst kod.

**Belagd** är en gissning i klassen före om också Drives klocka ligger före öppningen och paketet stämmer med sitt kvitto. Drives klocka är den senare av filens skapelsetid och ändringstid, hämtad från Drive vid domen (`drive.csv`). Saknas den är ingen gissning belagd.

Motorn körs en gång i månaden. Ungefär en dag per månad blir därför "före". De flesta månadsgissningarna blir "pågående" och de flesta endagsgissningarna "efter".

## Vid domarna i februari 2028 och februari 2029
`forst_sparade.py` redovisar fyra saker bredvid den låsta domen:
1. Det låsta domprogrammet en gång till, på de först sparade gissningarna med samma facit.
2. Effekten för varje klass och horisont, utan dom.
3. Hur mycket gissningarna har flyttat sig från först sparade till slutfilen.
4. Luckor: månader utan användbart paket, dagar som aldrig sparades och paket som inte gick att använda, med skälet.

**Regel:** den låsta domen gäller. Blir någon dom en annan på de först sparade gissningarna redovisas den som "håller inte på de först sparade gissningarna". Bara belagda gissningar får kallas prövade i realtid. Går inget sparat paket att använda är jämförelsen "EJ BEDÖMBAR". Den låsta domen räknas ändå.

## Luckor
En missad månad räknas om i efterhand och hamnar då i "pågående" eller "efter". Ett paket som inte stämmer med sitt kvitto, eller som är trasigt, används inte. Saknas kvittot används paketet, men det anges och gissningarna är inte belagda.

## Kontroll före låsningen
`sjalvtest_liggare.py` prövar programmet på påhittade paket med känt svar: klasserna, Drives klocka, en missad månad, ändrade och trasiga paket, att den först sparade gissningen gäller och att domarna blir exakt desamma när inget skiljer. Version 1.0 kördes även av Muse och ChatGPT.

## Ändrat i version 1.1
Muse och ChatGPT hittade tre brister i version 1.0 den 31 december:
1. Klassen före byggde bara på motorns egen klocka. Nu redovisas också vad Drives klocka styrker.
2. Programmet stannade om inget paket gick att använda. Nu blir svaret "EJ BEDÖMBAR".
3. Programmet stannade på ett trasigt paket, eftersom hashen kontrollerades först efter läsningen. Nu kontrolleras den före, och paketet redovisas som en lucka.

Dessutom delas råkurserna i två delar. Klasserna, den låsta domen och regeln för jämförelsen är desamma.
