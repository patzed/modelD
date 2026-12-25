# TECH – rödteamsgranskning av kandidatmåtten (teknisk adoption)

Uppdrag: Q-STATE-SELECTOR-DAILY-1870-2026, spår TECH. Skriven 2026-12-22 (UTC) av rödteamsagent under CLAUDE-CODE.
Underlag: `kallor/TECH.md`, data i `data/TECH/` (oförändrade), nytt skript
`/home/user/modelD/research/q_fenomen/skript/TECH/rodteam_tech.py`
(sha256 `7f71b0448450db4c3e3c37fddfe1288798feb487746254a8dfdacfcf80f56946`, kört med `python3 -I`).
Två hjälpskript ligger i scratchpad (de läser bara variabler ur huvudskriptet): `extra.py` (konjunkturrensade
varianter) och `extra2.py` (järnvägstrafik). Arkiverade G.17-releaser hämtades från www.federalreserve.gov (tillåten
värd) till scratchpad för revideringskontrollen.

**Vad som INTE gjorts:** inget TECH-state har testats mot något fenomenmått, och ingenting har jämförts med
krisfönster, börsfall eller avkastning. Korrelationerna nedan gäller bara **konjunkturöverlapp** (mot INDPRO/BNP)
och **delat underlag** mellan kandidater. Det är just det rödteamet ska pröva.

Viktigt om forskarfrihet: rödteamet har sett *vilka år* varianterna aktiveras (avsnitt 4). Det betyder att valet av
variant redan har sett en del facit. Därför ska valet låsas efter det kriterium som anges här (konjunktur-phi och
regelns konstruktion), inte efter vilka år som "ser rätt ut".

---

## 1. Dom per mått (översikt)

| Mått | Som STATE-operationalisering | Som FENOMENMÅTT |
|---|---|---|
| BEA Y034 / Y034RA3 (info.-utrustning) | **HÅLLER MED VILLKOR** (konjunkturrensad variant, Y034 utan mjukvara, märkt REKONSTRUKTION eftersom vintage saknas) | **HÅLLER MED VILLKOR** (ex post, aldrig mot ett G.17-state) |
| A679 / B985 (med mjukvara) | **FÄLLT** före 2000 (mjukvaran är bakåtskattad) | **FÄLLT** före 2000; godtagbart 2000– |
| G.17 IPHITEK2S / IPG3344S | **HÅLLER MED VILLKOR** (kvoten HITEK/INDPRO, rullande fönster, PIT från arkiverade releaser) | **HÅLLER MED VILLKOR** (aldrig mot ett BEA-state) |
| NBER järnvägsmil A02F2A (byggda) | **HÅLLER MED VILLKOR** bara 1880–1911; 1870–79 UNKNOWN i PIT; konjunkturöverlappet är otestat | **HÅLLER MED VILLKOR** (en av tre järnvägsserier per par) |
| NBER A02082 (Poor 1912) | **FÄLLT** (sammanställd 1912 och identisk med CHAT railline) | **HÅLLER MED VILLKOR**, men utbytbar mot CHAT railline (räknas som samma serie) |
| NBER elproduktion M01128 | **FÄLLT** (mäter allmän aktivitet: korrelation 0,89–0,90 med INDPRO) | **FÄLLT** i rå form (samma data som CHAT elecprod) |
| NBER bilproduktion M0107 | **HÅLLER MED VILLKOR** (bil/INDPRO 1919–1941, REKONSTRUKTION) | **HÅLLER MED VILLKOR** (aldrig mot CHAT vehicle_car) |
| CHAT-komposit | **FÄLLT** (bara efterhandsdata, årsdata, slutar 2003) | **HÅLLER MED VILLKOR** (radiofel rättat, urvalsregel låst utan facit, minst 3 serier) |
| HATCH v1.5 | **FÄLLT** | **FÄLLT** för förregistrering (spegeln är overifierad, få observationer, återanvänder CHAT); bara beskrivande |
| PRMFGCONS | **FÄLLT** | **FÄLLT** |
| Patent (FRED PTMT 1992–2020) | **FÄLLT** | **FÄLLT** |

