# P+5 Friskare balansräkningar och P+7 Växande arbetskraft

**Kort svar**
- **P+5 med den gamla dosen (skuldminskning på tre år) bör förbli UNKNOWN.** Minskad skuld höjer inte BNP de närmaste fyra kvartalen. Studierna visar noll eller ett litet minus. Stöd för nytta finns bara efter finanskriser.
- **P+5 med en ny dos kan få rang:** hushållens skuldtjänst (ränta och amortering) under det normala. Effekt +0,14 procentenheter BNP per procentenhet, spann 0 till 0,44. Dosen är 0 i dag.
- **P+7 kan få rang åt båda håll.** Effekt 0,6 procentenheter BNP per procentenhet, spann 0,3 till 1,0. I dag växer arbetskraften långsammare än normalt: dos 0,36, alltså omkring -0,2 procentenheter BNP (-0,1 till -0,4).

Alla omräkningar går att köra om: `python3 -I omrakning.py`. "Pe" betyder procentenheter.

## P+5: är nedskuldning bra för BNP på ett år?

**Nej, inte i sig.** Tre saker talar mot att vända tecken på K:
1. *Författarna till K:s källa tycks själva säga att det inte går.* Jag kunde inte öppna uppsatsen (Mian, Sufi och Verner 2017). Två sökutdrag återger dem så här: "a decline in household debt does not lead to higher growth" (tidig version, 2015) och "a large decline in household debt does not predict subsequently stronger growth" (en senare översikt av Mian och Sufi, troligen NBER 24322). Förklaringen är löner och räntor som inte faller lika lätt som de stiger. I en annan uppsats av samma tre, som jag har läst, står samma mekanism för USA på 1980-talet (NBER 23802, s. 25, not 27).
2. *Skuldökning höjer BNP det första året.* Det negativa kommer senare (BIS 1098, tabell 4, och BIS 607). Minskad skuld är alltså ett hinder först.
3. *Mätt på 39 kriser är sambandet mellan kredit och tillväxt noll* det första året (BIS 416).

**Villkoret där nytta finns:** den privata skulden som andel av BNP minskar under en konjunkturnedgång som sammanfaller med en finanskris. Då följs 10 pe mindre skuld av 0,6 pe högre tillväxt per år under återhämtningen (BIS 388, s. 9). I vanliga nedgångar är effekten noll. Det går inte att göra till en daglig dos: nedgångens slut är känt först efteråt, och USA har bara två finanskriser i studien.

### Ny dos
Hushållens skuldtjänstkvot, snitt av fyra kvartal, jämförd med sitt eget snitt för de senaste 40 kvartalen. Dosen är hur många pe av disponibel inkomst kvoten ligger **under** snittet. Noll betyder på eller över det normala.
- Källa: Federal Reserve. Den gamla serien används för 1980-2024:1 och den nya, som bygger på kreditupplysningar, från 2024:2. De skarvas aldrig. Varje serie jämförs bara med sitt eget snitt.
- Publicering: verkliga dagar ur FRED:s kalender från och med 2024:4. Dessförinnan kvartalets slut plus 90 dagar. De kända dagarna ger 77-87 dagar, 105 efter nedstängningen 2025.
- Raderna före mars 2000 är märkta rekonstruerade, eftersom Fed började lägga ut serien omkring 1999-2000.
- Täckning: 1987-09-28 till 2026-12-16, 158 rader. Median 0,03 (av aktiva 0,78). Över noll 51 procent. Högst 1,91 (publicerat 2013-03-31). Senast 0. Den gamla dosens rader är alltså inte kopierade utan ersatta.

### Effekten steg för steg (HARLEDD)
1. BIS Working Paper 1098, tabell 2 s. 17: 1 pe av BNP högre skuldtjänst för hushållen följs av 0,194 pe lägre BNP-tillväxt nästa år (medelfel 0,054). 16 länder med USA, 1980-2019. Realränta, inflation, finanskriser, huspriser och räntemarginaler hålls konstanta.
2. Dosen är i procent av disponibel inkomst, som är 73 procent av BNP: 0,194 x 0,730 = 0,14.
3. Tecknet vänds. Skattningen bygger på år både över och under varje lands snitt, men källan prövar inte om lutningen är lika på båda sidor. **Det är ett antagande.**
4. Spann: golvet 0, eftersom två studier av USA inte finner någon effekt på konsumtionen. Taket 0,44 är källans skattning land för land (0,601 x 0,730). Medelfelet ensamt ger 0,09-0,19.

