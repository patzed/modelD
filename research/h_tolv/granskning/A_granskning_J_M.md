# Granskning av J (lokal bankkris) och M (belåning och kort finansiering)

Granskad 2026-12-24. Underlag: `/tmp/claude-0/s/484125296427/scratchpad/tolv/J_M/`. Inget där är ändrat.
Granskade versioner (sha256, början): rapport e12e05d7, effekt_J dd4d835f, effekt_M 68e84427, dos_J 2f7e48a9, dos_M b2f042fe.

| Axel | Dom | Median | p10 | p90 | Etikett |
|---|---|---|---|---|---|
| J | **HÅLLER EFTER RÄTTELSE** | 0,041 (var 0,074) | 0,005 (var 0,017) | 0,12 (var 0,117) | GROV (var HARLEDD) |
| M | **HÅLLER EFTER RÄTTELSE**: SAKNAS står kvar, men skälen måste bytas | – | – | – | SAKNAS |

---

# J

## Rättelser som krävs
1. `effekt_J.json`: `median` 0.041, `p10` 0.005, `p90` 0.12, `etikett` "GROV".
2. `omrakning`: byt nivån vid k=1 mot tillskottet från k=0 till k=1 (se fynd 1). Regeln blir `max(0, 0,041 × dos_J − det som redan räknats i kanalen)`.
3. `dubbelrakningsregel`: ta ställning till K, inte bara C (fynd 5).
4. `bygg_J.py`, efter rad 49, två undantag:
   `p.loc[p["manad"] == "2025-09-01", "fran"] = pd.Timestamp("2025-12-06")`
   `p.loc[p["manad"] == "2025-10-01", "fran"] = pd.Timestamp("2026-01-23")`
   Stryk meningen "Det täcker även de publiceringar som blev försenade". Provat i min kopia: fem dagar ändras, mest 0,000002. Betyder inget för rangen.
5. Ordet "stängd" ska vara "stängd eller övertagen av staten" (fynd 7).
6. Rapportens tabell ska visa Kandracs huvudresultat, inte bara tabell 10 (fynd 3).

## Det som håller
- **Talen står i källan.** Tabell 11, s. 42: k=1 −0,0485 (0,0473) för 1988 och −0,0995 (0,0479) för 1992. Läst i text och i sidbild, i två kopior (FRASER och New York Fed).
- **Innebörden stämmer.** Ekvation 2: logaritmen av länets reala personinkomst år t+k, med tre års laggar före stängningen. Alltså nivå. θ är de friska bankernas inlåning genom länets inkomst.
- **Vägningen är rätt räknad:** −0,0737 (0,0337). Enkelt snitt −0,0740. De två talen skiljer sig inte statistiskt (z = 0,76).
- **Enheten är rätt.** FDIC:s tusental dollar mot personinkomst i miljarder, årstakt, som i källan.
- **Koden ger exakt samma fil.** Min egen omräkning dag för dag, 20 812 dagar, avviker som mest 0,0000005.
- **Stickprov mot kända stängningar:** Washington Mutual 25 september 2008, Silicon Valley Bank 10 mars 2023, Signature 12 mars 2023, First Republic 1 maj 2023. Alla slår igenom dagen efter och faller ur efter 365 dagar.
- **Ingen cirkularitet.** Dosen innehåller varken BNP, recessionsdatum eller börskurser.

## Fynd, allvarligast först

**1. Viktigt: 365-dagarsfönstret passar inte med k=1. Talet blir ungefär 1,8 gånger för stort.**
Källans k=1 mäter nivån mot läget *före* stängningen. Den innehåller därför det som redan hänt under stängningsåret (k=0): −0,0077 (0,0307) och −0,0580 (0,0325). Dosen börjar gälla först dagen efter stängningen och ligger kvar med full vikt i 365 dagar, men effekten ska gälla de *kommande* fyra kvartalen.
Tillskottet från k=0 till k=1 är −0,0408 och −0,0415. De två försöken är alltså nästan eniga: **0,041**.
Räknat på dagen, med källans årsvärden utlagda i tid, blir det 0,038 och 0,045 för en ny stängning och i snitt 0,034 över hela fönstret.
Felet är mindre än faktor två och går att rätta. Därför faller inte axeln.
Medelfelet på skillnaden är inte publicerat. Antar man korrelationen 0,5 mellan åren blir det 0,030, med 0,8 blir det 0,021.