---

## 2. Per mått: bevis

### 2.1 BEA informationsprocessande utrustning (Y034RC1Q027SBEA nominell, Y034RA3Q086SBEA real)

**Läckage / bakåtskattning**
- Y034 (utan mjukvara) har ingen känd definitionsomläggning av samma storlek som mjukvaran 1999. A679/B985 innehåller
  mjukvara som enligt praxis bakåtskattades vid omläggningen 1999 (**overifierat i sessionen**). Därför FÄLLT före 2000.
- Hedonik: real tillväxt minus nominell tillväxt (median år-över-år) 1985–2005 = **+5,4 procentenheter per år**.
  En regel på real tillväxt med expanderande kvintil ger därför automatiskt lägre tröskel före 1985 och högre efter.
  Realtillväxten är modellberoende och lades i efterhand på av BEA:s prisindex för datorer.

**PIT**
- Allt är vintage 2026-11-25. ALFRED nås inte. Ingen BEA-vintage provad (FRASER, Survey of Current Business = möjlig
  väg, **ej provad**). Därför måste allt före 2026 märkas **HISTORISK REKONSTRUKTION**. Känt-datum ska vara
  kvartalets slut + 30 d (förhandsskattning, praxis) i en framtida PIT-version, men värdet är ändå senaste vintage.
- Den expanderande regeln kräver minst 20 kvartal, så första möjliga aktivering är 1952. 1947–1951 = UNKNOWN.

**Dubbelräkning (konjunktur), kvartal, år-över-år 1948–2026**

| Serie | korr. INDPRO | korr. BNP nom. | Regel: aktiv andel | phi mot INDPRO-högläge* |
|---|---|---|---|---|
| Y034 real | 0,57 | 0,50 | 0,19 | **0,25** |
| Y034 nominell | 0,52 | 0,60 | – | – |
| Y034 / BNP (nominell andel) | 0,34 | 0,30 | 0,07 | 0,05 |
| Y034 / all utrustning (Y033) | **−0,25** | −0,11 | 0,12 | −0,10 |
| Y034 real / INDPRO | – | – | 0,21 | −0,04 |
| **Y034 real-regel OCH andel av utrustning ≥95 % av max** | – | – | **0,04** | **−0,03** |

\* INDPRO-högläge = INDPRO år-över-år ≥ 60:e percentilen av sin egen expanderande historia. Det är ett mått på
allmän konjunktur, inte ett TECH-fenomen.

- Rå real Y034 överlappar konjunkturen (phi 0,25).
- Andelen av all utrustning rensar för mycket: den stiger när annan utrustning rasar i lågkonjunktur
  (aktiv 1980–83 och 2009) och blir motcyklisk (korr. −0,25, P(högläge | aktiv)=0,03).
- Andelen av BNP stiger mekaniskt i recessioner (aktiv 1982–83).
- Kombinationen (real tillväxt i översta kvintilen **och** nominell andel av utrustning ≥95 % av tidigare max) är
  nära konjunkturneutral (phi −0,03) och sällsynt (4 %).

**Dom STATE: HÅLLER MED VILLKOR.** Villkor att låsa:
1. Serier: Y034RA3Q086SBEA (real) och Y034RC1Q027SBEA/Y033RC1Q027SBEA (nominell andel). Inte A679/B985 före 2000.
2. Regel: aktiv i kvartal p om log(Y034RA3_p/Y034RA3_{p−4}) ≥ 80:e percentilen av sin expanderande historia ≤ p
   (minst 20 observationer) **och** (Y034RC1/Y033RC1)_p ≥ 0,95 × max över tidigare kvartal.
3. Frekvens: kvartal. Statet får bära *senaste kända kvartalsvärde* framåt, med datumet för kvartalet, men räknas
   aldrig som en daglig mätning.
4. Känt-datum: kvartalsslut + 30 d. Märkning: REKONSTRUKTION (senaste vintage) för hela perioden 1952–2026 Q2.
5. 1947–1951: UNKNOWN.