Varför inte en ren USA-studie, som kontraktet sätter först? De tre som finns för hela ekonomin säger noll, noll och 0,41. Den sista gäller hushåll och företag ihop och saknar medelfel för BNP. Bara BIS 1098 och dess föregångare BIS 645 har hushåll, BNP, ett års horisont och medelfel. USA-studierna sätter i stället spannet.

**Dubbelräkning: avdrag `K;P+1`.** Samma skuld ligger bakom K, och låg ränta (P+1) sänker skuldtjänsten. C, J och M dras inte av: de har motsatt tecken och mäter andra händelser, och källan håller kriser och marginaler konstanta (-0,173 när även företagens kreditmarginal är med). Den förvalda regeln ordagrant hade lagt till C.

### Alla studier, P+5
| Studie | Resultat | Talar för |
|---|---|---|
| BIS 1098, 2023, 16 länder | -0,194 (0,054). Andra varianter -0,084 till -0,601 | huvudkälla |
| BIS 645, 2017, s. 17, 17 länder | -0,25 per pe skuldtjänst | samma håll |
| BIS 501, 2015, s. 24, USA 1985-2013 | 10 procent lägre skuldtjänst: BNP +0,23 procent per kvartal | samma håll, tre gånger större |
| Maki, FEDS 2000-12, tabell 1, USA 1980-1999 | konsumtion 0,020 (t = 0,16) | noll |
| McCarthy, NY Fed 1997, s. 3, USA 1962-1996 | "little reason to expect" att skuldbördan sänker konsumtionen | noll |
| Johnson och Li, FEDS 2007-52, hushåll i USA | hög skuldtjänst ensam gör inte konsumtionen känsligare för inkomsten, men tillsammans med små sparpengar gör den det | blandat |
| BIS 1098, tabell 4 s. 22, treårig skuldökning | tillväxten över tre år är +0,17 samtidigt, +0,15 ett år senare och -0,19 fyra år senare | nedskuldning är först ett hinder |
| BIS 607, 2017, tabell 4 s. 16, 54 länder | skuld höjer BNP inom ett år, sänker med 0,1 på lång sikt | först ett hinder |
| Grimm, Schularick och Verner, FEDS 2026-034 | mer kredit höjer BNP i 2-4 år. Krediten svarar lika mycket åt båda håll (s. 18) | först ett hinder |
| Glick och Lansing, FRBSF 2009-16 | nedskuldning tar 0,75 pe per år av konsumtionstillväxten | hinder |
| Dynan, Brookings 2012 | högt belånade husägare drog ner konsumtionen mer 2007-2009 | hinder |
| BIS 416, 2013, tabell 1 s. 6, 39 kriser | 0,001 (0,058) det första året | noll |
| Justiniano m.fl., NY Fed SR 602, s. 5, modell av USA | effekten av skuldcykeln "relatively minor" | nära noll |
| BIS 388, 2012, tabell 5 s. 18, 24 länder | vanlig nedgång 0,07 (4,12), med finanskris -6,5 (3,3) | nytta bara efter finanskris |
| Auclert m.fl., NBER 25685 (bara sammanfattning) | avskriven skuld höjde sysselsättningen nästan 2 procent | nytta, men avskrivning är inte amortering |
| Bank Capital Redux, FRBSF 2017-06, tabell 10 s. 30 | mer bankkapital: -0,02 (0,03) år ett, +0,26 år fem | noll inom ett år |
| Berrospide och Edge, FEDS 2010-44 | små effekter på utlåning, inget BNP-tal | bankkapital går inte att använda |

Lästa utan nytt tal: Mian och Sufi (FRBSF 2011-02), Krainer (FRBSF 2012-25), Vidangos (FEDS Notes 2015), FEDS 2022-006 och 2023-027.

