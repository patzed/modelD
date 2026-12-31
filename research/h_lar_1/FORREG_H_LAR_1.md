# H-LAR-1: riskmotorn som lär sig. Förregistrering
Låst innan någon modell har tränats på riktiga data och innan någon gissning har jämförts med riktiga utfall. Skuggläge: motorn säljer inget och ändrar inget i 8.3.

## Frågan
Ägaren bad den 31 december 2026 att QUORUM tränas så att den blir bättre och bättre, på så hög upplösning som möjligt: tick så långt det går, därefter dagsdata med högsta och lägsta, därefter bara stängningskurser.

Vikter på de befintliga larmen är redan prövade och gav inget (H-VIKT-1, QUORUM 0.3, H-CLAUDE1-FORM-1). Där finns bara ett tiotal kriser att lära av. Kurser finns för hundratusentals dagar. Därför tränas här något annat: **hur stora rörelser och fall som väntar nästa dag, vecka och månad.**

## Datatrappan
| Steg | Mått på dagens rörelse | Marknader | Från |
|---|---|---|---|
| T | Daglig volatilitet räknad på alla affärer (QMLE, Risk Lab, Chicago), plus nattens rörelse | 36 börsfonder i USA; även S&P 500, Dow Jones, Nasdaq-100 och Russell 2000 | 1996 |
| T | Daglig realiserad varians ur Oxford-Mans bibliotek (R-paketen highfrequency 0.5.2 och dccmidas) | Nasdaq 2000–2020, London 1997–2020, Paris 1996–2009, Dow Jones 1996–1997 | 1996 |
| H | Natt² + Garman-Klass på öppning, högsta, lägsta, stängning | 32 börsindex, 36 fonder | 1962 (S&P 500), 1979 (Toronto), 1984–2016 (övriga) |
| C | Kvadrerad dagsavkastning | samma | 1928 (S&P 500), 1965 (Tokyo), 1990 (Stockholm) |

Varje dag använder det finaste mått som finns. Måttens nivå rättas mot kvadrerade avkastningar med enbart förfluten tid. De första 250 dagarna per källa räknas som omätta.

**Tick betyder här dagliga mått som någon annan har räknat på alla affärer, inte affärerna själva.** Risk Labs villkor tillåter forskning men inte investering. Måtten används därför bara i provet, aldrig i en motor som körs löpande. Struket före låsningen: bvhar, realizedLibrary och DJIRM ligger en dag tidigt i sommartid och hade gett en glimt av morgondagen; tvReg (S&P 500 från 1990) har fel nivå. Dukascopys villkor förbjuder automatisk hämtning, ZBW har en robotspärr och VOLARE kräver konto; inget är hämtat därifrån.

## Motorn
Mål: genomsnittlig daglig varians 1, 5 och 21 handelsdagar framåt, delad med marknadens egen långtidsnivå. Alla marknader tränas i samma modell.
Uppsättningar: **C** (bara stängning, 17 tal), **H** (C + högsta/lägsta, 26), **T** (H + tick, 35), **TV** (T + VIX, 38). C, H, T och TV har samma facit i träningen: dagens finaste mått. **HV** (H + VIX, 29) är motorn.
Kandidater: loglinjär gammaregression och gradientboostade träd, var och en med halveringstid 5 och 20 år för gamla dagar. Noggrannare uppmätta dagar väger tyngre. Kandidaterna blandas med vikter som varje dag lärs av deras färdiga facit (halveringstid 250 dagar). Motorns vikter lärs av dess egna facit, utan tick.
Falldelen i P5 och P6-tabellens varningar är medelvärdet av en logistisk regression och gradientboostade träd, båda med 20 års halveringstid. Den ser också marknadens långtidsnivå, eftersom fallet är ett bestämt antal procent.
Träning: om vid varje årsskifte 2005–2026, bara på mål som var färdigmätta före årsskiftet. Gissningarna året efter är alltid på osedda dagar.
Allt som matas in är känt när den egna börsen stänger. Utanför USA används världsläget och VIX från dagen före. I USA används samma dags VIX, som stänger 15 minuter efter aktierna.
**Motorn i P3–P6 är HV och tränas helt utan tick**, varken som indata eller som mål. Den bygger bara på Yahoos dagsdata och kan därför köras löpande. Tickmåtten används i P1, i uppsättningarna T och TV och som facit där de finns.