**Dom FENOMEN: HÅLLER MED VILLKOR**, som ex post-sanning (senaste vintage är godtagbar för ett fenomen). Får inte
paras med ett state byggt av G.17 (se 3).

### 2.2 G.17 IPHITEK2S (datorer, kommunikationsutrustning, halvledare) och IPG3344S (halvledare)

**PIT: revideringar, konkret uppmätt** (arkiverade releaser på www.federalreserve.gov/releases/g17/YYYYMMDD/g17.txt;
releaserna 2001-01-17, 2009-01-16 och 2016-01-15 finns och laddades ned):

| Mått (halvledare, säsongsjusterat) | I releasen då | Senaste vintage (IPG3344S) |
|---|---|---|
| apr→dec 2008 (release 2009-01-16, NAICS 334412-9) | 342,7→284,9 = **−16,9 %** | 28,46→20,14 = **−29,2 %** |
| sep→dec 2008 | 351,6→284,9 = −19,0 % | 27,07→20,14 = −25,6 % |
| jul→dec 2000 (release 2001-01-17, SIC "Semiconductors, printed circuit boards, and oth. elec. comps.") | 2920,7→3233,0 = **+10,7 %** | 5,60→6,35 = **+13,4 %** |

- Revideringarna är stora: i botten 2008 var den senare kända nedgången nära dubbelt så djup.
- Releasen 2001 är SIC-baserad. NAICS-aggregatet "Computers, communications equipment and semiconductors"
  bakåtskattades senare. En historisk serie på FRED är alltså både reviderad och omklassad.

**Hedonik / strukturbrott**
- Kvoten HITEK/INDPRO steg **1467 gånger** 1967–2026 (1970: 1,1; 1990: 12,8; 2000: 138; 2026: 1467).
- Med expanderande kvintil aktiveras IPHITEK2S **aldrig efter 2004** (0 av 88 kvartal), trots ny högsta nivå hela
  tiden. Orsaken: år-över-år låg på i snitt 0,22 1990–2005 men bara 0,09 2005–2026. Den expanderande
  80-percentilen (0,24) ligger kvar på 1990-talets nivå. Regeln i TECH.md är alltså strukturellt död efter 2004
  för G.17.
- Med rullande 20-årsfönster (80 kvartal) blir aktiva år 1994–2000 och 2026.

**Dubbelräkning**
- År-över-år mot INDPRO: IPHITEK2S 0,66, IPG3344S 0,67. Det är den högsta konjunkturkorrelationen av alla
  kandidater. phi mot INDPRO-högläge är 0,42 för båda.
- HITEK/INDPRO: korr. 0,34, phi 0,24. IPHITEK2S ingår själv i INDPRO (med en liten vikt), så kvoten rensar också
  bort den mekaniska delen.

**Dom STATE: HÅLLER MED VILLKOR.** Villkor:
1. Serie: IPHITEK2S/INDPRO (kvot). IPG3344S bara som delserie, inte som eget state samtidigt (dubbelräkning:
   korr. 0,89–0,93 med HITEK).
2. Regel: år-över-år (12 månader) för kvoten ≥ 80:e percentilen i ett **rullande 240-månadersfönster** och kvoten
   ≥ 0,95 × tidigare max. Inte expanderande fönster.
3. Frekvens: månad. Känt-datum: månadens slut + 17 d (observerat cirka 16 d).
4. PIT: kan göras PIT-säker genom att parsa arkiverade G.17-releaser (finns minst från 2001; första arkiverade
   release är **overifierad**, uppskattningsvis kring 1996–97). Det som var publicerat då används, även SIC-aggregat
   före NAICS. Före första arkivrelease: märk REKONSTRUKTION.
5. Första möjliga aktivering med rullande 240 månader: 1987 (serien börjar 1967). 1967–1986 är UNKNOWN, alternativt
   expanderande fönster bara fram till 1987 (lås ett av alternativen).