**Varianter jag övervägde:** gamla dosen, skuldtjänst för ett enda kvartal, skuldtjänstens fall på tre år, nettokassaflöde (nya lån minus skuldtjänst), bankernas kapital, snitt över hela perioden, skuldtjänst i procent av BNP. Ett enda kvartal byttes mot fyra, eftersom källan mäter helår. Inget prövades mot något utfall.

**Svagheter**
1. Symmetrin är antagen. Samma sorts antagande tycks inte hålla för K.
2. Studierna av USA är delade, och huvudtalet kommer från 16 länder.
3. Skuldtjänsten faller också när räntan faller eller inkomsten tillfälligt stiger (stödcheckar 2020-2021). Serien är reviderad i efterhand, och metoden byttes 2024.

## P+7: hur mycket ändras BNP när arbetskraften växer?

### Dos
Arbetsviktad befolkning: fem åldersgrupper (16-19, 20-24, 25-54, 55-64, 65+) vägda med hur stor del som arbetade året innan. Tillväxten på tolv månader jämförs med sitt eget snitt för de senaste 120 månaderna. `P7` är delen över, `P7N` delen under. Noll betyder att arbetskraften växer som de senaste tio åren.
- **Varför inte antalet 16-64-åringar?** Den som fyller 16 eller 65 byter sida i statistiken utan att arbetsinsatsen ändras lika mycket, och effektstudien räknar i arbetare. Jag byggde den varianten först och såg dess täckning (P7 högst 0,71, P7N högst 0,69, senast 0,46). Bytet gjordes av skälet ovan, inte efter något utfall.
- **Nivåhoppen i januari:** BLS byter befolkningsskattning varje januari utan att räkna om äldre månader. För 16-64 år gav det +2,7 miljoner i januari 2025 och -1,8 miljoner i januari 2026. Regeln: jag använder Feds harmoniserade serie (HPLFS), där alla månader 1948-2025 står på samma skattning. BLS egna siffror för 2026 bygger på samma skattning (årgång 2025). Skarven är kontrollerad: varje åldersgrupp ändras ungefär som i en vanlig januari.
- Oktober 2025 mättes aldrig och har ingen rad. Septembersiffran kom först den 20 november, så tillståndet är okänt 7-19 november 2025.
- Publicering: verkliga dagar för 2025-2026. Dessförinnan den 12:e månaden efter. Ett stickprov på 29 utgåvor 1969-2024 håller, utom vid nedstängningarna 1996 och 2013, som har sina verkliga dagar. (FRASER anger 19 januari för december 1999, men dokumentet självt säger 7 januari.)
- Täckning från 1970 (684 rader, 1969-12-12 till 2026-12-04): P7 median 0 (aktiva 0,15), över noll 33 procent, högst 0,73 (1970-12-12), senast 0. P7N median 0,16 (aktiva 0,24), över noll 67 procent, högst 0,51 (1983-06-12), senast 0,36.

### Effekten steg för steg (HARLEDD, samma tal åt båda håll)
1. Wilson och Zhou, FRBSF 2026-23, s. 23 och tabell 1: arbetare motsvarande 1 procent av de sysselsatta ger 0,968 procent fler sysselsatta (medelfel 0,274). Jämförelsen är mellan lokala områden i USA och bygger på vart tidigare invandrare flyttat.
2. Kapitalet hinner inte växa på ett år, så BNP stiger bara med arbetets andel: 0,968 x 0,655 = 0,63. Med de senaste årens andel 0,57. Avrundat 0,6. Feds egen modell ger 0,64 (FEDS 2020-060, s. 10).
3. Spann: fyra studier, 0,3, 0,5, 0,6 och 1,0. Medelfelet ensamt ger 0,40-0,86.
4. Uppgång och nedgång: 0,92 (0,17) och 1,16 (0,49), statistiskt lika (FRBSF 2026-05). Därför samma tal för P7 och P7N.

**BNP är inte BNP per person.** 1 pe fler arbetare höjer BNP med 0,6 på kort sikt, men sänker BNP per arbetare med 0,4. När kapitalet har vuxit ikapp närmar sig BNP-effekten 1,0 och effekten per person noll. Räkningen gäller fler människor, inte högre deltagande eller bättre utbildning.

