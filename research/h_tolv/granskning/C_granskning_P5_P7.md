# Granskning av P+5 (friskare balansräkningar) och P+7 (växande arbetskraft)

**Domar**
- **P+5, axel P5: FALLER.** Rätt svar är SAKNAS, alltså UNKNOWN. Talet 0,14 använder bara den ena av två delar i källans egen ekvation. Med båda delarna blir effekten ungefär noll, och tecknet går inte att bestämma.
- **P+7, axlarna P7 och P7N: HÅLLER EFTER RÄTTELSE.** Medianen 0,6 står kvar. Spannet ska vara 0,2 till 1,0 och etiketten GROV. Dosen måste rättas: från 1990 till juni 2026 visar den något som inte gick att se då. En rättad fil ligger klar i `forslag/dos_P7_forslag.csv`.

Skript ligger i `kod/`, hämtade filer i `raw/`. Ingen dos har jämförts med BNP-tillväxt, lågkonjunkturer, börs eller krisfönster. Inget fenomenprov är räknat.

## Svar på dina frågor
| Fråga | Svar |
|---|---|
| P5: får tecknet vändas? | För skuldtjänsten, ja. Det är inte därför P+5 faller |
| P5: är 0,730 och rätt koefficient använda? | Ja, båda. Men en andra koefficient i samma ekvation är utelämnad |
| P5: finns en skattning för bara USA? | Ja, två. De ger 0 till 0,30, gäller hushåll och företag ihop och saknar medelfel. De kan inte ersätta huvudkällan |
| P5: är dosen egentligen låg ränta (P+1)? | Nej, rangkorrelation −0,05. Men i 28 procent av kvartalen är skulden inte låg |
| P7: HARLEDD eller GROV? | GROV |
| P7: är arbetets andel 0,655 rätt läst? | Ja (0,588 för 2021–2026) |
| P7: är spannet 0,3–1,0 rätt? | Golvet ska ned till 0,2. Taket är rätt |
| P7: är skarven mellan serierna rätt? | Ja, inget januarihopp syns |
| P7N: följer normalläget en fallande trend? | Delvis. Utan eftersläpningen blir 67 procent av dagarna 54 |
| Är fenomenproven oberoende? | P5: ja, men serien måste räknas om. P7: bara delvis |

## P+5: det jag försökte fälla men som höll
1. **Citatet.** −0,194 (medelfel 0,054) står i BIS Working Paper 1098, tabell 2, s. 17. Det gäller hushållens skuldtjänst i procent av BNP.
2. **Enheten.** Disponibel inkomst var 73,0 procent av BNP 1980–2019. Omräkningen är rätt.
3. **Spegeltecknet.** Föregångaren BIS 645 delar upp data på hög och låg skuldtjänst och skriver: "the initial conditions do not seem to matter for the debt service effect" (s. 22, figur 11). Antagandet är alltså bättre underbyggt än agenten själv skriver.
4. **Maki 2000.** 0,020 med t = 0,157 stämmer.
5. **Dosen.** Filen blir byte för byte densamma i min kopia. Alla åtta publiceringsdagar 2025–2026 stämmer med FRED:s kalender. Inga framtida värden används i snittet.

## P+5: fällande fynd
**Halva ekvationen saknas.** Källan skattar två delar samtidigt:
- nya lån till hushållen: **+0,120** (0,035)
- hushållens skuldtjänst: **−0,194** (0,054)

Not 18 (s. 15–16) säger att delarna inte går att skilja åt i storlek (p = 0,13), och att "the net cash flow between borrowers and lenders is what matters for real activity". I USA kommer låg skuldtjänst oftast ihop med svaga nya lån: i 61 procent av kvartalen när dosen är över noll, och i 92 procent när den är över 1. Då tar delarna ut varandra.

**Prov 1: källans egna siffror för USA** (figur C.1, s. 45, avläst ur bilden, `kod/p5_kallans_usa.py`). Bidrag till tillväxten året efter, i procentenheter:

| Period | Bara skuldtjänst, som agenten | Båda delarna, som källan |
|---|---|---|
| Alla 16 år med låg skuldtjänst, 1980–2016 | +0,18 | **+0,01** |
| 2010–2016 | +0,10 | **−0,22** |
| 2012–2016 | +0,18 | **−0,06** |

**Prov 2: agentens dos och Feds skuldserier**, per enhet dos (`kod/p5_nettot2.py`, `kod/p5_nettot3_tabellC3.py`):

