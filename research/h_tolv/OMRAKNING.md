# H-TOLV-1: beskrivning för en oberoende omräkning

Skriven före körningen. Den som räknar om får den här beskrivningen, indatafilerna och de låsta reglerna, men inte motorns kod och inte resultatet förrän den egna dagserien är sparad.

## Indata (ur paketet)
- `in/doser.csv`: doser för de tretton som redan har rang (väljaren v1.4). `in/doser_nya.csv`: doser för de nya måtten. Kolumner: `axel, fran, dos, period_slut, klocka`.
- `in/nya_axlar.csv`: ett mått per rad (kallas axel): tillstånd, tecken, median, p10, p90, högsta ålder, avdrag, orsak, `villkorad`, `noll_galler`.
- `prov/fenomen.csv` och provserierna. `bas/valjare_dag_id.csv.gz`: v1.4:s dagserie, med de trettons effekt, spann och status.

## 1. Fenomenprovet
För varje axel med tal i `nya_axlar.csv` och en provserie i `fenomen.csv`:
1. Datera dosen efter `period_slut`. Har raden i `fenomen.csv` ett tal i `flytta_manader` läggs så många kalendermånader till först (31 mars blir 30 april). Provserien flyttas inte. Ta medelvärdet per period i den frekvens som anges (Q kvartal, Y år). Gör likadant med provserien.
2. Är formen `forandring`: ta skillnaden mot föregående period på dosen, i en obruten periodkalender (saknas en period blir skillnaden tom). Provserien ändras inte. Tomma doser tas bort före medelvärdet i steg 1.
3. Behåll perioder där båda finns, från `fran` till `till`. Är de färre än 20 blir domen EJ PROVBAR. Det blir den också för ett mått med tal men utan provserie.
4. Avrunda periodvärdena till tolv decimaler, så att avrundningsbrus inte skiljer lika värden åt. Räkna rangkorrelationen (medelrang vid lika värden) gånger det väntade tecknet.
5. Förskjut dosen cirkulärt med k = m, m + 1, …, n − m perioder (båda ändarna med), där m är två år (8 kvartal, 24 månader) och fyra år för årsdata. p = (1 + antal förskjutningar med minst lika hög korrelation) / (1 + antal förskjutningar).
6. Holm över alla prövade axlar. STODD: positiv korrelation och Holm-p högst 0,05. SVAG: positiv och ojusterat p högst 0,10. Annars EJ STODD.
7. För rader med `flytta_manader` över noll: räkna även korrelation och p utan flytt. Det redovisas i `utan_flytt` i domar.json men ger ingen egen dom och ingår inte i Holm.

## 2. Dosen en viss dag
Dagarna är exakt de datum som finns i v1.4:s dagserie, 1970-01-01 till 2026-12-24. Dosen är senaste raden med `fran` högst dagens datum. Åldern räknas från `fran`. Är raden äldre än `hogsta_alder_dagar` dagar, eller tom, saknas dosen den dagen (exakt högsta ålder gäller fortfarande). Det gäller även när en äldre rad hade ett värde.

## 3. Effekten
- Brutto = median × dos. Avdraget är summan av de tillstånd som står i `avdrag`, var och ett med storleken på sin egen effekt samma dag (redan efter egna avdrag). Saknad effekt räknas som noll i avdraget. Effekt = tecken × max(brutto − avdrag, 0).
- Räkna axlarna i tabellens ordning, eftersom H drar av J. Motorn räknar med oavrundade tal även för de tretton. Omräkningen har bara v1.4:s publicerade effekter med fyra decimaler. Skillnader på högst 0,0002 är därför väntade, och likaså platsbyten mellan två tillstånd vars effekter skiljer högst 0,0002.
- Spann: samma formel med p10 och p90 i stället för medianen, och med samma avdrag (de andras medianeffekt). De skrivs som undre och övre gräns med tecken. Är gränsen negativ dras inget av, och effekten går då åt andra hållet.
- Har ett tillstånd två axlar gäller den med störst effekt den dagen.

## 4. Status
- **RATED**: effekten är skild från noll. **INACTIVE_BASELINE**: dosen är uppmätt till noll. **CONDITIONAL_ZERO**: dosen slår ut men allt är redan avdraget. **UNKNOWN**: annars.
- **Bara kandidat:** en axel som är EJ STODD, eller har `villkorad` = 1, ger ingen effekt i listan. Den dras inte heller av någon annanstans. EJ PROVBAR med `villkorad` = 0 räknas som godkänd.
- Ett tillstånd som bara har kandidataxlar, eller axlar utan tal, är UNKNOWN alla dagar, även vid noll dos. Undantag: `noll_galler` = 1 och dosen exakt noll ger INACTIVE_BASELINE.
- Har tillståndet också en godkänd axel gäller den. Undantag: är dess effekt noll samma dag som en kandidataxel (brutto minus avdrag skilt från noll) eller en axel utan tal (dos över noll) slår ut, blir tillståndet UNKNOWN. Ett tillstånd kallas alltså aldrig noll när ett annat mått på det slår ut.

## 5. Rang
Alla RATED sorteras efter effektens storlek, störst först, vid lika storlek i listans ordning (ordningen mellan tillstånden inom en dag i v1.4:s dagserie). **Ägarregeln om pandemin:** A sätts först de dagar då axeln `A_MAX` i `in/doser.csv` har värdet 1 (senast kända rad, ingen åldersgräns) och A:s effekt är skild från noll. Den påverkar bara `rank_among_rated`, inte `rank_abs_effect`. De tretton tas direkt ur v1.4:s dagserie. G-FIN tas oförändrad ur v1.4. N finns inte med: 24 tillstånd per dag. Status och rang avgörs före avrundning, så ett tillstånd kan visa 0,0000 och ändå ha en plats.

## 6. Att lämna
Egen dagserie för de nya tillstånden (dag, tillstånd, status, effekt, p10, p90, rang) och domarna i avsnitt 1. Jämför därefter med `dag/valjare_dag_id.csv.gz`: antal celler, antal avvikelser och största skillnad. Avrunda till fyra decimaler.

`p_largest` räknas inte om här. Den ändras även för de tretton, eftersom fler tillstånd kan vara störst, och kan vara över noll för ett tillstånd med effekt noll efter avdrag: osäkerheten i alla tal räknas med.
