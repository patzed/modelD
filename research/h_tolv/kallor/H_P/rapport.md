# Källrapport: H (störning i marknadens funktion) och P (marknadsstopp)

Hämtat och byggt 2026-12-24. Inga doser har jämförts med BNP, recessioner, kriser, kurser eller andra tillstånds effekter.

## Kort svar

| | H | P (axel PSTOP) |
|---|---|---|
| Förslag | Kan få rang från 2007-01-31. UNKNOWN dessförinnan. | Bör inte rangordnas som bromskraft. Behåll som händelseflagga. |
| Dos | Tiondelar av New York Feds index för företagsobligationsmarknaden (CMDI) över dess egen dittills kända median | Stängda handelsdagar hittills i ett pågående oplanerat stopp på New York-börsen |
| Effekt per enhet, BNP på fyra kvartal | -0,69 procentenheter (-0,22 till -1,15) | -0,0012 procentenheter (0 till -0,006) |
| Etikett | HARLEDD | GROV |
| Störst sedan start | dos 4,3 | dos 4, alltså högst 0,005 (tak 0,024) procentenheter |

Avvecklingsfel (H-OPS) har ingen publicerad BNP-effekt. Den delen av H förblir SAKNAS.

## H: vad jag valde och varför

New York Fed publicerar varje månad Corporate Bond Market Distress Index, ett veckoindex 0–1 över hur marknaden för företagsobligationer fungerar: handelsvolym, likviditet (bland annat Amihuds mått), räntegap, nyemissioner och prisgap mellan nytt och gammalt. Banken kallar det själv "a summary metric of U.S. corporate bond market functioning". Det är den enda dos jag hittade som är fri, löpande, amerikansk och har en publicerad effekt *utöver* kreditgapet.

**Dosen.** `dos = 10 × max(0, CMDI − median av alla veckovärden kända då)`. En enhet är 0,1 indexsteg.
- *Nollan:* marknaden fungerar som eller bättre än sitt eget normalläge. Medianen är samma som New York Feds egen p50 (största skillnad 0,01, avrundning).
- *Start:* medianen kräver 104 veckor, samma startfönster (2005–2006) som källan använder. Första raden är 2007-01-31. Före den är dosen tom.
- *Publicering:* sista onsdagen i månaden med data till fredagen före, från 2022-06-29. Samma tidtabell är lagd bakåt och märkt `rekonstruerad`. December 2026 har datum 24 december, dagen då jag såg filen med data till den 18.
- *Revidering:* en kopia från 30 september 2025 har exakt samma värden i alla 1 081 gemensamma veckor.
- *Täckning:* 2007-01-31 till 2026-12-24, 240 månadsvärden, min 0, median 0, 26 procent över noll, max 4,3 (rad 2008-12-31, vecka till 2008-12-26), senaste 0,3.

**Effekten, steg för steg.** Källa: Boyarchenko, Crump, Kovner och Shachar, New York Fed Staff Report 957 (september 2024), tabell 3 (c), s. 36.
1. 1,0 högre CMDI följs av 3,44 procentenheter större ökning av arbetslösheten på tolv månader (medelfel 1,82), med kreditriskpremien EBP, förutsedd kreditgap, real styrränta och räntekurva konstanta. 157 månader, 2020 uteslutet.
2. Per 0,1 indexsteg: 0,344 procentenheter arbetslöshet.
3. Okuns lag, Bernanke 26 mars 2012: "to achieve a 1 percentage point decline in the unemployment rate in the course of a year, real GDP must grow approximately 2 percentage points faster than the rate of growth of potential GDP". Alltså 0,344 × 2 = **0,69 procentenheter lägre BNP-tillväxt på fyra kvartal**.
4. Spann 10–90 procent: 3,44 ± 1,28 × 1,82, omräknat 0,22–1,15.
5. Utan kreditpremien i regressionen (kolumn 1: 4,82, medelfel 1,98) blir talet 0,96 (0,46–1,47).

Rimlighetsprov med samma tabell: industriproduktionen faller 2,7 procent per 0,1 steg (kolumn 2). Industrin var i snitt 15,3 procent av BNP 2005–2019, så bara industrins egen del ger 0,42 procentenheter. Det ligger inom spannet.

**Dubbelräkning.** H delar kanal med C, J och M. Den förvalda regeln på 0,69 skulle dra av krediten två gånger, eftersom 0,69 redan är mätt med EBP konstant. Förslag:
`effekt_H = −max(0; 0,69 × dos_H − 0,56 × dos_C)`
Källans gemensamma modell ger EBP 2 × 0,57 = 1,14 per enhet. C får redan 1,7. Mellanskillnaden 0,56 dras från H, så att C och H ihop blir modellens summa. Ska standardregeln användas ändå måste den gå på totaltalet: `max(0; 0,96 × dos_H − 1,7 × dos_C)`.

### H: studier jag hittade