| Källans variant | Bara skuldtjänst | Båda delarna |
|---|---|---|
| Grundvarianten | +0,13 | **−0,03** |
| Efter 2000 | +0,19 | −0,01 |
| Länder med mest fast ränta, dit USA hör (tabell B.2 och C.3) | +0,08 | +0,04 |
| Fler kontroller | +0,09 | +0,01 |
| Land för land | +0,41 | +0,23 |
| Grundvarianten mot ett fast snitt, som källan räknar | +0,12 | −0,16 |

- Över alla 20 varianter jag räknade är medianen −0,04 och 10–90 procent −0,17 till +0,05. Tolv ligger under noll. En når 0,14.
- Vid dosens högsta värde (fjärde kvartalet 2012, 1,91) blir agentens +0,30 i stället −0,30.
- Talet är alltså fel med mer än en faktor två, och tecknet är obestämt.

**Invändningar jag prövade**
- *"USA har fast ränta, där nya lån betyder mindre."* Det stämmer (0,028, medelfel 0,059). Det är P+5:s bästa fall och ger 0,01 till 0,04, högst en tredjedel av 0,14.
- *"Talet gäller vid oförändrade nya lån."* Ja, men det läget är ovanligt. När dosen är över noll ligger nya lån nära sitt normala (inom 0,5 procent av BNP) i bara 14 procent av kvartalen, och i snitt 1,1 procent av BNP under. Inget rangordnat tillstånd räknar den negativa delen, så listan skulle bara visa ljussidan.
- *"Byt dos till nettokassaflödet."* Agenten nämner varianten men skriver inte varför den valdes bort. Den är hög när hushållen lånar mycket, alltså motsatsen till friskare balansräkningar. Felet går därför inte att rätta inom tillståndet.

## P+5: övriga fynd
**Viktigt 1. USA-studierna är fel redovisade.**
- BIS 569 saknas. Den mäter bara USA. Med agentens egen omräkning ger den 0,30 för hela BNP 1985–2015 (tabell 2, s. 9) men noll för 1985–2006 (tabell A6.1, s. 54).
- Agentens 0,41 från BIS 501 räknar bara privata utgifter. Övriga utgifter rör sig åt andra hållet (+0,191, t = 5,92, s. 23). För hela BNP blir det omkring noll.

**Viktigt 2. Golvet 0 är inte underbyggt.**
- McCarthy 1997 prövar hushållens skulder, inte skuldtjänsten (not 4–5). Oväntat högre skuld följs där av högre köp av kapitalvaror. Det talar för att minskad skuld är ett hinder.
- Samma artikel (not 1) hänvisar till Garner 1996: mått på skuldbördan har inte varit "highly reliable in predicting economic growth". Det nämner agenten inte. Murphy 1998 finner däremot en negativ effekt av hög skuldtjänst (via Maki, s. 12).

**Viktigt 3. Dosen mäter inte alltid friskare balansräkningar.** I 28 procent av kvartalen med dos över noll låg skulden mot inkomsten över sitt eget tioårssnitt. 1992–1996 kom hela dosen av lägre betalning per skuldkrona, medan skulden var högre än normalt (`kod/p5_delar.py`).

**Viktigt 4. Avdraget `K;P+1` löser inte problemet.** K är över noll 32 procent av dagarna när dosen är det. Avdraget för P+1 är ofarligt men svagt motiverat. Den utelämnade delen, svaga nya lån, dras inte av någonstans.

**Mindre**
- Fenomenprovet: försenade konsumtionslån är en egen källa och ett rimligt fenomen. Men serien är en nivå och dosen en avvikelse. Behålls P+5 ska serien räknas om till avvikelse från eget tioårssnitt före låsningen. Tecken −1.
- Seriebytet 2024 ändrar skalan. I de 48 kvartal där båda serierna finns ger den nya i snitt 1,42 och den gamla 0,90. Hoppet från 0,03 till 0,21 i september 2024 beror på bytet.
- Metoden för skuldtjänsten gjordes om i grunden omkring oktober 2003 (Federal Reserve Bulletin, oktober 2003). Raderna mars 2000 till september 2003 ska vara märkta rekonstruerade. Dosen är 0 då.
- Agenten har rätt i att den gamla dosen, skuldminskning på tre år, ska förbli UNKNOWN.

