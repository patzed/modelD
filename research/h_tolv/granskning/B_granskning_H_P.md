# Granskning av H (störning i marknadens funktion) och P (marknadsstopp)

Granskat 2026-12-24. Jag har läst källorna själv, byggt om dosen i en kopia och räknat om alla tal. Inget i källagentens mapp är ändrat. Dosen är inte jämförd med BNP, recessioner, kriser, kurser eller andra tillstånds effekter.

## Domar

| Axel | Dom | Kort skäl |
|---|---|---|
| H | **HÅLLER EFTER RÄTTELSE** | Talet står i källan och dosen är rätt byggd. Men regeln mot dubbelräkning är fel härledd och bryter mot den låsta regel D, och osäkerheten är för snävt beskriven. |
| PSTOP | **FALLER** som underlag för rang | Källans tal är omsättning och kallas där en undre gräns. Rätt mått är mer än två gånger lägre redan före återhämtning, och hur mycket som tas igen är okänt. Felet går inte att rätta med det underlag som finns. |

## H: exakt vad som ska ändras
1. **Effekt:** median **0,96**, p10 **0,23**, p90 **1,47** per 0,1 CMDI över medianen (tabell 3 c, kolumn 1: 4,82, medelfel 1,98). Nedre gränsen är 4,82 − 1,28 × 1,98 = 2,29 med 1 procent BNP per procentenhet arbetslöshet, övre 7,35 med 2 procent.
2. **Dubbelräkning:** låst regel D mot C på totaltalet. I `nya_axlar.csv`: `avdrag = C`, inte `C*0.56`. Alltså `effekt_H = −max(0; 0,96 × dos_H − 1,7 × dos_C)`. H ligger formellt i en annan kanal än C, så avdraget måste skrivas in uttryckligen.
3. **Fenomenprovet:** pröva ändringen i *dosen*, inte i CMDI. Annars säger domen inget om det som rangordnas. Bestäm det före låsningen.
4. **Text:** rätta "ingen revidering", urvalets slut och beskrivningen av regeln. Lägg till de tre motstudierna nedan. Kalla dosen "störning på marknaden för företagsobligationer".
5. **Rad 2024-12-25** (juldagen) är märkt `publicerad`. Datumet är inte styrkt. Dosen är 0, så det påverkar inget.

## H: svar på frågorna

**Står talet i källan?** Ja. SR 957, tabell 3 (c), s. 36 (pdf 38), kolumn 2: 3,44 (1,82), en stjärna, 157 månader. Kolumn 1: 4,82 (1,98), två stjärnor.

**Vad är den beroende variabeln?** Förändringen i arbetslösheten på tolv månader, i procentenheter. Inte nivå, årstakt eller summa. Ekvation 7, s. 18, och s. 19: "a 48 bps increase in the unemployment rate over a 12 month period" per 0,1.

**Urval och kontroller?** I huvudsak rätt beskrivna. "We estimate this regression on the sample excluding observations in 2020" (s. 19). Kolumn 2 håller realtidsversionen av EBP (0,57, medelfel 0,35) och den förutsedda delen av kreditgapet (−1,23, medelfel 1,61) konstanta. Ingen av dem är säkerställd. Räknat ur antalet månader slutar urvalet i februari 2019 med utfall till februari 2020. Inget efter 2020 ingår. "Månadsdata från 2005" bör därför bli "ungefär 2006–2019, ett enda stort krisförlopp".

**Är Okun rätt håll?** Ja, och horisonten är rätt. Men faktorn är osäker, se fynd 2.

**Var medianen känd?** Ja, givet dagens indexserie. Medianen använder bara tidigare veckor och är samma som New York Feds egen p50 (största skillnad 0,01). Indexet självt fanns inte före juni 2022, och tidiga versioner skiljer sig, se fynd 4.

## H: fynd i allvarsordning

### Viktigt
1. **Regeln med 0,56 är inte modellens summa.** Räkningen 1,7 − 2 × 0,57 stämmer. Men påståendet att C och H ihop blir "precis den gemensamma modellens summa" är fel:
   - Modellens tredje kreditvariabel (−1,23) är utelämnad.
   - 0,57 är inte säkerställt. Avdraget blir 1,46 till −0,34 inom 10–90 procent.
   - Regeln låter summan bli större än den största enskilda skattningen, vilket regel D förbjuder. Med påhittade doser H 4,3 och C 2: egen regel 5,25, regel D 4,13, källans eget totaltal 4,13. Med H 4,3 och C 3: egen regel 6,39 mot 5,10.
   - *Kontroll:* tabell 3 (c), egen räkning och ett prov i en kopia av `valjare_v1_4.py` med påhittade doser. `avdrag = C` fungerar utan ändring.