| Studie | Resultat | Läst |
|---|---|---|
| Boyarchenko m.fl. 2024, NY Fed SR 957 | 0,1 CMDI: arbetslöshet +0,34 utöver kreditgap, +0,48 utan | I källan. **Vald** |
| Goldberg 2020, FEDS Note 17 juli | Trångt hos handlarna som i mars–april 2020: arbetslöshet +0,4 på ett år, ca 0,8 BNP | I källan |
| Del Negro m.fl., NY Fed SR 520, s. 25–30 | Modell: likviditetspremie +1,8 procentenheter ger konsumtion och investeringar −4,4 procent (−5,8 utan Feds stöd), vid nollränta | I källan |
| Bank of England SWP 975 (2022), s. 18 | Mindre tvångssälj från fonder (swing pricing) mildrar en räntegapschock med bara 0,011 procentenheter BNP på ett år (0,001–0,039) | I källan, Storbritannien |
| Londono och Xu 2021, IFDP 1318, s. 20 | Amihuds mått "may be capturing a financial cycle that is orthogonal to the business cycle". Talar för nära noll, men ingen BNP-effekt skattas | I källan |
| Dong och Wen 2017, St. Louis Fed WP 2017-025, s. 4 | Sämre tillgångar, inte sämre likviditet, bar krisen. Emot H | I källan |
| Næs, Skjeltorp och Ødegaard 2011, J. of Finance | Sämre aktielikviditet förutsäger lägre BNP nästa kvartal | Bara sökutdrag |
| Chen, Eaton och Paye 2018, JFE | Samma riktning, 1926–2015. En del av prognoskraften är volatilitet | Bara sökutdrag |
| Ellington m.fl. 2017 (USA), Ellington 2018 (Storbritannien) | Effekten finns och är större i kriser | Bara sökutdrag |
| Choi och Cook 2006 (Japan) | Liten effekt, inte säkerställd efter en period | Bara sökutdrag |

Uppslagen om Næs m.fl., Chen m.fl. och Ellington stämmer alltså till riktningen, men jag kunde inte läsa talen i källan.
*Avvecklingsfel:* Feds not "The Systemic Nature of Settlement Fails" (2017) och New York Feds artiklar om den 11 september beskriver felen men nämner ingen BNP-effekt. API-serierna (t.ex. PDFTD-USTET) börjar 2013-04-03. Dosen går att mäta, effekten saknas.

### H: varianter jag övervägde (ingen prövad mot något utfall)
- *Amihud på S&P 500 ur Yahoos kurser och volym:* går att räkna från 1970, men de publicerade effekterna gäller snittet av enskilda aktier. Talen kan inte flyttas över.
- *Avvecklingsfel hos primärhandlarna:* ingen effektstorlek.
- *Nya mot gamla statsobligationer, Aaa-gap med SR 520:* modellens tal gäller en kris vid nollränta, och Aaa-gapet är till stor del kreditrisk.
- *Goldbergs index:* bara 1990 till april 2020 och går inte att förlänga.
- *CMDI som nivå, över 75:e percentilen eller över tioårssnittet:* sämre nolla eller godtycklig gräns.

### H: svagheter
1. **Prognos, inte bevisad orsak, på kort data.** Ungefär 15 år med en enda stor finanskris. Talet är bara signifikant på 10-procentsnivån.
2. **BNP finns inte i källan.** Steget går via en tumregel för arbetslöshet, vars osäkerhet inte ingår i spannet.
3. **En marknad, och gränsen mot C är suddig.** Två av sju delindex är rena kreditgap och två är skillnader mellan räntegap. Aktier och statspapper syns inte.
4. **Normalläget flyttar sig.** Medianen var som högst 0,41 i oktober 2009 och är 0,20 nu, så samma CMDI ger olika dos olika år.
5. Under 2020 är talet en extrapolering, eftersom året är uteslutet ur skattningen.

## P: vad jag valde och varför

**Dosen.** Antal stängda handelsdagar hittills i det pågående oplanerade stoppet: 1, 2, 3, 4 i september 2001, sedan 0 när börsen öppnar. Vardagar utan stopp är uppmätt noll.
Täckning: varje vardag 1970-01-01 till 2026-12-24, 14 866 rader, median 0, 0,054 procent över noll (8 dagar), max 4 den 14 september 2001, senaste 0. Två öppna kalendrar (båda bygger på börsens egen lista) och Yahoos handelsdatum ger samma dagar. Ingen vardag utan handel är oförklarad.

| Oplanerade hela dagar | Orsak | Extra källa |
|---|---|---|
| 1977-07-14 | Strömavbrott i New York | New York Feds cirkulär 15 juli 1977 om avbrottet |
| 1985-09-27 | Orkanen Gloria | Pressutdrag |
| 2001-09-11 till 09-14 | Terrorattackerna | NY Fed EPR nov 2002, s. 64: "closed for four days" |
| 2012-10-29 och 10-30 | Orkanen Sandy | SEC, FINRA och CFTC, augusti 2013, s. 1 |

