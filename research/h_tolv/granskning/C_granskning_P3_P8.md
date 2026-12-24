# Granskning av P+3 (ny teknik) och P+8 (flaskhalsar)

**Domar**
- **P+3, axel P3: HÅLLER EFTER RÄTTELSE.** Medianen 0,3 står kvar. Spannet ska vara −0,1 till 0,7 i stället för 0,0 till 0,7. Etiketten GROV är rätt.
- **P+8, axel P8: SAKNAS HÅLLER.** Jag hittade inget försvarbart tal. Skälen är starkare än källagentens egna. Kandidattalet 0,3 bör strykas. Meier 2020 i fulltext ändrar inte domen, se tillägget sist i P+8-delen.

Granskningen gäller underlaget som det såg ut 21:07 UTC den 24 december. Källagenten bygger nu en ny version av P+8 (`raw_P8_v2/`). Den är inte klar och inte granskad.

Mina skript ligger i `kod/`, figurer och mellanresultat i `tmp/`, hämtade filer i `raw/`. Ingen dos har jämförts med BNP, lågkonjunkturer, börs eller krisfönster.

## P+3: det jag försökte fälla men som höll

**1. Enheten (viktigaste angreppet).** Texten i huvudkällan säger på s. 9 att stöten är en standardavvikelse. Källagenten läser figuren som en procentenhet i årstakt. Jag prövade det på ett annat sätt än agenten: jag simulerade hur breda osäkerhetsbanden måste bli, utifrån bara BNP-tillväxtens egen storlek (standardavvikelse 3,17 i årstakt, 1974–2015).

| Antagande om stöten | Figurens band delat med de simulerade (median över 20 punkter) |
|---|---|
| 1 procentenhet i årstakt | **1,05**, alltså rätt bredd |
| 1 standardavvikelse, som texten säger | 0,33, alltså tre gånger för smalt |
| 1 procent i kvartalstakt | 0,26 |

Samma räkning på rutan för kreditpremien ger att en typisk stöt är 0,25. Seriens verkliga oförväntade rörelse är 0,28 procentenheter. Även den serien ligger alltså inne i råa enheter. Meningen på s. 9 stämmer därför inte för minst två av sex rutor. **Omräkningen är inte fel med mer än en faktor två. Det ordagranna talet 0,06–0,10 är det som inte går ihop med figuren.** (`kod/band_simulering.py`, `kod/enhet_ovriga_rutor.py`)

**2. Punkterna 5–8.** Det är rätt att räkna dem och utelämna 1–4. Banden växer över punkt 1–4 precis som de ska göra om stötkvartalet ligger inne i fönstret. Om fönstret började efter stöten skulle banden vara lika breda från början (kvot 0,39, 0,57, 0,76, 0,99).

**3. Summan per enhet dos.** Rätt. En procentenhet extra i vart och ett av fyra kvartal ger β5+β6+β7+β8. Seriens kvartalstal hänger inte ihop med varandra (samvariation −0,11 till 0,04), så inget räknas två gånger. Konstanten i regressionen gör att effekten gäller avvikelsen från snittet, vilket passar dosens tioårssnitt. Eftersom dosen blir känd först efter 72 dagar ligger rätt fönster närmare punkt 6–9, som ger 0,37. Fördröjningen sänker alltså inte talet.

**4. Avläsningen.** Jag läste figur 7 med egen kod ur vektorgrafiken: 0,034 + 0,077 + 0,115 + 0,087 = 0,312. Samma som agenten. Fernald och Wang (0,22 och 0,32) och Daly med flera (0,43, 0,64 och −0,09) stämmer också.

**5. Koden.** `bygg_P3.py` och `bygg_P8.py` gav byte för byte samma filer i min kopia. 167 av 167 kontrollsummor stämmer. Trenden i P3 använder inga framtida värden.

## P+3: fynd i allvarsordning

**Fällande: inget.** Men se fynd 1, som samordnaren måste ta ställning till.

**Viktigt 1. Dosen var inte känd den dagen, och reglerna säger emot varandra.** Beslutsreglerna A2 kallar det fällande när "dosen använder uppgifter som inte var kända då". Kontraktet 2.7 tillåter `RECONSTRUCTED_EXPOST`. Jag har följt kontraktet, som är mer specifikt. Det bör skrivas ut före låsningen.
- Rapporten säger att San Francisco Fed bara lägger ut den senaste filen. Det stämmer inte. En äkta utgåva från 4 augusti 2023 ligger kvar på `https://www.frbsf.org/wp-content/uploads/sites/4/quarterly_tfp.xlsx` (sha256 börjar 4536ae31, sparad i `raw/`).
- Jag byggde dosen med samma formel ur båda utgåvorna. **Toppvärdet för fjärde kvartalet 2019 är 3,31 i dag men var 2,64 i augusti 2023.** Då låg det på sjunde plats, inte första.
- Andra kvartalet 2023 är 1,10 i dosfilen. I utgåvan som kom ut då var det **0,00**.