## Sex huvudprov, Holm-rättade tillsammans
| | Påstående | Mått | Minst |
|---|---|---|---|
| P1 | Tick ger bättre gissningar än högsta/lägsta | T mot H, fonderna, dagar med tick | 1 % |
| P2 | Högsta/lägsta ger bättre än bara stängning | H mot C, börsindexen, dagar med högsta/lägsta | 1 % |
| P3 | Träning slår den bästa enkla standarden | HV mot den av EWMA 0,94, GJR-GARCH, HAR och log-HAR som i efterhand visar sig bäst, börsindexen. Alla får samma dagsdata. HAR och log-HAR lär bara av dagar med högsta/lägsta när det finns minst 500 | 1 % |
| P4 | Fortsatt träning hjälper | HV omtränad varje år mot HV fryst vid slutet av 2004, båda med lärda vikter, börsindexen | 1 % |
| P5 | Motorn varnar **före** fall | Sannolikheten för minst 10 % fall inom 21 dagar, bara dagar då börsen är inom 5 % från årshögsta. Mot marknadens egen andel av tidigare sådana dagar, hela historien, krympt mot alla börsers andel med 500 dagars tyngd. Logaritmisk poäng | 1 % |
| P6 | Motorn är värd pengar | Extra andel 100–150 % efter gissad risk mot fast extra andel med samma medel, 19 börser | 0,25 procentenheter per år |

P1–P4: relativ förbättring i QLIKE, medel av de tre horisonterna, alla marknadsdagar 2005–2026. Osäkerhet: cirkulär blockbootstrap över datum med två blocklängder, 63 och 252 dagar (P5: 126 och 252), 10 000 dragningar vardera, ensidigt p. Det sämsta av de två gäller, både för p och för intervallet.
P6: andelen är 1,25 · 0,8 · långtidsnivå / gissad rörelse på 21 dagar, aldrig under 100 % och aldrig över 150 %. Beslut sista handelsdagen i veckan, affär vid nästa dags stängning, ändring först vid 0,10. Avgift 0,1 % av det omsatta, lån till USA:s statsskuldväxelränta + 0,5 procentenheter i alla länder.

**Dom.** STÖD: Holm-rättat p under 0,05, effekt minst "Minst" och rätt riktning även i den sista perioden från 2022-07-01. För P6 dessutom att det djupaste fallet i medel inte blir mer än 2 procentenheter djupare. EJ STÖD: effekten är noll eller negativ, eller hela 95 %-intervallet ligger under "Minst". Annars OAVGJORT.

## Bisaker, utan dom
Varje horisont, år och marknad för sig. Samma jämförelser mot vanliga kvadrerade avkastningar. Tick på själva S&P 500. VIX värde. Motorn mot VIX för S&P 500. Lärda vikter mot lika vikter. Hur en modell åldras. Fel mot antal år och antal marknader i träningen. Varning alla dagar, bara S&P 500, med tick, och för fall på minst 20 % inom ett år. Hur ofta en varning följs av ett fall. Tabell med köp och behåll, fast extra andel, motorns extra andel, 8.3 och 8.3 med extra andel.

## Vad jag vet i förväg
- Ur litteraturen: P1–P4 brukar hålla på liknande data. De är alltså ingen överraskning om de håller.
- P5 och P6 är de osäkra och de som avgör nyttan. H-VIKT-1 såg fall medan de pågick men inte före. H-DAG-1, publicerat i dag, fann inte heller toppen i räntor, kredit eller nyheter dag för dag.
- P6 är tredje försöket i gruppen att styra hävstång efter läge. De två tidigare misslyckades (CLAUDE-1 v1 och v2).
- Innan låsningen har jag bara sett täckning, medelnivåer, självprov på påhittade marknader och en datumkontroll. Den räknade sambandet mellan tickmåttet och högsta/lägsta i tio serier: 0,86–0,96 samma dag och 0,41–0,78 en dag före eller efter. Tidtagning gjordes med blandade mål. En separat granskare läste koden före låsningen och hittade åtta fel. Jag hittade sedan två dataserier till med fel datum. Allt är rättat: fyra dataserier med fel datum eller nivå, en för svag jämförelse i P5, falldelen såg inte marknadens nivå, HAR hade en nackdel, P4 blandade in vikterna, motorns vikter lärdes av tick och fondernas utdelningar såg ut som fall. Granskaren råkade se antalet falldagar för fonderna, inga gissningar.

## Kända svagheter
- Kurserna är hämtade i dag, inte som de såg ut då. Trasiga dagar kapas vid 400 gånger marknadens långtidsnivå.
- Fonderna handlas i USA:s tid. EWD är Sverige sett från New York, inte Stockholmsbörsen.
- Tickmåttet slutar 2026-10-09. London, Paris och Nasdaq har tick bara delar av tiden, övriga börser utanför USA aldrig.
- Marknaderna är valda för att de finns i dag.
- P6 använder amerikansk ränta överallt och bortser från skatt.
- Bara ett fåtal skilda fall ryms i P5. OAVGJORT är ett troligt och giltigt svar.

## Regel som inte ändras
Ett nej i P5 eller P6 betyder att motorn inte används till att gå ur eller öka. Prisdrivna säljregler är uteslutna av ägaren; motorn får därför aldrig sänka under 100 %.