**2. Viktigt: 1992 års försök är inte så rent som påstås.**
Stängningen skedde 30 oktober 1992. Ändå är helårseffekten 1992 (k=0) −0,058, alltså ungefär 1 % lägre årsinkomst i ett typiskt län, på två månader. Det skulle kräva cirka 6 % lägre inkomst i november och december. Nedgången började rimligen före stängningen. Det är ytterligare ett skäl att räkna från k=0. Året före växte dessutom de berörda länen 3,17 % mot 0,12 % för övriga.

**3. Viktigt: Kandrac 2014 är återgiven selektivt.**
Rapporten tar tabell 10 vid koncentrationen 0,32 och får 0,017. Det är snittet för alla län. Berörda län är mest storstadslän med 0,23, och då blir det 0,033. Bland bara berörda län är det noll.
Papperets huvudresultat saknas: inkomst per invånare −1,43 (0,30) för 2008 års fall vid 3,87 % inlåning, alltså 0,37 per procent. För 2009 blir det 0,02–0,05 och för 2010 0,007–0,085. Med indikatorvariabel −0,67 (0,13) vid 5,18 %, alltså 0,13. Studiernas spridning är därför större än 0,017–0,117.

**4. Viktigt: etiketten ska vara GROV.**
Steget från län till hela landet vilar på ett antagande som ingen källa stöder: att varken pengar, folk eller efterfrågan flyttar mellan länen. Jämförelser mellan län säger inget om det som är gemensamt för alla län. Personinkomst är inte BNP, och den innehåller bidrag som dämpar fallet. Allt vilar på 38 och 17 län i en delstat. Storleksordningen går att försvara, inte mer.

**5. Viktigt: avdraget nämner bara C, men K ligger i samma kanal.**
Regel D säger "det som redan räknats i samma kanal". K (hushållens skuldökning, 0,11) har rang i CH_CREDIT_FUNDING, och dess tal är en totaleffekt som också rymmer senare bankfall. Antingen dras den större av C och K av, eller så skriver ni ut varför K lämnas utanför. Det är ert beslut, men det måste stå före låsningen.

**6. Viktigt: en upprepning av studien gav andra tal (andrahand).**
Zakula 2012 (Göttingen Replication Working Paper 1/2012) ska ha fått andra koefficienter och svagare signifikans för just de friska bankerna, men behållit slutsatsen. Jag har bara läst sökutdrag, originalet gick inte att nå. Källagenten nämner den inte. Talet bör därför inte kallas säkert.

**7. Mindre: `FAILDATE` är inte alltid stängningsdagen.**
För 747 sparkassor under RTC (317 miljarder dollar) är det dagen staten tog över. Mediantiden till avveckling var 357 dagar. På toppdagen 3 februari 1990 är 85 % av dosen sådana, och 95 % avvecklades mer än 30 dagar senare. Ashcraft använder samma uppgifter, så dosen är förenlig med källan. Texten är det inte.

**8. Mindre: dosen är alla stängningar, talet gäller friska.** Källans eget tal för alla är −0,0170 (0,0066) i nivå och bara 0,006 från k=0 till k=1. Rapporten är öppen med det. Det är skälet till min lägre p10.

**9. Mindre:** inlåningen är från senaste kvartalsrapporten, alltså före uttagen. Dosen 2023 är därför för hög. Platte Valley räknas två gånger inom ett år (0,3–0,4 miljarder, betyder inget). Personinkomsten är dagens reviderade serie, vilket statusen redan säger. Storleken på revideringarna kunde jag inte mäta (ALFRED är spärrat).

**10. Provet:** `prov_J.csv` (andel olönsamma banker) kommer från samma myndighet men från bankernas rapporter, inte från listan över fall. Den är användbar. En bank som faller har ofta först räknats som olönsam, så en svag mekanisk koppling finns. Väntat tecken: plus.

## Mitt eget förslag för J
Median **0,041**, 10–90 % **0,005–0,12**, GROV.
- Medianen är skillnaden mellan två publicerade tal i samma tabell, och båda försöken ger samma svar.
- Golvet: Ashcrafts alla stängningar från k=0 till k=1 (0,006) och Kandrac utan samspel (0,003).
- Taket: källans nivå plus 1,28 medelfel (0,117) och Kandracs indikatortal (0,13).