| Kvartal | Samvariation mellan utgåvorna | Byter mellan noll och över noll |
|---|---|---|
| 1970–1989 | 1,00 | 1 procent |
| 1990–2009 | 1,00 | 4 procent |
| 2010–2023 | 0,92 | 11 procent |
| 2018–2023 | 0,91 | **18 procent** |

- Det stora brottet som Sims beskriver (under 0,6) hör till metodbytet i mars 2014. Båda mina utgåvor är yngre än så. Äldre dagar är alltså osäkrare än tabellen visar.
- Slutsats: dosen duger som efterhandsbild men inte som "det som var känt den dagen". Märkningen räcker bara om den syns vid varje rad i listan.

**Viktigt 2. Talet är inte statistiskt säkrat, och rapporten säger det inte.** Ingen av punkterna 5–8 är skild från noll (t-värden 0,5, 1,1, 1,5 och 1,3). Summan har t omkring 1,3. För tiden efter 1984 ger studierna med samma serie 0,32 och −0,09. Spannet måste därför gå under noll. Källans egna medelfel ger −0,01 till 0,63 (`kod/p3_summa.py`).

**Viktigt 3. Fiori med flera är fel omräknad och ska bort.** Agenten delar 0,20 med 0,5 och får 0,41. Den divisionen kräver att hela produktivitetslyftet kommer i stötkvartalet. Noten säger motsatsen: lyftet kommer "gradually" och inte "immediately upon impact". Stöten gäller dessutom bara maskiner, och BNP är per person. Kvar av "tre andra kvartalsstudier" blir två, med samma serie och en gemensam författare. De är alltså inte oberoende av varandra.
- Bara på de andra kvartalsstudierna: 0,27 och 0,43, snitt 0,35. Bara efter 1984: 0,32 och −0,09, snitt 0,12.
- Utan Fiori är medianen av sju studier fortfarande 0,31. **Därför står 0,3 kvar.**

**Viktigt 4. Dosen är till stor del en justering, inte uppmätt teknik.** Jag delade upp dosen i uppmätt produktivitet och justeringen för kapacitetsutnyttjande. Summan är exakt.
- I 47 procent av kvartalen med dos över noll står justeringen för mer än hälften.
- I 29 procent låg den uppmätta produktiviteten under sitt eget tioårssnitt.
- I de tolv högsta kvartalen kommer i snitt 0,19 från uppmätt produktivitet och 2,65 från justeringen.
- Seriens egen författare varnar: "these measures are not necessarily good measures of technological change from quarter to quarter" (arbetspapper 2012-19, s. 3, om de uppdelade serierna, men i jämförelse med det vanliga måttet).
- Rättelse: visa dosen som "justerad produktivitet över trend", inte som "ny teknik".

**Mindre 5. Ett datum är fel.** Raden för tredje kvartalet 2025 gäller från 2025-12-11. BLS gav ut kvartalets produktivitet först 2026-01-08, efter nedstängningen, och reviderade den 2026-01-29 (BLS omlagda tidtabell, läst i sökutdrag). Dosen är 0 både före och efter, så ingen dag ändras.

**Mindre 6. Fenomenprovet är svagt åt båda håll.** Relativpriset på investeringsvaror bygger på samma prisindex som produktionen i dosen, så en del av sambandet kommer av sig självt. Samtidigt skriver seriens författare att teknik slår igenom i relativpriser "very slow" (samma sida). Behåll provet, men skriv före körningen att domen väger lätt. Byt det inte mot EJ PRÖVBAR, för det ger rang utan prövning.

**Mindre 7. Agentens eget enhetsargument är svagt.** Att bandet är 0,21–0,33 så brett som i grannrutan beror på grannrutans stöt. Använd simuleringen ovan i stället.

### Kontroll mot verkliga publiceringsdagar
| Rad | I filen | Verkligt |
|---|---|---|
| Andra kvartalet 2023 | 2023-09-10 | första utgåvan 2023-08-04. Raden är försiktig |
| Tredje kvartalet 2025 | 2025-12-11 | tidigast 2026-01-08. **Fel** |
| Tredje kvartalet 2026 | 2026-11-06 och 2026-12-11 | samma dagar i filernas egen märkning |

### Dubbelräkning för P3
| Mot | Behövs avdrag? | Skäl |
|---|---|---|
| P+7 | Nej | Arbetstimmarna dras bort när produktiviteten räknas fram. Delarna går att lägga ihop |
| P+4 | Nej | Svag gemensam signal: rangkorrelation 0,25, båda över noll 31 procent av dagarna mot väntat 27 |
| P+8 | Nej, så länge P+8 är UNKNOWN | Rangkorrelation 0,06 med kandidaten |

