# TECH – teknisk adoption: oberoende fenomenmått (källinventering)

Uppdrag: Q-STATE-SELECTOR-DAILY-1870-2026, spår TECH. Skrivet 2026-12-22 (UTC) av en underagent till CLAUDE-CODE.
Status: **bara källinventering och förslag. Inget är testat.** Trösklar nedan är förslag till förregistrering,
inte kalibrerade. Inga data har jämförts med krisfönster, börsfall eller avkastning.

Data: `/home/user/modelD/research/q_fenomen/data/TECH/` (sha256 för varje fil i `SHA256SUMS`;
sha256 för själva SHA256SUMS-filen: `8167fecf231702038afce41f669a63e7b24789351b1749c6616207485ef4d0f8`).
Skript (utanför datakatalogen): `/home/user/modelD/research/q_fenomen/skript/TECH/`
(`hamta_fred.sh`, `meta2.py`, `oversikt.py`, `an_chat.py`, `an_hatch.py`; körda med `python3 -I`).

## 1. Förslag till operationell definition av fenomenet

**Fenomen (TECH):** en ny allmän teknik (GPT) sprids snabbt i den reala ekonomin och syns som en investerings-
eller produktionsboom i just den tekniken. Det är ett *realekonomiskt* fenomen och mäts i fysiska enheter
(byggda järnvägsmil, kWh, producerade bilar, antal apparater, ett produktionsindex) eller i investeringsflöden i
nationalräkenskaperna. Det mäts **aldrig** med börskurser, värderingar, patentvärden från avkastning
(KPSS) eller tematiska aktieindex.

**Förslag till mätregel (förregistreras senare, trösklar ej kalibrerade):**
För varje teknikserie x i dess egen frekvens (år, kvartal eller månad, aldrig omräknad till dag):

1. Tillväxt g(p) = log(x_p / x_{p−1 år}) (år-över-år; för år: föregående år, för kvartal: 4 kv, för månad: 12 mån).
   För flöden (byggda mil, investering) används i stället nivån relativt sin egen historia.
2. **Spridningsboom i period p** om båda gäller, med expanderande fönster som bara använder perioder ≤ p,
   minst 20 observationer:
   a) g(p) (eller flödets andel av BNP/INDPRO) ligger i översta kvintilen av sin egen historia fram till p, och
   b) nivån eller andelen ligger på minst 95 % av sitt tidigare max (boomen pågår, inte bara en återhämtning).
3. Fenomenet i period p = ELLER över de serier som finns för perioden (se eratabell). Finns ingen serie för p →
   **UNKNOWN**, ingen rank.
4. Datering: varje värde får ett *känt-datum* = periodens slut + publiceringsfördröjning (tabell nedan).
   För validering av ett state-aktiveringsdatum d jämförs med den period som innehåller d (fenomenets sanna tid,
   ex post) och separat med senaste period vars värde var publicerat före d (PIT-version). Båda rapporteras.
5. Oberoendekrav mot statet: om ett framtida TECH-state byggs av en familj (t.ex. BEA-investering) får fenomenet
   bara mätas med en *annan* familj (t.ex. G.17-produktion eller CHAT-spridning). Därför delas måtten i tre
   familjer: **(I) investeringsflöden (BEA/NBER)**, **(II) fysisk produktion (G.17/NBER)**,
   **(III) spridning av bestånd (CHAT/HATCH)**.

**Eror (vilken serie som bär fenomenet):**

| Period | Familj I (investering) | Familj II (produktion) | Familj III (spridning) |
|---|---|---|---|
| 1870–1912 | järnvägsmil byggda (A02F2A, år) | – | järnvägsnät km (CHAT railline, år), telefoner från 1876 |
| 1913–1942 | telefonbolagens bygginvestering 1914–36 (år) | bilproduktion (mån 1913–42), elproduktion (mån 1919–38) | bilar, radio, telefon, el (CHAT, år) |
| 1943–1946 | **lucka** (BEA kvartal börjar 1947) | INDPRO finns men är inte teknikspecifik | CHAT (år) |
| 1947–1966 | BEA info.-utrustning (kv) | – (G.17 högteknik börjar 1967) | CHAT tv, el, bil (år) |
| 1967–2003 | BEA (kv) | G.17 högteknik 1967–, halvledare 1972– (mån) | CHAT dator 1981–, internet 1990– (år) |
| 2004–2026 | BEA (kv, t.o.m. 2026 Q3) | G.17 (mån, t.o.m. 2026-11); tillverkningsbyggande 1993– (mån) | HATCH (glest, t.o.m. ~2022) |