**Dom FENOMEN: HÅLLER MED VILLKOR** (ex post, senaste vintage). Får inte paras med ett BEA-state.

### 2.3 Järnvägsbyggande: A02F2A (byggda mil), A02082 (Poor 1912), CHAT railline

**Cirkularitet, nytt fynd:** CHAT railline är i praktiken **samma serie som A02082**:
- Korrelation mellan Δ CHAT railline (omräknat till mil) och A02082 är 0,999 (1831–69) och 1,000 (1870–79).
- Kvoten CHAT km / kumulativ Poor-mil är 1,58–1,62 alla år (= 1,609 km per mil plus en startnivå).
- Efter 1880 är korrelationen 0,79, alltså en annan källa (**overifierad**).
- CHAT railline och A02082 räknas därför som en och samma serie och får aldrig stå på var sin sida i ett par.

**Överlevnadsurval 1830–79 (A02F2A)**
- Summan 1870–79: A02F2A 41 453 mil mot Poor 39 712 (+4,4 %), och 1831–69: 0,93 av Poor.
- Årsvisa skillnader 1870-talet: 1872 +27 %, 1873 +27 %, 1874 +22 %. Toppen faller på 1872 i A02F2A men på 1871 i
  Poor.
- Överlevnadsurvalet syns alltså inte som en jämn nedskalning. Det syns som **omdatering**: linjer förs till
  byggår i efterhand. Med regeln (översta kvintilen och ≥95 % av max) är serierna oense bara om 1872, men det
  räcker för att flytta ett aktiveringsår.
- Båda är efterhandssammanställningar: Tenth Census på 1880-talet respektive Poor 1912. Bara A02F2A 1880– har
  enligt seriens noter en samtida källa (Railway Age, januarinumret året efter).

**Dubbelräkning:** i containern finns ingen konjunkturserie före 1919 (INDPRO börjar 1919, GDPA 1929). Överlappet
är därför **otestat**. Järnvägsbyggandet var den största enskilda investeringsposten 1870–1900, så risken är hög
att det sammanfaller med kredit- och B-states (1873, 1893). Det ska anges i förregistreringen som känd svaghet.

**Dom**
- A02F2A som STATE: **HÅLLER MED VILLKOR**. Bara 1880–1911. Årsfrekvens. Känt-datum 1 februari året efter
  (konservativt, eftersom Railway Age kom 1 januari). 1870–1879 = UNKNOWN i PIT-versionen, eventuellt redovisat
  separat som REKONSTRUKTION. Flödesregel: nivån ≥ 80:e percentilen av egen expanderande historia och ≥95 % av
  tidigare max.
- A02082 som STATE: **FÄLLT** (sammanställd 1912, ingen samtida version).
- Som FENOMEN: **HÅLLER MED VILLKOR**: högst en av {A02F2A, A02082/CHAT railline} i varje par. Ett
  järnvägsbyggstate får aldrig valideras mot CHAT railline.
- Möjligt oberoende fenomen för ett järnvägsstate är CHAT railtkm (godstrafik i ton-km, 1865–1993). Δlog railtkm
  korrelerar 0,29 med byggda mil 1870–1911. Det är trafik, inte bygge, men godstrafik är starkt konjunkturdriven
  och källan är **overifierad** (CHAT anger Mitchell). Paret kan därför bara förregistreras med villkor (se 3).

### 2.4 NBER elproduktion M01128 (1919–38) och CHAT elecprod

- CHAT elecprod och M01128 är samma underlag: korrelation 0,9988 i nivå och 0,994 i Δlog 1920–38. Kvoten är stabil
  (1,30e9→1,21e9 och glider långsamt, alltså samma källa med annan täckning eller enhet).
- Konjunktur: år-över-år mot INDPRO 0,89 (månad, n=228) och 0,90 (år). Elproduktionen 1919–38 är i praktiken ett
  mått på allmän industriell aktivitet.