## P+7: det jag försökte fälla men som höll
1. **Talen.** 0,968 (0,274), s. 23 och tabell 1 s. 24 i Wilson och Zhou, stämmer. Likaså tabell 9: +0,326 (0,983) och −0,671 (0,704).
2. **Arbetets andel.** 0,655 för 1970–2026, 0,588 för 2021–2026. Med den senaste andelen blir talet 0,57, fortfarande 0,6 avrundat.
3. **Skarven.** Feds serie i december 2025 är 274 585 tusen, BLS i januari 2026 är 274 676 tusen. Alla fem åldersgrupper ändras som i en vanlig januari (−14, −38, −11, −43, +197 tusen).
4. **Att avvikelsen består.** Ett år senare finns 88 procent kvar för P7 och 114 procent för P7N.
5. **Datumen.** Alla 23 utgivningsdagar 2025–2026 stämmer med FRED:s kalender. Tio stickprov 1969–2024 på FRASER stämmer. Filen blir byte för byte densamma, och 246 av 246 kontrollsummor är rätt.
6. **Vikterna.** Väger man åldersgrupperna efter lön också blir P7 95 procent och P7N 78–84 procent av agentens dos. Det ändrar inte domen.

## P+7: fynd i allvarsordning
**Viktigt 1 (fällande om A2 läses ordagrant och inget rättas). Dosen var inte känd då, och från 1990 visade de siffror som fanns något annat.** Feds serie lades ut först i augusti 2025 och i sitt nuvarande skick den 1 juli 2026. 677 av 683 rader från 1970 är äldre än så. Agenten skriver att raderna är rekonstruerade, men inte hur mycket det betyder.

Jag byggde samma dos på de månader BLS själv publicerade. Jämfört med agentens:

| Månader | Samvariation | Olika sida om noll |
|---|---|---|
| 1977–1989 | 0,94 | 0 procent |
| 1990–1999 | 0,58 | **88 procent** |
| 2000–2009 | 0,68 | 38 procent |
| 2010–2019 | 0,17 | 0 procent |
| 2020–juli 2025 | 0,69 | 19 procent |

Sedan prövade jag om de siffror som fanns då sade något om hur arbetskraften faktiskt växte de följande tolv månaderna, mätt med dagens serie. BLS hoppar till ny befolkningsbas varje januari, så jag provade fyra sätt att hantera hoppet (`kod/p7_januari_test.py`):

| | 1970–1989 | 1990–2025 |
|---|---|---|
| Samvariation, fyra sätt | 0,91 till 0,97 | **−0,21 till 0,14** |
| Fel sida om noll | 3 till 5 procent | **38 till 45 procent** |

- Ingen kunde alltså veta efter 1990 om arbetskraften växte snabbare eller långsammare än normalt. Hoppen visar hur stort felet var: +2,4 miljoner i januari 2000 och +2,9 miljoner i januari 2025, utöver en vanlig månad.
- På 1970-talet är riktningen i stort sett rätt, men dosen är 0,1–0,2 för hög 1971–1976. BLS räknade om de åren efter 1980 års folkräkning. Det syns när Economic Report of the President från januari 1981 läggs bredvid den från februari 1983 (`kod/p7_erp1981.py`).
- Skillnaden mot P+3: där pekade den äldre utgåvan åt samma håll som dagens (samvariation 0,91 även de sämsta åren). Där räcker en märkning. Här räcker den inte.
- Nio av axlarna i v1.3 har märkningen `som_publicerad` på 41–68 procent av raderna. En helt rekonstruerad dos är undantaget, inte regeln.

**Viktigt 2. Etiketten ska vara GROV.** Bokstavligt är det HARLEDD, två publicerade tal gånger varandra. Men steget till BNP är ett antagande, inte en mätning.
- Feds modell och Dallas Feds modell stödjer inte talet. De räknar med samma antagande: "under our assumptions about the production function" (FEDS 2020-060, s. 10). Dallas sätter kapitalets andel till 0,38 ur samma serie som agenten.
- Den uppmätta inkomsten i huvudkällan beror på metoden: +0,33 (0,98), +0,60 (0,32) eller +2,83 (0,52) (tabell 9 och D11). Den sista tabellen nämns inte.
- Den enda direkta skattningen för hela USA ger 2,7 med band −2,2 till 8,4 (Dallas Fed, juli 2025).

