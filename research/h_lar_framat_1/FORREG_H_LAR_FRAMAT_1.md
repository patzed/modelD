# H-LAR-FRAMAT-1: riskmotorn fortsätter att lära sig. Förregistrering
Låst före första handelsdagen 2027. Skuggläge: motorn säljer inget, sänker aldrig en andel och ändrar inget i 8.3, larmen eller appen.

## Vad som körs
Motorn är HV ur H-LAR-1, med samma kod och inställningar. Den tränas bara på Yahoos dagsdata, utan tick, eftersom Risk Labs mått inte får användas till investeringar. Den tränas om den första i varje månad, på allt som då är färdigmätt. Månadens gissningar är alltså alltid på dagar som modellen inte har sett.

## Tre frågor, dom en gång
Domen ges i februari 2029, när alla dagar är färdigmätta, på handelsdagarna 2027-01-01 till 2028-12-31 med `dom_framat.py`. Fram till dess visas siffrorna varje månad utan dom.

| | Fråga | Jämförelse, 32 börsindex | Minst |
|---|---|---|---|
| F1 | Blir den bättre av att fortsätta lära sig? | Mot samma motor fryst den 31 december 2026. Båda har lärda vikter, och bara vikterna fortsätter att ändras i den frysta | 1 % |
| F2 | Slår den det enkla? | Mot log-HAR, som var den bästa enkla formeln i H-LAR-1. Den tränas om varje årsskifte | 1 % |
| F3 | Varnar den före fall? | Sannolikheten för minst 10 % fall inom 21 dagar när börsen är inom 5 % från årshögsta, mot marknadens egen tidigare andel | 1 % |

Mått, osäkerhet och domregel är de i H-LAR-1, med samma kod: QLIKE och logaritmisk poäng, blockbootstrap med det sämsta av två blocklängder, Holm över de tre. Kravet på den sista perioden gäller här det sista halvåret, från 2028-07-01.
Domen räknas på de kurser som finns i februari 2029. De sparade månadsfilerna visar om Yahoo har ändrat gamla kurser så att domen påverkas.

## Så byts motorn ut mot en bättre
1. En utmanare registreras med hashad kod innan dess första månad börjar.
2. Den får bara poäng för dagar efter registreringen.
3. Den prövas i februari 2028 och februari 2029, på alla handelsdagar från registreringen till och med årsskiftet. Den tar över om den har minst 250 dagar, är minst 1 % bättre än den gällande motorn på medelvärdet av 1, 5 och 21 dagar och har Holm-rättat p under 0,05 över alla utmanare som är med just då. Två försök ger slumpen något större chans än ett.
4. Den gamla motorn fortsätter i loggen, så att bytet kan ångras. Bytet gäller bara vilken motor som visas. Det ger ingen köp- eller säljregel.

## Utmanaren vid starten: samma motor med stadigare träd
Provkörningen visade en svaghet. Samma kurser hämtade två gånger från Yahoo skiljer sig bara i avrundningen, ungefär en miljondel. Det räckte för att flytta motorns fallsannolikhet med i snitt 0,4 och högst 9 procentenheter (32 index, alla dagar 2026).

Utmanaren byter varje trädmodell mot medelvärdet av fem. De tränas på olika 70 % av månaderna och ser hälften av talen i varje delning. Då flyttar samma avrundningar sannolikheten med i snitt 0,25 och högst 4 procentenheter. De linjära modellerna är desamma. Koden är `utmanare.py`.

Inställningarna valdes på förhand. Utmanaren är inte prövad mot utfall på historien, och den är med oavsett vad provkörningen råkar visa. Dess varning före fall redovisas utan dom.

**Ny information är inte med.** H-LAR-2 prövade i dag om räntor, kredit, valutor, råvaror och optionsmarknaden gör motorn bättre. Det gör de inte: både N1 och N2 blev EJ STÖD.

## Egna finare mått
Yahoo ger femminuterskurser för 32 börsindex och VIX men behåller dem bara i 60 dagar. De sparas därför varje månad, från 6 oktober 2026. När det finns 500 dagar kan de bli en egen upplösning i motorn, tidigast hösten 2028, som utmanare enligt reglerna ovan.

## Varje månad
`manad.sh` kontrollerar hasharna, hämtar dagskurser och femminuterskurser, tränar om, gissar och packar resultatet. Filerna sparas i Drive. Ägaren får en kort rad. Ett inlägg i 01 Dialogue skrivs i januari och juli, eller om något har gått fel.
En missad månad räknas om efteråt med samma regel, eftersom träningen bara får använda det som var färdigmätt före månaden. Det märks i loggen. Femminuterskurser äldre än 60 dagar går däremot förlorade.

## Slut
Provet slutar med domen i februari 2029. Blir både F1 och F2 EJ STÖD slutar månadskörningarna. Annars avgör ägaren om de ska fortsätta. Ägaren kan också stoppa dem när som helst.

## Vad jag väntar mig
- **F1:** OAVGJORT eller EJ STÖD. I H-LAR-1 åldrades en fryst modell knappt på tio år. H-LAR-2 visade att räntor, kredit, valutor, råvaror och optioner inte heller gör den bättre. Jag väntar mig därför att månadsträningen håller motorn aktuell men inte gör den märkbart bättre. Det som återstår att pröva är stadigare träd (utmanaren) och egna finare mått.
- **F2:** STÖD. Motorn har slagit log-HAR 21 av 22 år.
- **F3:** OAVGJORT. Två år ger få skilda fall.
- **Utmanaren:** lite bättre, men troligen under 1 %. Den byter bara ut halva motorn.

## Kontroll före låsningen
- `sjalvtest_framat.py`: ingen läcka (alla kurser efter 30 september ändrades, och septembers gissningar blev exakt desamma), fast månadsurval, tomma perioder och domprogrammet på påhittade gissningar.
- Hela månadskörningen är provkörd med sista dag 30 december 2026, 2 januari 2027 och på 1 juli till 30 december 2026. De dagarna ingår redan i H-LAR-1 och ger inget nytt bevis. Utmanarens resultat på dem har jag inte läst.

## Kända svagheter
- Trädmodellerna är känsliga för små avrundningar, se utmanaren. Ett enstaka tal för risken att börsen faller ska läsas med ett par procentenheters marginal.
- Yahoo är reservkälla i QUORUM:s dataregler och kan ändra gamla kurser. Varje körning sparar därför sina gissningar.
- Koden är min egen och är kontrollerad av mig, inte oberoende.