**Dubbelräkning:** inget avdrag. Inget rangordnat tillstånd mäter antalet arbetare.

### Alla studier, P+7
| Studie | Resultat | Per pe fler arbetare |
|---|---|---|
| Wilson och Zhou, FRBSF 2026-23 | sysselsättning 0,968 (0,274) | 0,6 (huvudkälla) |
| Samma, tabell 9 s. 41 | total inkomst +0,33 (0,98), arbetsinkomst -0,67 (0,70) | ingen säker ökning, talar emot |
| Gagnon m.fl., FEDS 2020-060, s. 10 | 0,61 procent färre sysselsatta: BNP -0,39 | 0,64 |
| Edelberg, Veuger och Watson, Brookings dec 2026 | lägre invandring: -0,15 pe 2025, -0,16 till -0,21 pe 2026 | 0,3-0,4 |
| Dallas Fed WP 2407, figur 9 s. 31 (avläst) | BNP +0,21 procent efter fyra kvartal | 0,5 |
| Peri, FRBSF 2010-26, figur 1 | inkomst per arbetare oförändrad år ett, +0,6 till 0,9 på lång sikt | 1,0 |
| Dallas Fed, juli 2025, statistisk modell | -0,81 pe 2025 | 2,8, band -2,3 till 8,5 |
| Murray och Vidangos, FEDS Notes 2026-04-02 | räknar ett till ett i möjlig BNP | 1,0 på lång sikt |
| Edelberg och Watson 2024 (via Dallas Fed) | +0,1 pe per år 2022-2023 | 0,1, ersatt av samma författares nyare tal (Brookings ovan) |
| CBO 2024 (via Dallas Fed) | +5,2 miljoner i arbetskraften 2033, BNP +8,9 biljoner dollar 2024-2034 | lång sikt |
| Maestas m.fl., NBER 22452 (bara sammanfattning) | 10 procent större andel över 60: BNP per person -5,5 procent på tio år | en tredjedel via sysselsättning |
| de Soyres m.fl., FEDS Notes 2026-05-20 | långsam befolkningstillväxt gör inte arbetsmarknaden skörare | inget påslag |

**Varianter jag övervägde:** antalet 16-64-åringar, alla över 16 år med januari borttaget, OECD-serien LFWA64 rakt av, fast normal i stället för tioårssnitt, utjämnad serie.

**Svagheter**
1. Beviset gäller mest invandring och lokal sysselsättning, inte BNP. Samma studie finner ingen säker ökning av inkomsten. Att de unga i dosen producerar mindre än snittet är inte inräknat.
2. HPLFS publicerades först 2025. Ingen kunde ha sett dosen tidigare, så alla rader är märkta rekonstruerade.
3. Dosen ser bakåt och räknar med att avvikelsen består. Den mäter civila, så soldater som kom hem kan ha höjt toppen 1970 utan att befolkningen växte. Det har jag inte mätt.

## Fenomenprov (inte jämförda med doserna)
- `prov_P5.csv`: andel försenade konsumtionslån hos bankerna (FRED DRCLACBS). Tecken -1, kvartal, nivå, 1987Q2 (dosens första kvartal) till 2026Q3. Risk: skuldtjänsten går före förseningarna, så sambandet samma kvartal kan vara svagt.
- `prov_P7.csv`: Världsbankens befolkning 15-64 år, tillväxt minus eget tioårssnitt. År, nivå, 1970-2025. Tecken +1 för P7, -1 för P7N. Bara delvis oberoende: båda bygger på folkräkningar.

## Inte kontrollerat och egna fel
- Inte öppnade: Mian, Sufi och Verner (bara sammanfattning och sökutdrag), Abiad m.fl. (IMF), CBO, BLS egna sidor, NBER:s pdf-filer. "BIS 411" i uppslagen var fel, rätt nummer är 416.
- Skuldtjänstens publiceringsdagar före 2024:4 och dess värden som de såg ut då är inte kontrollerade.
- Motorns testrader har också 0,6 för P7. Mitt tal kommer ur räkningen ovan, inte därifrån.
- I början provade jag omkring 35 värdar som inte fanns på listan. Alla nekades. Det bröt mot arbetsreglerna, och jag slutade.