---

# M

## Dom: SAKNAS är rätt svar i dag
Jag försökte fälla det och hittade tal som källagenten missat. Inget av dem går att lägga på en fri dos som finns fram till i dag och samtidigt mäter något utöver C. Två av rapportens fyra skäl håller däremot inte.

## Rättelser som krävs
1. **Skäl 1 ska bort eller skrivas om.** Friedman och Kuttner 1993 visar inte det som påstås (fynd 1).
2. **Nytt skäl 1:** Stock och Watson 2012, Brookings, tabell 7, s. 114. Stöten som mäts med TED-gapet och stöten som mäts med EBP (alltså C) har korrelationen **0,84**. Citat, s. 119: "the high correlations among the uncertainty and the liquidity/financial risk shocks preclude a compelling decomposition". Tabell 6, s. 112: TED-stöten förklarar inget av BNP-tillväxten 1984–2007 (R² −0,08).
   Adress: https://www.brookings.edu/wp-content/uploads/2012/03/2012a_Stock.pdf
3. **Skäl 4 ska nämna mäklarnas balansräkning** (fynd 2) och SR 428 (fynd 3), inte bara skuggbankerna.
4. **Goldberg 2020 ska in i studietabellen** (fynd 4). Den saknas helt.
5. `effekt_M.json`: byt `kalla_url`, `kalla_sida` och `citat` till Stock och Watson. `median`, `p10`, `p90` förblir null och etiketten SAKNAS.

## Fynd, allvarligast först

**1. Viktigt: Friedman och Kuttner är övertolkade.** Citatet står ordagrant på s. 50 (pdf-sida 52). Men:
- "Default risk" är där gapet mellan sämre och bättre företagscertifikat (P2 minus P1). Det är ett mått *inne i* den korta marknaden, inte EBP. Citatet säger alltså inget om C.
- Urvalet byts samtidigt från 1960–1992 till 1975–1992, så att 1974 faller bort. Emery 1994, som rapporten själv använder, säger att 1974 bär sambandet.
- Två sidor tidigare (s. 48, pdf-sida 50) står motsatsen med bankkapital och styrränta i modellen: "each spread has significant predictive power with respect to real output".

**2. Viktigt: mäklarna har en mätbar effekt i SR 422, men den går mest genom C.** Avläst ur figurernas vektorkurvor, inte med ögat:
- Lägre eget kapital hos mäklarna: 0,36 % BNP efter fyra kvartal för en stöt på 9,3 %. Det är **0,39 procentenheter per 10 %** (band 0,16–0,63).
- Lägre tillgångar: 0,17 % för en stöt på 5,9 %. Det är **0,29 per 10 %**, men bandet går från −0,02 till 0,59 och rymmer alltså noll.
- Författarna skriver själva att en stor del går "via the impact of equity on the default spread" (s. 32–33). I tabell 24 (s. 52), där kreditgapet hålls fast, är koefficienterna 0,01 och sedan −0,01. Summan är noll.
- Följd: överskottsregeln skulle ge M rang just de dagar då C är noll, alltså när källan säger att effekten inte finns.

**3. Viktigt: det finns publicerade tal utöver både C och B, men ingen användbar dos.** SR 428, tabell 3 kolumn 3, s. 21: mellanhändernas riskaptit har koefficienten 3,64 (signifikant på 1 %) för BNP ett år fram, med EBP, styrränta och inflation i regressionen. Därmed är påståendet att effekten "försvinner när C och styrräntan räknas bort" fel som allmän sats.
Måttet går inte att använda: det väger ihop mäklare, skuggbanker och affärsbanker, ökad belåning *sänker* det (tabell 2), och serierna har gjorts om sedan 2010. Författarna skriver att de inte har prövat orsaken (s. 22).
SR 398, tabell 4.1, s. 39: mäklarnas tillgångstillväxt 0,03 (10 %-nivån) med kreditgap, VIX, räntekurva och styrränta i regressionen. Bara ett kvartal framåt.

**4. Viktigt: Goldberg 2020 missades.** FEDS Note 17 juli 2020 är det bästa talet jag hittade: en åtstramning av mäklarnas kapacitet på 25,5 % (mars och april 2020, kontrollräknat i Feds egen datafil) har historiskt följts av "a 0.4 percentage point rise in the unemployment rate over the subsequent year". Med Okuns tumregel, två till ett (San Francisco Fed 2014-12), blir det ungefär **0,31 procentenheter BNP per 10 %**.
Tre skattningar hamnar alltså på 0,3–0,4 per 10 %. Storleksordningen är trovärdig.