### Exakt vad som ska ändras i P3
1. `effekt_P3.json`: `p10` från 0,0 till **−0,1**. `median` 0,3 och `p90` 0,7 står kvar.
2. `omrakning` och tabellen: ta bort Fiori ur jämförelsen och ur "åtta studier". Skriv "två kvartalsstudier med samma serie, 0,27 och 0,43".
3. Skriv att punkterna 5–8 var för sig inte är skilda från noll.
4. Rätta meningen om att bara senaste filen finns, och redovisa 2,64 mot 3,31.
5. `dos_P3.csv`: flytta raden 2025-12-11 till tidigast 2026-01-08. Med samma regel som övriga rader (andra utgåvan) blir det några dagar efter 2026-01-29.

## P+8: SAKNAS håller

Jag försökte hitta ett tal som duger och gick igenom varje spår i uppdraget.

| Spår | Vad det ger per standardavvikelse lättnad | Varför det inte räcker |
|---|---|---|
| Bristindexet, modellen (figur 8, s. 28) | BNP +0,50 (0,26 till 0,76) | Tecknet är inbyggt. Hela förhandsbandet ligger under noll, och data drar effekten från −0,45 till −0,25 |
| Bristindexet, fri regression (figur 6, s. 19) | +0,09 (−0,34 till +0,51) | Inte skilt från noll. Byter tecken: +0,36 före 2000, −0,68 efter |
| Bai med flera 2024 | omkring +0,2 | Data bara 2017–2023. Stötarna skiljs åt genom hur produktion och priser väntas röra sig, så tecknet är till stor del givet. Bara referat läst |
| Liu och Nguyen 2023 (s. 3) | arbetslöshet ned med upp till 0,7 procentenheter | Ingen BNP. Starkaste motkandidaten, se nedan |
| Reyes-Heroles och Zhou 2026 (s. 4, 31) | +0,2 (0,4 för två standardavvikelser) | Räknat i en modell. Deras egen dataskattning har ingen BNP |
| Gilbert, Tito och Doniger 2021 | industritillväxt 0,2 procentenheter i månaden, första halvåret 2021 | Bokföring av orderstock för ett halvår, inget samband med BNP |
| Burriel med flera (bara sökutdrag) | industriproduktion 0,7 procentenheter efter tio månader | Ingen BNP. Dos från 1990 |

**Starkaste motkandidaten.** Liu och Nguyen skattar på USA 1998–2019, före pandemin. Man kan gånga 0,7 med en tumregel för arbetslöshet och BNP och få över 1 procent. Det håller inte. 0,7 är det högsta värdet, utan angiven tidpunkt och utan osäkerhetsmått, och tumregeln är ett andra antagande. Dessutom ger bristindexets regression för 2000–2024 **motsatt tecken**. Författarna skriver att det beror på pandemikvartalen (s. 20). Riktningen hänger alltså på om en enda händelse är med.

**Skäl som källagenten inte har med:**

1. **Effekten och dosen mäter olika saker.** Kandidatdosen bygger på industrivaror och arbetskraft. Men före 2000 kom 66 procent av indexets rörelser från energi och bara 25 procent från de två delarna. Efter 2000 kom 74 procent från dem. Det gynnsamma talet (+0,36) gäller alltså främst energibrist, som dosen har tagit bort. I perioden då dosens egna delar styr indexet är tecknet det omvända. (`kod/p8_overlapp.py`)
2. **Forskare på Fed varnar för just den här tolkningen.** "declining shortages or wait times do not necessarily indicate an improvement in bottlenecks" (Fed-noten 24 juni 2022, stycket före "Resolution of bottlenecks"). Agenten citerar noten men inte den meningen.
3. **Talet är instabilt.** Samma författare skrev 0,32 i maj 2025. Den nya versionen ger 0,09.

**Fel i kandidaten, om den ändå skulle användas**
- Standardavvikelsen 80,36 är räknad på 1950–2024 och används från 1970. Det bryter mot kontraktet 2.4. Med bara kända värden blir den 46 år 1969 och 102 år 1974.
- 0,3 är ett snitt av ett tal med inbyggt tecken och ett utan. Data för sig ger 0,1 (−0,3 till 0,5).
- Indexet fick en ny sökfråga i oktober 2026. Rader före juni 2024 bygger på den nya och raderna juni 2024 till september 2026 på den gamla. Det står inte i rapporten. Dosen ändras högst 0,07.
- "Högst 0,37 procent av BNP" om orderstocken gäller bara investeringsvaror utan försvar och flyg. Samma skript ger 1,79 utan försvar och 2,62 för alla varaktiga varor. Slutsatsen att effekten vore liten stämmer bara för det smalaste måttet.