**Viktigt 3. "Samma tal åt båda håll" har svagt stöd.** Agenten bygger det på ett brev från februari 2026. Huvudkällan från oktober 2026 mäter nedgången juni 2024–juni 2025 (tabell D3): 0,650 (0,417), 0,312 (0,659) och 2,892 (1,995). Inget är skilt från noll. Det nämns inte. P7N vilar på hur produktion räknas, inte på data.

**Viktigt 4. Golvet 0,3 är för högt.** Brookings 0,3–0,4 räknar in minskad konsumtion, bland annat att invandrare sparar mer av rädsla. Bara den förlorade produktionen ger 0,16–0,21. Därför 0,2.

**Mindre**
- Källans tal gäller tre år (mars 2021–mars 2024), inte fyra kvartal. Med andra slutmånader går det från omkring 0,4 till 1,0 (figur 9, s. 34).
- Med enkätdata blir talet 0,90 (0,79) och 0,72 (0,55), ingetdera säkert (tabell 2).
- Acemoglu och Restrepo 2017 (NBER 23077, bara sammanfattningen läst) finner inget negativt samband mellan åldrande och tillväxt. Studien saknas i listan.

### Är 67 procent av dagarna över noll för P7N ett problem?
Delvis. Tillväxten faller 0,03 procentenheter om året, så ett tioårssnitt släpar 0,13 efter. Utan släpet blir det 54 procent. Resten är verklig inbromsning. Men P7N ligger över noll i ett sträck 1976–1990 och 2000–2022. Visa det som en ständig motvind, inte som en händelse.

### Fenomenprovet för P7
Världsbankens serie bygger på samma folkräkningar och är omräknad i efterhand på samma sätt som dosen. Rätt sorts fenomen och rätt tecken (+1 för P7, −1 för P7N), men STÖDD säger lite. Med den rättade filen blir provet mer värt, men bara omkring 20 år blir kvar. Då kan domen bli EJ PRÖVBAR.

### Dubbelräkning för P7
Inget avdrag behövs. P3 drar redan bort arbetstimmarna, och ingen av de rangordnade doserna har en rangkorrelation över 0,31 med P7 eller P7N (`kod/p7_overlapp.py`).

### Exakt vad som ska ändras i P7 och P7N
1. `effekt_P7.json`, båda axlarna: `etikett` till **GROV** och `p10` till **0,2**. `median` 0,6 och `p90` 1,0 står kvar.
2. `dos_P7.csv`: byt till **`forslag/dos_P7_forslag.csv`** (byggs av `kod/p7_forslag_dos.py` och `kod/p7_forslag_slut.py`):
   - månader till och med december 1989: BLS egna publicerade månader
   - därefter tomt (UNKNOWN) till och med raden 2026-06-05
   - från 2026-07-02: agentens rader oförändrade. Senaste värdet är fortfarande 0,3577
   - 36 procent av dagarna får då rang
3. `omrakning`: skriv att Feds och Dallas modeller delar antagandet. Lägg till tabell D3 och D11.
4. Beskriv P7N som en ständig motvind.

**Väljer du i stället kontraktets 2.7**, som tillåter `RECONSTRUCTED_EXPOST`, kan agentens fil stå kvar. Då måste raderna 1990 till juni 2026 visas som efterhandsbild i själva listan.

## Mitt förslag
| Axel | Median | Spann | Etikett |
|---|---|---|---|
| P5 | inget | inget | SAKNAS |
| P7 | 0,6 | 0,2 till 1,0 | GROV |
| P7N | 0,6 (sänker) | 0,2 till 1,0 | GROV |

Måste P5 ha ett tal är det 0,0 (−0,2 till 0,3), GROV, och det ska heta "låg skuldtjänst". Ett tillstånd med effekten noll hör inte hemma i en rangordning.

## Det jag inte kunde kontrollera
- Skuldtjänstens publiceringsdagar före fjärde kvartalet 2024. FRED:s kalender visar bara 2025–2026.
- Feds harmoniserade fil i skicket före 1 juli 2026. Den är överskriven.
- BLS månadssiffror per åldersgrupp som de trycktes på 1970-talet. Jag har bara årssiffror för hela befolkningen.
- Garner 1996, Murphy 1998 och Acemoglu och Restrepo 2017 i fulltext.
- Citaten ur Mian, Sufi och Verner om att nedskuldning inte ger tillväxt. Jag hittade dem inte ordagrant.
- Avläsningen av figur C.1 är gjord ur en bild. Den kan ligga fel med någon tiondel, men slutsatsen är densamma i prov 2, som inte bygger på bilden.