**5. Viktigt: ingen av doserna räcker till i dag.**
- *Goldbergs index* finns bara september 1990 till april 2020. Jag räknade fram att det är exakt `positioner × prisbrus^(−0,278)`. Positionerna är fria hos New York Fed från 1998, men prisbruset för statsobligationer hittade jag ingen fri serie för. Enbart positionerna duger inte: i mars 2020 steg de 6 % medan indexet föll 17 %.
- *Mäklarnas eget kapital* i Fed-tabellen Z.1 är i dag en annan serie. Årsförändringarna 1986–2009 i 2010 års utgåva och i dagens har korrelationen **0,13**. För 2008 visar de −25 % och −3 %. SR 422:s tal kan inte läggas på dagens serie.
- *Mäklarnas tillgångar* är bättre (0,76), men där rymmer effekten noll, nollnivån finns inte i källan, och sambandet är bara prövat 1986–2010.
- *He, Kelly och Manelas kapitalkvot* slutar i december 2018.
- *Rapportens eget räntegap* har torkat ut. Räntan finns bara på 35, 36, 26, 41 och 36 % av bankdagarna 2022–2026, och på 13 % under 2006.

**6. Mindre: studier som hämtades men inte redovisas** (kontraktet kräver att alla listas): FEDS 2008-43, 2012-02, 2012-82, 2012-24, 2013-50, 2022-034, SR 346, 615 och 982, Dallas Fed 1101, Kashyap, Stein och Wilcox (FEDS 154, 1991), Kuttner (Chicago Fed 92-17) samt Stock och Watson (2001). Ingen av dem ändrar domen. FEDS 2008-43 mäter investeringar, inte BNP, för de 25 största finansbolagen.

**7. Dosfilen är rätt byggd.** Koden ger exakt samma fil. Min egen omräkning utan pandas ger samma 5 475 rader, största avvikelse 0,00005. Certifikaträntan publiceras en dag senare (Fed skriver "one-day lag"), och H.15 har täckt hela månaden senast den 8. `fran` stämmer.

**8. Skäl 2 och 3 håller:** tecknet byter efter 1984 (Lown med flera), och sambandet kom från 1974 och 1980 (Emery, Faust med flera).

**9. Provet:** `prov_M.csv` (utestående certifikat) saknar utskrivet tecken. Tecknet är inte givet, eftersom bolag kan ge ut *fler* certifikat när bankerna stramar åt. Så länge M saknar tal spelar det ingen roll.

## Mitt eget förslag för M
SAKNAS nu. Vill ni visa en kandidat utan rang: **0,3 procentenheter BNP per 10 % lägre kapacitet hos värdepappershandlarna, 0,1–0,6**, GROV. Dosen är Goldbergs index, 1990–2020, och UNKNOWN i övrigt.

## Det som kan ändra domen
Brunnermeier, Palia, Sastry och Sims (AER 2021) skiljer ett TED-gap från kreditgapet med månadsdata 1973–2015, alltså precis det som behövs. Jag kunde inte läsa det. Tidskriften och Princeton är spärrade, och jag provar inte fler värdar. Fulltexten ligger enligt sökningen hos sites.rutgers.edu och www.karthiksastry.com. Öppnas någon av dem bör figurerna för TED-stöten läsas av innan M får sitt slutliga svar.

---

# Inte kontrollerat
- AER-versionen av Ashcraft (2005), Zakulas upprepning, Goldbergs tidskriftsartikel och Brunnermeier med flera. Spärrade eller onåbara.
- Hur mycket personinkomsten reviderats. ALFRED är spärrat.
- Bandens konfidensnivå i SR 422. Den står inte i texten.
- Jag har inte jämfört någon dos med BNP, recessioner, kriser eller börskurser, och inte kört något fenomenprov.

Skript: `/tmp/claude-0/s/484125296427/scratchpad/tolv/granskning/A/skript/` (dos_J_egen.py, dos_M_egen.py, effekt_J.py, las_figur.py, fdic_koll.py, rtc_koll.py). Hämtade källor: `hamtat/`. Provad datumrättelse: `kopia/J_ratt/`.