2. **Okun-faktorn 2 är osäker just i det år som bär skattningen.** Bernankes tal, som agenten citerar, handlar om att 2009 års uppgång var "too large" för Okuns lag. FRBSF Economic Letter 2010-07, s. 1: arbetslösheten steg "more than twice the predicted increase", alltså en faktor på högst 1. FRBSF Economic Letter 2014-12 talar åt andra hållet: med reviderade BNP-data återkommer ungefär 2, men med släp. Rimligt intervall är 1–2. Felet är högst faktor två och fäller inte, men spannet måste ta med det.
3. **Koefficienten gäller strängt taget en ny uppgång, inte en nivå.** Regressionen har ett extra lag (fotnot 16), och metoden (Montiel Olea och Plagborg-Møller) lägger in eftersläpade regressorer. 4,82 och 3,44 mäts då med förra månadens index konstant. Lagkoefficienten redovisas inte. Dosen är en nivå som kan ligga kvar i månader. Det är min tolkning av metoden, inte något källan skriver ut.
4. **"Ingen revidering" gäller bara september 2025 till december 2026.** Studiens egen text och figur 4 (troligen från en tidigare version) avviker från dagens fil:
   - Texten, s. 15: under medianen i slutet av juli 2020. Dagens fil: 0,41 i juli 2020, dos 1,8, under medianen först 25 december 2020.
   - Dos vid månadsslut, fil mot figur 4: september 2008 3,8 mot 2,5, november 2008 4,2 mot 3,5, mars 2020 3,6 mot 3,3.
   - Medelavvikelse 0,07, största 1,27 dosenheter. Avläsningen har en osäkerhet på ungefär 0,1.
   - *Kontroll:* jag läste av kurvorna i studiens figurer pixel för pixel (`digit.py`, `versioner.py`).
5. **Tre kända studier som talar emot saknas i tabellen:**
   - Aramonte, Rosen och Schindler, FEDS 2013-39, s. 15: "The evidence for predictive power at the horizons we consider is weak – unless the financial crisis is included". Gäller en månad och ett kvartal framåt.
   - Hubrich och Tetlow, FEDS 2012-82, s. 30: "Stress is of negligible importance in 'normal' times, but of critical importance when the economy is in a high-stress coefficient state".
   - Plagborg-Møller m.fl., Brookings Papers våren 2020: finansiella variabler "contribute little to such distributional forecasts, beyond the information contained in real indicators".
   
   Följd: en rak linje från små doser saknar stöd. 19 av 36 positiva månadsdoser efter 2009 är högst 0,6. Dagens dos 0,3 är ungefär lika stor som indexets vanliga veckorörelse (0,27).
6. **Fenomenprovet är svagt.** 61 kvartal ger 46 förskjutningar, så lägsta möjliga p är 0,021. Med åtta prövade axlar kan H bara bli STÖDD om det hamnar sist eller näst sist i p-ordningen. SVAG går att nå. Bara 22 av 61 kvartal har någon ändring i dosen. *Kontroll:* räknat ur `prova_tolv_v1.py` och datumen, utan att köra provet.

### Mindre
7. **Nollan rör sig.** Medianen gick från 0,41 (oktober 2009) till 0,20 nu. CMDI 0,6 ger dos 1,9 då och 4,0 nu. Kravet på då kända värden tvingar fram detta, men det ska stå i texten.
8. **Simuleringen drar H för högt.** Motorn använder en lognormal fördelning. Med 0,69 (0,22–1,15) blir den verkliga dragningen 0,30–1,58, och med det rättade 0,96 (0,23–1,47) blir den 0,38–2,43. Motorn bör dra mellan de tre angivna gränserna, som den redan gör när p10 är noll.
9. Privat sysselsättning i samma tabell är inte säkerställd för CMDI när EBP är med (−3,49, medelfel 2,74). Det nämns inte.
10. "Ca 0,8 BNP" hos Goldberg är agentens egen omräkning. Noten anger bara 0,4 arbetslöshet.
11. Studien är enligt ett sökutdrag publicerad i Journal of Monetary Economics 2025. Varken agenten eller jag har läst den versionen.

### Kontrollerat och rätt
62 hashvärden, ombyggd dosfil byte för byte lika, koden rad för rad, enheten (0,1 index), tre publiceringsdatum (2022-06-29, 2025-09-24, 2026-12-24), SR 520, Bank of England SWP 975, Dong och Wen, Londono och Xu, industrins andel (15,3 procent).

## H: mitt eget förslag
**0,72 per 0,1 CMDI, spann 0,23–1,47**, med regel D mot C. Kolumn 1, eftersom avdraget mot C görs separat. Faktor 1,5 för Okun, eftersom källorna spänner från 1 till 2. Vill ledningen hålla sig till en publicerad faktor är 0,96 med samma spann försvarbart. Doser under ungefär 0,3 bör visas som "inom indexets vanliga brus".