- CHAT elecprod saknar 14 år 1903–1919.
- **Dom: FÄLLT** både som state och som fenomen i rå form. En kvot el/INDPRO vore en möjlig variant, men det är
  **overifierat** om dagens INDPRO-vintage 1919–38 innehåller el (i så fall blir kvoten delvis cirkulär). Den
  förregistreras inte nu.

### 2.5 NBER personbilsproduktion M0107 (1913–42)

- Konjunktur: år-över-år mot INDPRO 0,59 (månad, n=267) och Δlog per år 0,30. Bilproduktion är en
  hushållskapitalvara och kollapsar 1930–32 tillsammans med allt annat.
- Täckningsbrott: 1913–21 bygger på cirka 90 % av branschen enligt TECH.md. Det ger risk för nivåbrott.
- Mot CHAT vehicle_car (bestånd): Δbestånd mot produktion har korrelation 0,59 1914–41. Beståndet är definitionsmässigt
  integralen av produktion minus skrotning, så paret är **mekaniskt cirkulärt** även om serierna kommer från olika
  källor (registreringar mot fabriksproduktion).
- **Dom STATE: HÅLLER MED VILLKOR**: kvoten bil/INDPRO, månad, 1919-01–1942-03 (1913–18 UNKNOWN eftersom
  nämnaren saknas). Regel som för G.17 (år-över-år, expanderande fönster går inte att fylla med 20 års data, så
  lås: expanderande med minst 60 månader). Märk REKONSTRUKTION (publiceringsfördröjningen är **overifierad**).
- **Dom FENOMEN: HÅLLER MED VILLKOR**: aldrig mot ett state byggt av CHAT vehicle_car, och omvänt.

### 2.6 CHAT-komposit (Comin–Hobijn 2009, spegel)

**Radiodatafelet, bekräftat:** USA radio har 99 år med värde före 1938 och **alla är 0**. Första värdet över noll är
1938 (40 800). Konsekvenser:
- Radioboomen på 1920-talet syns inte alls, så kompositen får falska negativa år just under 1920-talet.
- Steget 0→40 800 ger oändlig log-tillväxt 1938 och skulle med den föreslagna regeln ge en falsk "spridningsboom"
  1938/39.

**Luckor:** elecprod saknar 1903–06, 1908–11, 1913–16 och 1918–19. Telefon saknar 1983–93. Mobiltelefon saknar
1981–83. Antalet tillgängliga serier ändras alltså från år till år, och en räknare ("antal tekniker i boom")
hoppar mekaniskt när serier kommer in och försvinner.

**Efterhandsurval:** att välja {el, bil, radio, telefon, tv, dator, internet} är ett urval med facit (vi vet att
just dessa blev allmänna tekniker). CHAT har 104 tekniker, varav många inte är GPT (sjukvård, stålprocesser).

**Cirkularitet inom CHAT:** railline = Poor (2.3) och elecprod = NBER el (2.4).

**Dom STATE: FÄLLT.** Bara efterhandsdata, årsdata, slutar 2002–03, ingen PIT.

**Dom FENOMEN: HÅLLER MED VILLKOR.** Villkor att låsa:
1. Radio < 1938 = saknas (NaN), inte 0. Generellt: ett värde 0 före seriens första positiva värde = saknas, och
   första observationen efter en lucka ger ingen tillväxt.
2. Urval utan facit: **primärt mått** = alla CHAT-serier för USA med minst 20 sammanhängande årsobservationer,
   utan att handplocka "GPT". **Sekundärt mått** (GPT-delmängden ovan) får redovisas men märkt "efterhandsurval".
3. Mått = **andel** av tillgängliga serier i spridningsboom (tillväxt i översta kvintilen av egen expanderande
   historia och nivå ≥95 % av tidigare max), inte antal.
4. Minst 3 tillgängliga serier, annars UNKNOWN.
5. Per par stryks de CHAT-serier som delar underlag med statet: railline mot järnvägsstate, elecprod mot elstate,
   vehicle_car mot bilstate, computer mot BEA- eller G.17-state (persondatorbestånd är ackumulerade inköp och
   produktion).