## 2. Kandidater (verifierade i containern 2026-12-22)

Förkortningar: Fördröjning = när värdet för period t blev känt. "Obs." = observerat i denna session (FRED-sidans
"Updated"-datum jämfört med senaste period). "Praxis" = känd publiceringspraxis, ej verifierad i sessionen
(markeras **overifierat**). FRED-URL = `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<ID>` (senaste
vintage). Alla FRED-filer ligger i `data/TECH/fred/<ID>.csv`, kolumner `observation_date,<ID>`.

### Familj I – investeringsflöden

| ID / namn | Frekvens | Första–sista | Fördröjning | Revideringar / PIT | Luckor | Åtkomst | sha256 |
|---|---|---|---|---|---|---|---|
| A02F2AUSA374NNBR Miles of railroad built, USA (NBER macrohistory a02f2a) | år | 1830–1952 | 1880–1952: Railway Age årsöversikt (nr av 1 jan året efter) enligt seriens noter → ca 0–1 mån. 1830–79: först känt via Tenth Census (1880-talet, publiceringsår **overifierat**) | **PIT-fel 1830–1879:** bara mil som fortfarande var i drift 1880 (överlevnadsurval, i efterhand sammanställt). Ingen vintage. | inga i serien | ja | 2cd80993…aea5 |
| A02082USA374NNBR Ökning av järnvägsmil (Poor's Manual 1912) | år | 1831–1911 | sammanställt 1912 → för 1870–1911 är dessa i praktiken efterhandsdata | ingen vintage | inga | ja | ddfd17e9…27f2 |
| A02133USA581NNBR Total spårmil (ICC) | år | 1890–1916 | **overifierat** | mätpunkt byter (30 juni / 31 dec) | – | ja | d6dcf53e…f8a0 |
| A0234BUSA398NNBR Telefonindustrins bygginvestering (AT&T) | år | 1914–1936 | **overifierat** (data lämnade direkt till NBER) | ingen vintage | – | ja | e305fbe7…bd28 |
| Y034RC1Q027SBEA Info.-processande utrustning (nominell, SAAR) | kvartal | 1947 Q1–2026 Q3 | Obs.: 2026 Q3 uppdaterad 2026-11-25 (~56 d). Praxis: förhandsskattning ~30 d efter kvartalet, sedan två till, årlig revision i september (obs.: årsserien uppdaterad 2026-09-30) | **kraftiga revideringar**; ALFRED-vintage nås inte (alfred.stlouisfed.org ej tillåten, `vintage_date` ignoreras av fredgraph) | inga | ja | 793cbc1a…6074 |
| Y034RA3Q086SBEA samma, real kvantitetsindex | kvartal | 1947 Q1–2026 Q3 | som ovan | kedjeindex; hedoniska datorpriser gör realtillväxten modellberoende | inga | ja | 4a259aa2…311c |
| A679RC1Q027SBEA Info.-utrustning + mjukvara (nominell) | kvartal | 1947 Q1–2026 Q3 | som ovan | **PIT-fel före okt 1999:** mjukvara räknades inte som investering förrän BEA:s omläggning 1999 och är bakåtskattad till 1959 (praxis, **overifierat i sessionen**). Använd Y034 (utan mjukvara) för strikt PIT före 2000 | inga | ja | 09932bac…5e28 |
| A679RA3Q086SBEA samma, real | kvartal | 1947–2013 Q1 | – | **utgången (DISCONTINUED)** | slutar 2013 | ja | 06387ddc…62af |
| A679RX1Q020SBEA / Y034RX1Q020SBEA real, kedjade 2017-dollar | kvartal | 2007–2026 Q3 | – | bara från 2007 på FRED | – | ja | 47db13dd… / edbe0e6e… |
| B985RC1Q027SBEA Mjukvara (IPP) | kvartal | 1959–2026 Q3 | som ovan | se PIT-fel 1999 | – | ja | 8f878a59…1ba6 |
| B935RC1Q027SBEA Datorer och kringutrustning | kvartal | 1959–2026 Q3 | som ovan | revideras | – | ja | 03f7e0a5…ad9f |
| Y033RC1Q027SBEA All utrustning (nämnare) | kvartal | 1947–2026 Q3 | som ovan | revideras | – | ja | f46ce879…cffe7 |
| GDP / GDPA (nämnare) | kv / år | 1947 / 1929– | som ovan | revideras | – | ja | 4d486572… / bfab3d23… |
| A679RC1A027NBEA, Y034RC1A027NBEA, B985RC1A027NBEA (årsvärden) | år | 1947/1946/1959–2025 | årlig revision sep (obs. 2026-09-30) | revideras | – | ja | 87d142f3… / 1e176837… / 6c204df7… |
| PRMFGCONS Privat byggande, tillverkning (Census C30) | månad | 1993-01–2026-10 | Obs.: okt 2026 uppdaterad 2026-12-01 (~31 d) | månatliga + årliga revideringar (praxis, **overifierat**). Inte teknikspecifik: fångar chip-/batterifabriker men även annat | – | ja | 229e16f0…6089 |
| **Datacenterbyggande** (Census C30, underkategori) | månad | **overifierat** (troligen 2014–) | ~30 d | – | – | **nej**: api.census.gov kräver nyckel (302 → missing_key), www.census.gov ej tillåten. FRED har ingen serie (sökt) | – |
| TLCOMCONS | månad | 2002–2026-10 | ~31 d | – | – | ja, men **förkastad**: det är "Commercial", inte kommunikation/datacenter | 1fc339ff… |
| Q10095USQ027NNBR Plant & equipment, totalt | kvartal | 1947–1967 | – | – | – | ja, **förkastad**: allmän kapex, inte teknikspecifik (dubbelräknar konjunktur) | 1113903c… |
| M0169BUSM174NNBR Verktygsmaskiner, leveranser | månad | 1937–1963 | – | – | – | ja, **förkastad** av samma skäl | 97b9ead5… |

### Familj II – fysisk produktion

| ID / namn | Frekvens | Första–sista | Fördröjning | Revideringar / PIT | Luckor | Åtkomst | sha256 |
|---|---|---|---|---|---|---|---|
| IPHITEK2S IP datorer, kommunikationsutrustning, halvledare (Fed G.17) | månad | 1967-01–2026-11 | Obs.: nov 2026 uppdaterad 2026-12-16 (~16 d) | månatliga revideringar av flera månader bakåt + årliga revisioner; NAICS-indelningen är bakåtskattad (infördes 2002, praxis **overifierat**). Hedoniska deflatorer. Ingen vintage här | – | ja | 772ac0ee…ef695 |
| IPG3344S IP halvledare och elektroniska komponenter | månad | 1972-01–2026-11 | ~16 d (obs.) | som ovan | – | ja | 45d42407…e935 |
| IPG2211S IP elkraft | månad | 1972-01–2026-11 | ~16 d (obs.) | som ovan; väderdrivet brus | – | ja | d62a7ede…501d83 |
| INDPRO (nämnare) | månad | 1919-01–2026-11 | ~16 d | som ovan | – | ja | 18803ae0…beadc |
| M01128USM247NNBR Elproduktion, miljarder kWh (NBER) | månad | 1919-01–1938-12 | **overifierat** | ingen vintage; säsong ej justerad | slutar 1938 | ja | a8c11e74…704c |
| M0107AUSM543NNBR Personbilsproduktion, tusental (Census/NBER) | månad | 1913-01–1942-03 | **overifierat** (källor: Survey of Current Business) | 1913–21 bygger på ~90 % av branschen | slutar 1942 (krigsstopp) | ja | a66f364a…a7b0 |
| A024AAUSA227NNBR Ökning telefontrådmil | år | 1956–1963 | – | – | bara 8 obs → **förkastad** | ja | 46fcbf74… |

### Familj III – spridning av bestånd

| Källa | Frekvens | Första–sista (USA) | Fördröjning | Revideringar / PIT | Luckor | Åtkomst | sha256 |
|---|---|---|---|---|---|---|---|
| **CHAT** (Comin & Hobijn 2009, NBER w15319), `FinalCHAT_72909.csv` via spegel `github.com/datasets/historical-adoption-of-technology` (commit 46df523b, licens ODC-PDDL). Fil: `data/TECH/chat/historical-adoption-of-technology.csv`, kolumner `country_name, year, <104 tekniker>`, 150+ länder | år | railline 1830–1995, telephone 1876–2003, telegram 1867–1987, vehicle_car 1900–2002, elecprod 1902–1993 (14 år saknas), radio 1938–1999 (före 1938 bara nollor från 1815 eller tomt – ser ut som datafel), tv 1946–2001, computer 1981–2002, internetuser 1990–2002, cellphone 1975–2002 | statisk databas publicerad 2009; källvärdets ursprungliga publicering okänd → **behandla som efterhandsdata** | ingen vintage; sammanställd i efterhand ur historisk statistik (Mitchell m.fl.). Originalet på nber.org kunde inte jämföras (värden ej tillåten); identisk sha256 i två oberoende GitHub-speglar | slutar ~2003; luckor i radio/el/telefon | ja (spegel) | 139844aa…0d75 |
| **HATCH v1.5** (Zenodo 7893867), via tredjepartsspegel `github.com/IlanStrauss/chat-extended-dataset` (commit 4323d476), `data/TECH/hatch/hatch_v1.5.csv`, brett format `ID, Spatial Scale, Region, Country Name, Technology Name, Metric, Unit, Data Source, Variable, 1700…2025` | år | USA: mest hushållsandelar (OWID), t.ex. Microcomputers 1984–2016, Household Internet 1993–2016, Smartphone 2011–2019, Social media 2005–2019; CHAT-kolumner återanvända | efterhand | **spegel ej verifierad mot Zenodo** (zenodo.org ej tillåten). Glesa år (n=6–40 för flera serier) | stora | ja (spegel) | fad68762…a3d3 |

### Patent

| Källa | Frekvens | Första–sista | Fördröjning | Revideringar / PIT | Åtkomst | sha256 |
|---|---|---|---|---|---|---|
| PATENTALLALLUTILITY (USPTO PTMT via FRED), beviljade utility-patent | år | 1992–2020 | beviljanden publiceras veckovis (praxis) men FRED-serien uppdaterades senast 2021-05-21 och slutar 2020 | ursprung = första uppfinnarens hemvist; serien är för kort för 1870-ambitionen | ja | 7e13c0e0… |
| PATENTUSALLTOTAL | år | 1992–2020 | som ovan | som ovan | ja | 05892124… |
| USPTO-tabell 1790– (uspto.gov) | år | 1790– | – | – | **nej** (uspto.gov ej tillåten). Ägaren kan ladda upp till Drive | – |
| KPST, Kelly–Papanikolaou–Seru–Taddy (AER:I 2021), `github.com/KPSS2017/Measuring-Technological-Innovation-Over-the-Long-Run-Extended-Data`, patentnivå 1836–2022 | år (issue_year) | 1836–2022 | – | **genombrottsindikatorn är framåtblickande** (5/10 års framtida textlikhet) → läckage; kan bara användas för räknade patent per år, inte för genombrott i realtid | **nej**: filen är Git LFS (310 MB); LFS-hämtning nekad av git-proxyn, och begäran om att lägga till repot nekades av auto-läget. Kräver ägarens godkännande eller uppladdning | – |
| Monthly NBER-patentserie | – | – | – | Sökt på FRED (NBER macrohistory), ingen hittad | – | – |

Uteslutna med avsikt (inte oberoende): KPSS-patentvärden (byggda av aktiekursreaktioner), Nasdaq-/Kelly
datacenterindex på FRED (aktieindex), alla värderingsmått.

## 3. Kända PIT-, läckage- och dubbelräkningsrisker (för fällningsagenten)

1. **Överlevnadsurval 1830–1879** i järnvägsbyggandet (bara linjer i drift 1880). För 1870–1879 bör PIT-versionen
   sättas till UNKNOWN eller märkas som efterhandsdata.
2. **BEA-omläggningar:** mjukvara (1999) bakåtskattad; alla BEA-värden här är senaste vintage (2026-11-25). Utan ALFRED
   finns ingen realtidsversion. Möjlig väg: arkiverade Survey of Current Business på fraser.stlouisfed.org (tillåten
   värd, ej provad här) eller ägaren aktiverar alfred.stlouisfed.org.
3. **G.17:** NAICS-serier bakåtskattade, hedoniska priser; revisioner varje månad. Ingen vintage hämtad.
4. **CHAT/HATCH:** sammanställda 2009/2023 ur historisk statistik → alla värden är efterhand. Duger som "sanning"
   för fenomenet ex post, inte som PIT-insignal.
5. **Cirkularitet:** om stateväljarens TECH-state byggs av BEA-investering får fenomenet inte mätas med BEA (och
   omvänt). BEA-investering och G.17-produktion delar delvis underlag (Census-leveranser) → inte helt oberoende;
   CHAT (fysiska bestånd) är den mest fristående familjen.
6. **Konjunkturdubbelräkning:** nivåer av investering och produktion faller i alla lågkonjunkturer. Därför kräver
   regeln andel (av BNP/INDPRO) eller egen historisk topp, inte bara tillväxt. Allmän kapex (plant & equipment,
   verktygsmaskiner) är förkastad av detta skäl.
7. **Frekvens:** inga år- eller kvartalsvärden görs dagliga; jämförelse sker per period.

## 4. Rangordning

1. **BEA informationsprocessande utrustning (Y034, real Y034RA3 + nominell andel av BNP), kvartal 1947–2026 Q3.**
   Längst sammanhängande, teknikspecifik, täcker dator-, internet- och AI-boomen. Svaghet: revideringar, ingen vintage.
   Mjukvara (A679/B985) bara som tillägg från 2000 i PIT-versionen.
2. **G.17 högteknik/halvledare (IPHITEK2S 1967–, IPG3344S 1972–), månad.** Snabbast publicerad (~16 d), fysisk
   produktion, annan familj än BEA → lämplig som oberoende kontroll om statet byggs av BEA (eller tvärtom).
3. **Järnvägsbyggande (A02F2A, år 1830–1952) + CHAT railline.** Enda dokumenterade fenomenmåttet för 1870–1912.
   PIT-fel 1870–79.
4. **CHAT-spridning (år 1870–2003), sammansatt:** antal tekniker i USA i snabb-spridningsfas (el, bil, radio, telefon,
   tv, dator, internet). Oberoende familj, men efterhandsdata och slutar 2003.
5. **El- och bilproduktion, NBER månad (1919–38, 1913–42).** Täcker elektrifiering och bilboomen på månadsnivå;
   korta serier.
6. **PRMFGCONS (månad 1993–).** Fångar fabriksboomen 2022–2026 men är inte rent teknikspecifik; bara sekundärt.
7. **Patent (FRED 1992–2020).** För kort; lång serie kräver uppladdning (USPTO) eller godkänt LFS (KPST). Lägst rank.
   Förkastade: TLCOMCONS, telefontrådmil, plant & equipment, verktygsmaskiner.

## 5. Öppet / kräver ägaren

- Census datacenterbyggande: kräver gratis Census API-nyckel eller uppladdning.
- KPST patentdata (1836–2022): kräver att ägaren godkänner repot i sessionen eller laddar upp filen.
- USPTO patent 1790–: uspto.gov ej tillåten; uppladdning till Drive.
- BEA/G.17-vintage: alfred.stlouisfed.org ej tillåten; alternativ FRASER-arkiv (manuellt).
- CHAT original på nber.org och HATCH på Zenodo kunde inte jämföras med speglarna.

## Sammanfattning

- TECH saknar operationalisering. Föreslaget fenomen: realekonomisk spridningsboom i en ny allmän teknik, mätt i tre
  familjer: investering (BEA/NBER), fysisk produktion (G.17/NBER) och spridning av bestånd (CHAT/HATCH).
  Inga börskurser och inga värderingar används.
- Regel (ej kalibrerad, ska förregistreras): tillväxt eller andel i översta kvintilen av egen expanderande historia
  plus nivå ≥95 % av tidigare max, i egen frekvens. UNKNOWN när ingen serie finns.
- 31 FRED-serier, CHAT och HATCH är nedladdade med sha256 (`data/TECH/SHA256SUMS`).
- Täckning: 1870–1912 järnväg (år), 1913–42 bil och el (månad), 1947–2026 BEA (kvartal), 1967–2026 G.17 (månad),
  CHAT 1870–2003 (år). Lucka 1943–46 utom CHAT.
- Största risker: överlevnadsurval i järnvägsdata 1870–79, BEA-bakåtskattning (mjukvara 1999), ingen vintage
  (ALFRED nekad), CHAT/HATCH är efterhandsdata, delat underlag mellan BEA och G.17.
- Ej nåbart: Census datacenter (nyckel), USPTO 1790– (värd), KPST (LFS och repo nekade), ALFRED.
- Rang: 1 BEA info.-utrustning, 2 G.17 högteknik, 3 järnvägsbygge, 4 CHAT-sammansatt, 5 NBER el/bil,
  6 tillverkningsbyggande, 7 patent.