## P: fynd i allvarsordning

### Fällande
1. **Talet är fel storhet, och felet är mer än faktor två.** Källan mäter courtage, alltså omsättning. BNP räknar förädlingsvärde. Enligt BEA var förädlingsvärdet i värdepappersbranschen 43 procent av omsättningen 2010 och 49 procent 2012. Då blir 0,0012 i stället 0,0005–0,0006, före all återhämtning. Hur stor del som tas igen när börsen öppnar har ingen källa. *Kontroll:* BEA:s arbetsböcker GrossOutput och ValueAdded, egen räkning.
2. **Källans förbehåll är borttaget.** Angel, s. 16, skriver att talet är till för "to put a **lower bound** on the damages per day of outage". Agenten använder det som mittvärde. Summan gäller dessutom 2010 men delas med BNP 2012 (liten verkan, 0,00124 mot 0,00115).

### Viktigt
3. **Måttet är ett annat än för övriga tillstånd.** Agenten skriver själv att BNP-nivån efter fyra kvartal väntas vara oförändrad. Då är den väntade effekten på fyra kvartal noll, inte 0,0012.
4. **Dosen räknar dagar som redan gått.** Den väntade effekten framåt beror på hur många dagar som återstår, vilket ingen vet.
5. **Rangen skulle bara bero på att dagen är flaggad.** Högsta effekt på 57 år är 0,005 procentenheter. Fyra decimaler ger sken av en noggrannhet som inte finns.
6. **Taket 0,006 är lägre än agentens egen kontroll (0,008)** och är en bokföringsgräns, inte en 90:e percentil.

### Mindre
7. **Listan över hela stängda dagar på New York-börsen är rätt och fullständig:** åtta dagar 1977, 1985, 2001 och 2012. Jag hittade ingen till, heller inte 2026. Men dosen är bara aktiebörsen. Terminsbörserna i Chicago var stängda av översvämningen från 13 april 1992 (uppgifterna om längden går isär), och CME stod still i 10–11 timmar 28 november 2025. Inget av detta nämns. *Kontroll:* två kalendrar, Nasdaqs dagar och sökutdrag.
8. **"Ingen hel oplanerad stängd dag" i betalningssystemet är tveksamt.** New York Feds cirkulär 15 juli 1977 talar om "the backlog of work from yesterday", vilket tyder på att överföringarna låg nere 14 juli.
9. FOMC-dokumentet 2 oktober 2001 är en utskrift, inte ett protokoll.

## P: mitt eget förslag
Etikett **SAKNAS**, median och spann tomma, status UNKNOWN med orsaken "direkt bortfall under 0,01 procentenheter per dag, går inte att skilja från noll". Behåll dagarna som händelseflagga. Krävs ett tal är det **0 (0–0,008)**. Agenten avråder själv från rang.

## Vad jag inte kunde kontrollera
- Den ursprungliga indexversionen från juni 2022: värden för New York Feds blogg är spärrad. Slutsatsen i fynd 4 bygger på studiens text och figurer.
- Sambandet mellan CMDI och kreditpremien i egna data, eller en egen skattning. Båda är förbjudna före låsningen.
- Stopp under del av dag, och reservplaner för betalningssystemen.
- Fulltexterna av Næs m.fl., Chen m.fl. och Ellington.

## Avvikelse
För att svara på frågan om andra börser hade öppet tittade jag på 18 datum i `raw/fred_NASDAQCOM.csv`, bland dem de åtta stoppdagarna. Nasdaq saknar notering alla åtta. Det är samma fil som P:s fenomenprov, så provet är inte längre blint för de dagarna. Jag räknade inget samband.

## Källor
- SR 957: https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr957.pdf
- Bernanke 2012: https://www.federalreserve.gov/newsevents/speech/bernanke20120326a.htm
- FRBSF 2010-07: https://www.frbsf.org/wp-content/uploads/el2010-07.pdf
- FRBSF 2014-12: https://www.frbsf.org/?p=33330
- FEDS 2013-39: https://www.federalreserve.gov/pubs/feds/2013/201339/201339pap.pdf
- FEDS 2012-82: https://www.federalreserve.gov/pubs/feds/2012/201282/201282pap.pdf
- Brookings Papers 2020: https://www.brookings.edu/wp-content/uploads/2020/12/Plagborg-Moller-FINAL-WEB.pdf
- Angel 2013: https://www.sec.gov/comments/s7-01-13/s70113-24.pdf
- BEA: https://apps.bea.gov/industry/Release/XLS/GDPxInd/GrossOutput.xlsx och https://apps.bea.gov/industry/Release/XLS/GDPxInd/ValueAdded.xlsx
