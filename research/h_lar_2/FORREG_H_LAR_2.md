# H-LAR-2: riskmotorn får ny information. Förregistrering
Låst innan någon modell har tränats på de nya källorna i riktiga data och innan någon av dem har jämförts med utfall. Skuggläge: motorn säljer inget och ändrar inget i 8.3.

## Varför
H-LAR-1 visade att mer av samma kursdata knappt gör motorn bättre: felet planar ut efter 10–20 år, och en modell fryst 2004 var nästan lika bra som en som tränats om varje år. Ska den bli bättre behöver den veta något nytt. Här får den det.

## Ny information, allt från Yahoos dagsdata
| Grupp | Källor | Från |
|---|---|---|
| Räntor | USA:s tioårsränta, skillnaden mot tremånadersräntan | 1962 |
| Kredit | Fonderna HYG (hög risk), LQD (låg risk) och EMB (tillväxtländer) mot statsobligationer (IEF) | 2002–2007 |
| Valutor | Dollarindex, yen, australisk dollar mot yen | 1971, 1996, 2003 |
| Råvaror | Olja, guld, koppar | 2000 |
| Optioner | VIX för tre månader och nio dagar mot vanlig VIX, VXN mot VIX, VVIX, SKEW, MOVE (räntornas VIX), OVX (oljans VIX) | 1990–2011 |

Tio källor beskrivs med riktning på 5 och 15 dagar och oro mot egen långtidsnivå. Åtta beskrivs med läge mot eget långt medel och veckans ändring. Det blir 46 nya tal.
- **Fördröjning:** alla börser, även USA, ser bara källor daterade före dagen. Yahoo daterar yen och australisk dollar mot yen en dag sent från augusti 2010. De datumen rättas inte, så de två syns två dagar sent.
- **Saknade värden:** ett tal är 0, alltså normalt läge, de första 250 dagarna för en källa och när senaste värdet är äldre än sju dagar.
- **Kapning:** dagsrörelser kapas vid 30 % och vid åtta normala dagsrörelser. Talen kapas vid ±6.

## Utmanaren och kontrollen
**Utmanaren** är motorn HV ur H-LAR-1 med fyra delmodeller till som också ser de nya talen. De nya talen är lika för alla börser samma dag och ger därför få oberoende dagar. De krymps därför hårdare i de linjära modellerna (1,0 mot 0,001), och de nya träden får inga löv under 4 000 rader och ser 30 % av talen i varje delning. De fyra gamla delmodellerna är kvar, och vikterna lärs av färdiga facit. Falldelen är medelvärdet av de två gamla modellerna och två nya.

**Kontrollen** har exakt samma delmodeller och inställningar men saknar de 46 nya talen. Fler delmodeller i ett medelvärde kan bli bättre utan att veta något nytt. Skillnaden mellan utmanaren och kontrollen är därför det som informationen ger.

Träning vid varje årsskifte 2010–2026, bara på mål färdigmätta före årsskiftet. Båda börjar med lika vikter 2010.

## Två prov, Holm-rättade tillsammans
| | Påstående | Jämförelse | Minst |
|---|---|---|---|
| N1 | Ny information ger bättre gissningar | Utmanaren mot kontrollen, 32 börsindex 2010–2026, medel av 1, 5 och 21 dagar | 1 % |
| N2 | Den varnar bättre **före** fall | Sannolikheten för minst 10 % fall inom 21 dagar, bara dagar inom 5 % från årshögsta, utmanaren mot kontrollen | 1 % |

Mått, osäkerhet (det sämsta av två blocklängder), kravet på perioden från juli 2022 och domregel är de i H-LAR-1, med samma kod.

## Vad som händer sedan
- **N1 STÖD:** utmanaren går vidare till H-LAR-FRAMAT-1 och prövas mot motorn på helt nya dagar från 2027. Den tar bara över enligt bytesregeln där: minst 250 nya handelsdagar, minst 1 % bättre och p under 0,05.
- **Annars** slutar spåret, och motorn körs vidare utan de nya källorna.
- Inget av proven ger en köp- eller säljregel. Fler varianter på samma historia görs inte.

## Bisaker, utan dom
Utmanaren och kontrollen mot motorn som körs i dag. Varningen mot marknadens egen tidigare andel, nära toppen, alla dagar och för S&P 500. Det är samma fråga som P5 i H-LAR-1, som blev OAVGJORT, och den får därför ingen ny dom här. Grupp för grupp med bara den linjära modellen. Mot vanliga kvadrerade avkastningar. Per horisont, år och marknad. Fonderna. S&P 500. Vikten på de nya delmodellerna.

## Granskning före låsningen
En separat granskningsagent i samma session försökte fälla provet. Den fann ingen läcka och inget räknefel, och räknade om alla 46 tal ur råfilerna. Tre fynd ändrade provet:
1. Varningsprovet kunde få STÖD bara av att utmanaren hade fler delmodeller. Kontrollen infördes.
2. Krympningen 0,03 lät värdelösa tal störa den linjära modellen. I påhittade världar kostade det 12–23 % fel på 21 dagar, mot 2–3 % med 1,0. Den höjdes till 1,0.
3. Ett tredje prov ställde samma fråga som P5 och var för lätt att klara. Det blev en bisak.

Allt detta är prövat på påhittade data. Det är inte en oberoende granskning.

## Vad jag vet i förväg
- Jag har sett alla resultat i H-LAR-1, som gäller samma dagar. Av de nya källorna har jag bara sett täckning, skala, största hopp och hur de är daterade mot varandra.
- H-DAG-1, en annan session i dag, fann att räntor, kredit och nyheter inte syns i förväg vid toppen. Jag väntar mig därför en liten förbättring i N1 och OAVGJORT i N2. Sedan 2010 finns bara ungefär tolv breda fall.

## Kända svagheter
- Kurserna är hämtade i dag från Yahoo, som är reservkälla i QUORUM:s dataregler. Källorna finns för att de fortfarande noteras.
- Kredit- och optionskällorna har bara några års historia när provet börjar 2010.
- SKEW började publiceras i februari 2011 och VVIX 2012. Äldre värden är räknade i efterhand av börsen Cboe. Detsamma gäller troligen niodagars-VIX. Cboe föreslog 2026 att räkna om SKEW:s historia, så gamla värden kan ändras.
- Yahoos yenkurs har ett trasigt värde den 8 december 2008. Det rättas inte men dämpas av kapningen.