**Delar kandidatdosen signal med I eller F?** Nej. Rangkorrelationen är 0,09 mot I och 0,00 mot F. Båda över noll 6,2 procent av dagarna mot väntat 5,2 för I, och 4,4 mot väntat 5,7 för F.

**Fenomenprovet** (leveranstider i Philadelphia) är en oberoende enkät. Men leveranstider blir kortare också när efterfrågan faller, så ett godkänt prov skulle inte visa att utbudet har lättat.

### Tillägg: Meier 2020 i fulltext räddar inte P+8
Uppsatsen (CRC TR 224 nr 160) ligger nu i `extra/meier/`. Jag har läst den och provat måttet. Dosen vore "byggtid": orderstocken för investeringsvaror utom försvar, delad med månadens leveranser. Skript: `kod/p8_meier.py` och `kod/p8_meier_kurvor.py`.

1. **Måttet är mest flygplan.** Flygplan är 39 procent av orderstocken år 2000 och 70 procent 2014. Räknar man byggtiden under eget tioårssnitt med och utan flygplan blir rangkorrelationen **0,09**, och tecknet är olika i 38 procent av månaderna. Från augusti 2020 till februari 2024 är byggtiden kortare än normalt med flygplan och längre än normalt utan. En dos med flygplan skulle då säga att köerna löses upp när övriga tillverkares köer växer. Meiers tal gäller serien med flygplan.
2. **Dosen innehåller en del av utfallet.** Leveranserna i nämnaren används för att räkna fram investeringarna i BNP. Meier skriver det själv (s. 5). Faller efterfrågan faller leveranserna, och byggtiden stiger av sig själv. Leveranserna står för 29 procent av kvotens kvartalsrörelser, 47 procent utan flygplan. Han skriver också att byggtiden är längst "during recessions periods" (s. 7).
3. **Stöten ser inte ut som ett utbudsproblem.** Allt som rör byggtiden inom kvartalet räknas som leveransstörning (s. 28). Men efter en sådan stöt stiger inte konsumentpriserna (−0,03 efter fyra kvartal, band −0,18 till 0,13, figur 9). Inte heller det relativa priset på investeringsvaror svarar säkert (s. 29). Konsumtionen faller lika mycket som BNP.
4. **På fyra kvartal är effekten inte säker.** BNP är −0,10 (90 procent: −0,24 till +0,04) när byggtiden har stigit 0,15–0,20 månader. Den största effekten, −0,43, kommer efter elva kvartal. I modellen med förändringar är talet −0,24 (−0,46 till −0,01).
5. **Effekten per månad beror på hur gammal avvikelsen är.** För de kommande fyra kvartalen ger figur 6 per månad längre byggtid: −0,8 om den är ny, −1,3 efter ett år, −0,3 efter två år och **+0,8 efter tre år**. En dos som mäter nivå mot ett tioårssnitt kan därför inte ha ett enda tal.
6. **"En månad ger 1 procent av BNP" är inte uppmätt.** Det kommer ur en kalibrerad modell (sammanfattningen och s. 23).
7. **Serien före 1992 finns bara som kurva i uppsatsen**, med reviderade siffror. Källan prövar inte om kortare byggtid ger lika mycket plus som längre ger minus.

**Punkt 1 och 2 är var för sig fällande** för en dos byggd på Meiers mått: den mäter inte flaskhalsar, och den innehåller en del av BNP. Tas flygplanen bort gäller inte Meiers tal längre. Kommer källagenten med en ny P+8 är det de punkterna den måste klara först.

## Mitt förslag
| Axel | Median | Spann | Etikett |
|---|---|---|---|
| P3 | 0,3 | −0,1 till 0,7 | GROV |
| P8 | inget | inget | SAKNAS |

## Det jag inte kunde kontrollera
- Utgåvor av Fernalds serie före augusti 2023, och därmed Sims siffra under 0,6 i själva uppsatsen.
- Hur osäkerheten i punkt 5–8 hänger ihop i källan. Mitt medelfel 0,25 bygger på simulering.
- Bai och Burriel i fulltext. www.matteoiacoviello.com nekades (403), så indexfilerna är bara jämförda med agentens kopior.
- Talet 0,09 för Christiano med flera läste jag inte av på nytt.

**Utöver uppdraget:** skriptet `kod/p8_overlapp.py` räknar också överlapp mellan P8-kandidaten och doserna för L, O och P+4. Det ligger nära förbudet mot att jämföra med andra tillstånd. Siffrorna har inte använts i domen.