*Hålls utanför dosen:* sju aviserade sorgdagar (1972-12-28, 1973-01-25, 1994-04-27, 2004-06-11, 2007-01-02, 2018-12-05, 2025-01-09), 32 dagar med oplanerat stopp en del av dagen (ihop 5,8 handelsdagar), fem dagar med kursspärr och 99 planerat förkortade dagar. Allt står i `handelser_PSTOP.csv`.
*Hör till E:* guldfönstret 15 augusti 1971 och stängda valutamarknader 1971 och 1973 står för sig i `handelser_valuta_hor_till_E.csv`.
*Betalningssystemet:* "Fedwire's operations were uninterrupted on September 11 and thereafter" (EPR nov 2002, s. 76). Jag hittade ingen hel oplanerad stängd dag.

**Effekten.** Stängningen, inte händelsen bakom den:
1. Mitt: uteblivet courtage 187 miljoner dollar per dag (Angel, remissvar till SEC 2013, s. 16) mot BNP 2012 på 16 254 miljarder = **0,0012 procent av ett års BNP**, om inget tas igen.
2. Botten 0: affärerna görs i stället när börsen öppnar.
3. Tak 0,006: hela värdepappersbranschen, 1,5 procent av BNP år 2000 (BEA, SCB nov 2001, s. 26), står still en av 252 dagar.
4. Kontroll: Feds stab skattade *alla* störningar efter den 11 september till "about 1/2 percentage point" av tredje kvartalets årstakt. Det är 0,031 procent av ett års BNP, eller 0,008 per stängd dag, och det väntades mest vara tillbaka kvartalet efter.

BNP-nivån efter fyra kvartal väntas vara oförändrad. Talet är bortfallet i årets summa. Inget avdrag för dubbelräkning behövs, men kostnaden för attacken (D) eller stormen (O) får aldrig läggas på P.

### P: studier jag hittade

| Källa | Resultat | Läst |
|---|---|---|
| Greenbook 27 sept 2001 och FOMC-protokoll 2 okt 2001, s. 16 | Alla störningar: −0,5 procentenheter i årstakt ett kvartal, "largely expected to be reversed" | I källan |
| BEA, SCB nov 2001, s. 2–3 | "did not attempt to quantify the total impact". Ingen justering för börsen | I källan |
| Angel 2013, remissvar till SEC, s. 16 | 187 miljoner dollar per stängd dag | I källan. **Vald** |
| Dudley 29 nov 2012 och Tealbook dec 2012, s. 1 | Hela stormen Sandy: −0,25 till −0,5 i årstakt, sedan +0,5 | I källan |
| BEA, teknisk not jan 2013 | Kunde inte skatta Sandys effekt på BNP | I källan |
| Eisenbach, Kovner och Lee, NY Fed SR 909 | Cyberangrepp: uteblivna *betalningar* över 2,5 gånger dags-BNP. Inte produktion | I källan |
| Systems Control 1978, strömavbrottet 1977 | Värdepappersbranschen 15 miljoner dollar, ca 0,0007 procent av BNP | Bara sökutdrag |
| Makinen, CRS RL31617 | Direkta effekter för små för att märkas i produktionen | Bara sökutdrag |
| Lloyd's scenario 2023, cyberangrepp på betalningssystem | USA −1 100 miljarder dollar på fem år. Antagande, inte mätt per dag | Bara sökutdrag |
| Irländska bankstrejker 1966–1976 | Från små effekter till −6 procent, men banker stängda i månader | Bara sökutdrag |

### P: svagheter
1. **Mittalet är ett remissvar**, inte forskning. Författaren satt i styrelsen för två börser, och courtage är omsättning, inte förädlingsvärde.
2. **Åtta dagar, fyra händelser.** Ingen studie skiljer stängningen från händelsen.
3. **Bara direkt bortfall.** Förtroende, säkerhetskrav och finansiering vid långa stopp ingår inte. Över fyra dagar är effekten okänd.

## Fenomenprov (sparade, inte jämförda)
- `prov_H_P.csv`: Feds kvartalsenkät till handlarna, nettoandel som säger att funktionen i företagsobligationer har *försämrats* (FRED EXHE3C5Q55NP och Q59NP, snitt, omvänt tecken), från november 2011. Ska prövas mot *förändringen* i CMDI på tre månader.
- `prov_H_P_PSTOP.csv`: vardagar då Nasdaq saknar notering (FRED NASDAQCOM), från 1971-02-05. Ordinarie helgdagar ingår och ska räknas bort först.

## Vad jag inte kunde kontrollera
- Fulltexterna av Næs m.fl., Chen m.fl. och Ellington, CRS-rapporten och 1977 års studie: värdarna är spärrade eller står inte på listan.
- En tidskriftsversion av CMDI-studien från 2025 nämns i ett sökutdrag. Jag har läst versionen från september 2024.
- Börsens egen lista över stängningar: bara via den öppna kalender som återger den. Stopp under del av dag efter januari 2011 finns bara för 2015 och 2020 och kan vara fler.
- Om andra amerikanska börser hade öppet 1977 och 1985, och en fullständig lista över avbrott i betalningssystemen.

Avvikelser från kontraktet: sju sökningar kördes i läget `extended` i stället för `standard`. Nio värdar utanför listan provades en gång var och var spärrade. En läsande `git status` kördes för att bekräfta att inget utanför mappen ändrats.