6. Årsfrekvens. State-aktiveringar aggregeras till kalenderår (andel aktiva perioder under året); ingenting görs om
   till dagar.
7. Täcker bara t.o.m. 2002–03. Efter det: UNKNOWN.

### 2.7 HATCH v1.5 (tredjepartsspegel)

- USA-rader har som källa OWID 32, GESDB 26, USGS 21, UNICEF 12, **CHAT 9**, med flera. HATCH återanvänder alltså
  delvis CHAT.
- Relevanta serier är glesa: Microcomputers n=33 (1984–2016), Household Internet n=24 (1993–2016), Smartphone
  n=9 (2011–19), Social media n=15 (2005–19).
- Spegeln är inte verifierad mot Zenodo (värden är inte tillåten).
- **Dom: FÄLLT** för förregistrering, både som state och som fenomen. Den kan användas beskrivande 2003–2016 om
  ägaren laddar upp originalet från Zenodo och sha256 stämmer.

### 2.8 PRMFGCONS (byggande av tillverkningsanläggningar, Census C30, 1993–)

- Regeln aktiveras 2007, **2008, 2009**, 2014, 2015 och 2022–2024. Den slår till mitt i finanskrisrecessionen
  2008–09, eftersom fabriksprojekt färdigställs med eftersläpning.
- År-över-år mot INDPRO −0,03, phi −0,09. Måttet är inte procykliskt utan ett eftersläpande kapex-mått som
  överlappar kredit- och kapex-states.
- Det är inte teknikspecifikt (alla fabrikstyper), och datacenterserien nås inte.
- **Dom: FÄLLT** både som state och som fenomen.

### 2.9 Patent (PATENTALLALLUTILITY, PATENTUSALLTOTAL)

- Bara 1992–2020, 29 årsvärden, slutar 2020.
- Beviljade patent speglar uppfinningar och USPTO:s handläggningskapacitet (balanser), inte spridning eller
  adoption. Mekanismen passar alltså inte fenomenet.
- KPST nås inte, och dess genombrottsindikator är framåtblickande (läckage).
- **Dom: FÄLLT** både som state och som fenomen.

(Utanför listan: AT&T:s bygginvestering 1914–36 har Δlog-korrelation 0,44 med INDPRO (n=17). Den är kort och
ej granskad vidare.)

---

## 3. Cirkularitet: vilka (state-familj, fenomen-familj) som är oberoende

Mätt beroende mellan BEA och G.17:
- Rå år-över-år-korrelation Y034 real mot HITEK: 0,73 (0,71 både 1968–99 och 2000–26).
- **Partiell korrelation givet INDPRO: 0,56.** Även efter att konjunkturen tagits bort delar de stor gemensam
  variation, vilket stämmer med delat underlag (Census-leveranser och prisindex). Mellan de konjunkturrensade
  varianterna (Y034/utrustning mot HITEK/INDPRO) är korrelationen 0,18.
- Slutsats: BEA×G.17 är **inte oberoende i serie** (delat underlag och gemensamma hedoniska prisindex) och inte
  heller i mekanism (inhemsk produktion och inhemsk investering i samma varor). Paret förregistreras **inte** som
  validering.

**(State, fenomen)-par som KAN förregistreras** (oberoende i serie och mekanism, med låsta villkor):

| # | State (familj, period) | Fenomen | Villkor / svaghet |
|---|---|---|---|
| P1 | G.17 HITEK/INDPRO, rullande 240 mån (1987–) | CHAT-komposit (primär, alla serier), **utan computer**, år, 1987–2002 | Kort överlapp (16 år). State aggregeras till år. G.17 märkt REKONSTRUKTION före första arkiverade release. |
| P2 | BEA Y034 konjunkturrensad (real-kvintil OCH andel av utrustning) (1952–) | CHAT-komposit (primär), **utan computer**, år, 1952–2002 | BEA = REKONSTRUKTION (senaste vintage). State aggregeras till år. |
| P3 | NBER A02F2A järnvägsmil (1880–1911, PIT) | CHAT railtkm (godstrafik), år, 1880–1911 | Källan till railtkm är **overifierad**. Godstrafik är konjunkturdriven, och konjunkturöverlappet går inte att testa före 1919. Redovisas som svagt test. |
| P4 | NBER bil/INDPRO (1919–1942, REKONSTRUKTION) | CHAT-komposit (primär) **utan vehicle_car och elecprod**, år 1919–1941 | Radio saknas före 1938, så det blir få serier; kräv minst 3, annars UNKNOWN. Låg styrka. |
| P5 (omvänt) | BEA Y034 konjunkturrensad | G.17 HITEK/INDPRO som fenomen | **FÅR INTE förregistreras** (se ovan). Får redovisas som deskriptiv samvariation, aldrig som validering. |

**Par som uttryckligen INTE får förregistreras:** BEA×G.17 (åt båda hållen); A02F2A eller A02082 × CHAT railline;
A02082 × CHAT railline (samma serie); NBER el × CHAT elecprod (samma serie); NBER bil × CHAT vehicle_car
(stock/flöde); varje par med PRMFGCONS, patent, HATCH eller CHAT som state; BEA mjukvara (A679/B985) före 2000.

---

## 4. Konjunkturrensade varianter: aktiveringsår (bara för spårbarhet, inte för validering)

- Y034 real (rå regel): 28 år, däribland stora delar av 1953–1984 samt 1995–2000, 2003, 2025–26. phi 0,25.
- Y034 real OCH andel av utrustning ≥95 % av max: 1955–57, 1960, 1969–70, 1976, 2000, 2025–26. Aktiv 4 %, phi −0,03.
- HITEK/INDPRO, expanderande: 1972–80, 1992–2000, 2003–04. Aldrig efter 2004.
- HITEK, rullande 20 år: 1994–2000 och 2026.
- Järnväg (flödesregel), A02F2A: 1850–52, 1854, 1869–72, 1881–82, 1887. Poor: 1850–53, 1856, 1869–71, 1881–82, 1887.

---

## Sammanfattning

1. Inget TECH-state har testats mot något fenomen. Bara läckage, PIT, cirkularitet och konjunkturöverlapp är prövade.
2. CHAT railline = Poor/A02082 (korrelation 1,000) och CHAT elecprod = NBER el (0,994). Inom varje par är det samma serie.
3. Radio i CHAT är 0 alla 99 år före 1938. Det döljer 1920-talets radioboom och ger en falsk boom 1938; ska vara NaN.
4. G.17 revideras kraftigt: halvledarnas fall apr–dec 2008 var −17 % i releasen och är −29 % i dag. PIT är möjlig från arkiverade releaser på federalreserve.gov.
5. G.17-regeln med expanderande fönster dör efter 2004 av hedonisk trend (0/88 kvartal). Kräver rullande fönster och kvoten mot INDPRO.
6. BEA och G.17 är inte oberoende (partiell korrelation 0,56 givet INDPRO) och får inte validera varandra.
7. Rå real Y034 och G.17 överlappar konjunkturen (phi 0,25 respektive 0,42). Y034 real och andel av utrustning tillsammans är neutral (phi −0,03).
8. HÅLLER MED VILLKOR: BEA Y034 (state och fenomen), G.17 HITEK/INDPRO (state och fenomen), A02F2A 1880–1911, bil/INDPRO 1919–42, CHAT-komposit (bara fenomen).
9. FÄLLT: elproduktion (allmän aktivitet, korrelation 0,9 med INDPRO), PRMFGCONS (aktiv 2008–09), patent, HATCH, A679/B985 före 2000, CHAT som state.
10. Förregistrerbara par: P1 G.17 → CHAT utan computer; P2 BEA → CHAT utan computer; P3 järnvägsmil → CHAT railtkm (svag); P4 bil/INDPRO → CHAT utan bil och el (svag).
11. Alla BEA-, G.17- (före arkivet), NBER- och CHAT-värden är historisk rekonstruktion. Inga års- eller kvartalsvärden görs om till dagar.
