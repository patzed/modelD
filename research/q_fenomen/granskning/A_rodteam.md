# Rödteam, spår A_fysisk (pandemins fysiska väckning): försök att fälla kandidatmåtten

Uppdrag: Q-STATE-SELECTOR-DAILY-1870-2026, punkt 3. Granskar `kallor/A.md` mot `BRIEF.md`. 2026-12-22 (UTC).
Statet A_fysisk (enligt `states_v1.py`): väckning bara 2003-03-27 (SARS) och 2020-02-21 (COVID). UNKNOWN utanför episodfönstren
SARS 2003, ebola 2014, COVID 2020–21 och mpox 2022–25. De exakta fönstergränserna står i `a_intensitet_v1_sammanfattning.json`
(sha256 cb5fb0e4…). Filen finns inte i containern, så gränserna är **overifierade** här.

**Inga tester av A_fysisk mot något mått har körts.** Inga mätvärden har räknats på eller runt väckningsdatumen, och inga
pandemispecialisttester (exit, återinträde, marknad) har gjorts. Allt nedan beskriver måttens egenskaper.

Skript (alla körda med `python3 -I` från repot, utdata i `granskning/A_rodteam_logg/`):

| Skript | Innehåll | sha256 |
|---|---|---|
| `scripts_A/rodteam_A_1.py` | DON: stickprov 30 poster (20 URL-daterade + 10 webbdaterade, seed 20261222) mot sidans `span.timestamp` (hämtad från www.who.int); textdatum efter publicering; DonId-år | `568fcf94ca509611feac1daf8c0db8519b30954180d093ab34b2da8774c6320b` |
| `scripts_A/rodteam_A_2.py` | DON: rekonstruerat datum mot inledande datumrad i texten, alla 3 217 poster; SARS-posterna feb–apr 2003 | `c2e91a4a909c5ff46eec57dd020b2743dae28a99ecddbe4e9e26a497e241d84e` |
| `scripts_A/rodteam_A_3.py` | DON: antal per patogen och år, andel med fallsiffror och hänvisning till kumulativa listor | `09bd2b11ea42abb8a6b551553cbc9343b0e2172a8e27984a8dc3d885e55a1d27` |
| `scripts_A/rodteam_A_4.py` | STMF-spegeln: länder med ≥3 veckor över 1,25 × median för samma vecka de 5 föregående åren, per år (specificitet) | `dee732f447439b138ecb3e204505d6308073707e56e8ff48cdd8cd5aec3a4104` |

Ny fil: WUPI gick nu att hämta från FRED (`fredgraph.csv?id=WUPI`, HTTP 200). Den ligger i
`granskning/A_rodteam_data/wupi_fred_20261222.csv`, sha256 `b4922f0bb6dfcef6baad50faad3a9cbebd9732fd82195d0806c7cc9d61414312`.
Filen har 123 kvartal, 1996Q1–2026Q3.

---

## 0. Strukturellt problem som gäller alla mått: fönstren är valda i efterhand

A_fysisk har bara värden i fyra fönster, och de är valda runt *kända* episoder. Det får två följder som slår mot varje
kandidat:

1. **Inga negativa episoder utanför fönstren.** H1N1 2009 (pandemifas 6, PHEIC), polio 2014, Zika 2016, ebola Kivu 2019 och
   ebola Bundibugyo 2026 ligger utanför fönstren. Där är A_fysisk UNKNOWN och får ingen rank. **Ebola 2026 är alltså inte en
   episod där statet "inte väcktes"**, utan en episod där statet saknar värde. Den får inte räknas som negativ. Detsamma gäller
   H1N1 2009.
2. **Varje mått på hur betydande en episod är blir positivt i alla fönster.** Fönstren valdes just för att episoderna var stora.
   Ett mått som PHEIC ("var det en internationell nödsituation?") kan därför knappt variera inom fönstren. Prövningen
   reduceras till frågan om A_fysisk väcktes i fönstret, och den frågan besvaras redan av statets definition. Det enda som
   återstår att jämföra är **tidpunkten** (ledtid) inom en episod.

Användbara episoder inom fönstren: SARS 2003, ebola 2014, COVID 2020, mpox 2022 och mpox 2024 (om 2024 ligger inom
fönstret 2022–25; overifierat). Statet väcktes i två av dem.

---

## 1. PHEIC-deklarationer (IHR 2005)

**Läckage.** Inga problem. Beslutsdatum, tillkännagivna samma dag. Inget revideras och inget sätts i efterhand.
Förbehåll: deklarationsdatumet för ebola 2014 (2014-08-08) är bara indirekt belagt i DON och overifierat mot primärsidan. Det
gäller också flera slutdatum, men de behövs inte, eftersom prövningen bara gäller aktivering.

**PIT.** Inga problem (0 dagars fördröjning). Ett förbehåll: PHEIC är ett *politiskt fördröjt* beslut. För COVID möttes
kommittén 22–23 januari 2020 utan att deklarera. Fördröjningen är ett mätfel i måttet, inte i PIT.

**Cirkularitet.**
- Serie: **delvis beroende.** Kommittén beslutar utifrån de nationella anmälningar (IHR-notifieringar) som WHO sammanställer.
  Samma uppströms rådata går till WHO:s SARS-listor, OWID mpox (som bygger på WHO:s mpox-data) och delvis JHU. Själva serien
  är dock ett binärt beslut och inte räkningar, så ingen tröskel på A_fysisks egna tal kan återskapa den.
- Mekanism: **i stort sett oberoende.** Kriteriet är "extraordinär händelse, risk för andra stater genom internationell
  spridning, kan kräva samordnad respons". Det är en sammanvägd bedömning i en kommitté, inte fördubblingstid eller D/C. Det
  ligger begreppsmässigt nära A_fysisks villkor "≥5 områden utanför ursprung". Det stärker fenomenvaliditeten men gör
  inte måttet definitionsmässigt identiskt.

**Dubbelräkning.** Liten. PHEIC är inte textosäkerhet och inte byggt av marknadsdata. COVID-PHEIC 2020 sammanfaller dock i
tid med allt annat som händer våren 2020, så den får inte användas för att validera andra states.

**Täckning.** Inget före 2007 (IHR trädde i kraft 2007-06-15), alltså ingen PHEIC för SARS 2003. Inom A:s fönster finns ebola
2014-08-08, COVID 2020-01-30, mpox 2022-07-23 och mpox 2024-08-14. Alla fyra fönster med möjlig PHEIC har alltså en PHEIC
(se §0.2). Måttet saknar negativa fall inom fönstren. Kommittémöten *utan* deklaration (COVID 22–23 jan 2020, MERS
2013–15, gula febern 2016, ebola Equateur 2018) är de enda tänkbara negativa fallen, och deras datum är inte hämtade.

**Bedömning: HÅLLER MED VILLKOR**, men bara som mått på *tidpunkt*, inte på träff och miss. Villkor att låsa:
1. Bara deklarationsdatum (dag), från 2007-06-15. Slutdatum används inte.
2. SARS 2003 utvärderas inte med PHEIC. Om WHO:s "global alert" 2003-03-12 (DON `2003_03_12-en`, verifierad) ska användas
   som ersättning för SARS måste det förregistreras som ett **annat instrument** och redovisas separat, aldrig poolat.
3. Ebola 2014-08-08 måste verifieras mot primärsida (WHO-uttalande) före låsning, annars märks det overifierat i resultatet.
4. Datum för kommittémöten utan deklaration hämtas och låses före testet, om de ska användas. Annars skrivs det uttryckligen
   att måttet saknar negativa fall.
5. Episoder utanför A:s fönster (H1N1 2009, polio, Zika, Kivu 2019, ebola 2026) räknas inte, eftersom statet är UNKNOWN där.

**Förregistrerbar prövning:** deskriptiv tabell per episod inom fönstren: PHEIC-datum, A_fysisks första väckning i fönstret
(eller "ingen") och ledtid i dagar. Inget p-värde, ingen AUC. n = 4 episoder med PHEIC, varav en (COVID) med väckning.

## 2. WHO:s pandemifas 6 (och fas 4–5) 2009

**Bedömning: FÄLLT som fenomenmått för A_fysisk.** Skäl: 2009 ligger utanför alla A-fönster, så statet är UNKNOWN och kan inte
jämföras. Fas 4 och 5 är dessutom overifierade, och fas 6 är bara delvis verifierad (primär-URL gav 404). Det är ett enda
datum. Fyndet är ändå viktigt: **den enda formellt deklarerade influensapandemin under IHR-perioden saknar A-värde.** Det är en
täckningsbrist i statet, inte i måttet.
Förregistrerbar prövning: ingen.

## 3. WHO DON-intensitet (rekonstruerade datum, `who_don_final.csv`)

**Läckage: datumrekonstruktionen.**
- Stickprov 30 poster (20 URL-daterade, 10 webbdaterade) mot sidans visade datum, som hämtades på nytt från www.who.int:
  **30/30 stämmer** (`A_rodteam_r1.txt`). Kontrollen är dock svag för URL-posterna, eftersom sidans datum och URL:en kommer ur
  samma CMS.
- Starkare kontroll: rekonstruerat datum jämfört med den inledande datumraden i texten, för alla 1 756 poster som har en sådan
  rad (`A_rodteam_r2.txt`). 10 avviker: 4 med 1 dag, 3 med 2–7 dagar och 3 större. De tre större:
  - `2003_02_02a-en`, "SARS multi-country outbreak – Update 18", ligger på **2003-02-02** men texten börjar
    "2 April 2003" (WHO:s pressmeddelande om resor till Hongkong och Guangdong). **URL:en är felskriven** (02_02 i stället för
    04_02). Posten hamnar sex veckor för tidigt, före namnet SARS fanns (15 mars), och mitt i den period där DON-räkning för
    SARS skulle mätas. **Det är framåtläckage i SARS-fönstret.**
  - `2007_02_20b-en`, "End of Ebola outbreak in Uganda", är i verkligheten 2008-02-20 (texten och API:t säger 2008). URL-året är fel.
  - `2003_07_04-en`, "Update 95 – SARS: Chronology of a serial killer": datumraden 2002-11-16 är händelsedatum i en
    efterhandskrönika. Publiceringsdatumet är rätt, men **posten är en efterhandsberättelse** och ska inte räknas som
    händelsebaserad övervakning.
- Felandelen är alltså låg (cirka 0,2 % av posterna med datumrad), men felen sitter i SARS-fönstret.
- Webbdaterade poster: 74 rader har webbdatum lika med API-datum åren 2021 och 2024. Stickproven (2021-DON314–338) visar
  textdatum strax före publiceringsdatumet, alltså rimliga och inte kvarvarande migreringsdatum.
- DonId-år skiljer sig från datum i 11 poster. Det är WHO:s numrering och påverkar inte datumen (bekräftar källrapporten).

**Läckage: textrevideringar.** 71 av 3 217 poster har ett datum i texten som ligger efter publiceringsdatumet, 49 av dem mer än
2 dagar efter. De största är stavfel i årtal (1997_01_02 "30 December 1997" är rimligen 1996) och 1997 års poster som hänvisar
till WER-nummer från senare under året (till exempel 1997_03_21c, mpox i Kongo, som hänvisar till WER 25 oktober 1997). **Posten
`1997_03_21c-en` är alltså skriven, eller omskriven, minst sju månader efter sitt datum.** Gamla titlar har inte ändrats i
efterhand: inga poster före 2022-11-28 har bytt "monkeypox" mot "mpox", och SARS-namnet används först från 2003-03-16. Text
ändras efter publicering (LastModified median 68 dagar), men det finns inga vintages, så omfattningen kan inte mätas mer än så.

**PIT.** Med rekonstruerade och rättade datum finns ingen publiceringsfördröjning. API-datumet får aldrig användas (§0 i
källrapporten bekräftad).

**Cirkularitet** (`A_rodteam_r3.txt`).
- SARS 2003: 86 DON med SARS i titeln, varav 69 med fallsiffror och 58 som hänvisar till kumulativa tabeller eller listor. Det är
  **samma WHO-siffror** som A_fysisks SARS-källa. Serie: **beroende.** Mekanism: publiceringstakten styrs av samma
  fallutveckling.
- Ebola 2014: 62 DON, 55 med fallsiffror och 46 som hänvisar till lägesrapporter eller tabeller. A:s ebola-data kommer i sin tur
  från WHO:s lägesrapporter. Serie: **beroende.**
- Mpox 2022: 8 DON, varav 5 med fallsiffror. OWID mpox bygger på WHO-data. Serie: **beroende**, och dessutom för gles.
- COVID: 6 DON, 2020-01-05 – 2020-01-21 ("Pneumonia of unknown cause", "Novel Coronavirus – China/Thailand/Japan"). Därefter
  **inga COVID-poster alls under 2020**, eftersom WHO gick över till lägesrapporter. Måttet är redaktionellt censurerat en
  månad före COVID-fönstrets kärna.

**Dubbelräkning och validitet.** Intensiteten är inte monoton i fenomenet: den största episoden (COVID) har 6 poster, SARS har
86 och H1N1 2009 har 73. Publiceringstakten bestäms av redaktionella regimer (källrapporten nämner skiften 2003–09,
2014–16 och från 2018), inte av hur stor spridningen är.

**Bedömning: FÄLLT som fenomenmått för A_fysisk.** Skäl: (1) beroende i serien i alla episoder inom fönstren där måttet har
data (SARS, ebola 2014, mpox), inte bara SARS; (2) censur för COVID, den enda andra väckningen; (3) icke-monoton
redaktionell intensitet; (4) ett dokumenterat datumfel som flyttar en SARS-post från april till februari.
Om DON ändå ska användas i något annat syfte (till exempel som rå händelselista för ett framtida bredare A-state) gäller
följande villkor: datum = inledande datumrad i texten när den finns och avviker mer än 1 dygn från URL-datumet (rättar de 10
fallen), efterhandskrönikor uteslutna (titel "Chronology" och liknande, lista låst i förväg), och bara räkning av poster,
aldrig siffror ur texten.
Förregistrerbar prövning: ingen för A_fysisk.

## 4. Veckovis dödlighet (HMD STMF-spegel, World Mortality Dataset, OWID excess mortality)

**Läckage.** Låg risk för datumläckage, eftersom referensveckan är fast. Två varningar: OWID:s P-poäng använder en baslinje som
projicerats från 2015–2019. Det är före händelsen och därför inte läckande, men modellvalet gjordes 2020. Fasta trösklar
satta efter att man sett 2020 är läckande och måste låsas före testet.

**PIT.** Ingen vintage i någon av de tre (STMF-spegeln är en slutlig version, WMD revideras löpande i git och OWID-arkivet är
fryst). Registreringsfördröjningen är 2–8 veckor plus sena efterregistreringar (overifierat per land). **Som fenomenmått
(ground truth) är det acceptabelt** att data blev kända senare, förutsatt att jämförelsen görs på *referensvecka* och inte på
publiceringsdag och att ingen regel använder måttet i realtid. Det måste skrivas uttryckligen i förregistreringen.
Månadsdata (WMD för många länder, OWID) och veckodata får inte göras om till dagliga mätningar. En väckningsdag jämförs med
sin ISO-vecka eller sin månad.

**Cirkularitet.**
- Serie: **oberoende i datakedjan** (dödsregister, inte fallrapporter). På händelsenivå finns en partiell överlappning: COVID-
  dödsfall i JHU, som ingår i A:s D/C ≥ 1 %, är en delmängd av registrens dödsfall 2020. Det gäller bara villkoret D/C, inte
  spridningsvillkoren.
- Mekanism: **oberoende.** Dödlighet på befolkningsnivå med annan ledtid (dödsfall kommer 2–4 veckor efter smitta).

**Validitetsproblem (fäller nästan).**
- *Fenomenet stämmer inte.* A:s "allvarlig dödlighet" är en kvot (D/C, alltså dödlighet bland fall). Överdödlighet mäter
  befolkningsbörda. SARS 2003 (omkring 800 döda globalt, overifierat här), ebola 2014 (dödsfallen i Västafrika, utanför alla
  STMF/WMD-länder) och mpox (få dödsfall) kan aldrig synas. **Bland A:s fönster kan måttet bara registrera COVID.**
- *Täckning.* STMF-spegeln har en 5-årsbaslinje för bara 2 länder (FIN, NLD) till och med 2004, så 2003 kan inte mätas
  (`A_rodteam_r4.txt`). WMD och OWID börjar 2015 respektive 2020.
- *Låg specificitet.* Antal länder med ≥3 veckor över 1,25 × baslinjen: 2017 = 12 av 32 (influensa), 2015 = 6, 2018 = 4, mot
  2020 = 25 av 34. Små länder (ISL, LUX) slår i nästan alla år och måste viktas eller uteslutas. Värmeböljor (till exempel
  2003, som inte kan mätas här) ger samma signal.
- *Nationellt, inte internationell spridning.*

**Dubbelräkning.** Överdödligheten 2020 drivs av samma episod som allt annat som aktiveras våren 2020. Måttet får därför bara
användas för A_fysisk och aldrig som bekräftelse av andra states som råkar vara aktiva samtidigt.

**Bedömning: HÅLLER MED VILLKOR, bara för COVID 2020 (n = 1).** Villkor att låsa:
1. Fenomenet omformuleras ärligt till "överdödlighet på befolkningsnivå i flera länder utanför ursprungslandet". SARS, ebola
   2014 och mpox redovisas som "kan inte mätas" och inte som missar eller träffar.
2. Källa: STMF-spegeln (sha256 enligt `SHA256SUMS.txt`) som primär, WMD som kontroll. OWID bara som tredje kontroll, eftersom
   OWID förekommer på båda sidor (mpox-källan).
3. Baslinje: median för samma ISO-vecka de 5 föregående åren, ur samma fil. Tröskel och minsta antal länder låses före testet.
   ISL och LUX utesluts (eller en befolkningsgräns låses).
4. Jämförelse på referensvecka (ISO-veckan som innehåller väckningsdagen och de k följande veckorna, där k låses). Ingen
   omvandling till dagliga mätningar, ingen PIT-tolkning.
5. Bara aktivering. Ingen exit, inget återinträde.

**Förregistrerbar prövning:** deskriptiv. Antal länder över tröskeln per ISO-vecka 2020-v1…v26, med väckningsveckan
markerad, plus samma tabell för en referensperiod utan A-värde (2017 och 2018, influensa) som specificitetsreferens. Inget
signifikanstest.

## 5. Årlig dödlighet (HMD Norge 1846–2024, CDC/NCHS USA 1900–2018)

**PIT.** Årsdata blev kända året efter och är sentida rekonstruktioner. Det är acceptabelt för ground truth men inte för
dagsjämförelse.
**Cirkularitet.** Oberoende i både serie och mekanism.
**Validitet och täckning.** A_fysisk har värden bara åren 2003, 2014 och 2020–2025. Den amerikanska serien slutar 2018, så den
överlappar bara 2003 och 2014, år då USA hade några få SARS-fall och två ebola-dödsfall. Där finns ingen information.
Norge: 2020 har kvoten 0,98 mot 5 års median (källrapportens sanitetskontroll), alltså syns inte COVID. Måtten når 1846 och
1900 men **A_fysisk har inget värde där.** Årsvärden får dessutom inte jämföras med dagliga väckningar.

**Bedömning: FÄLLT** som fenomenmått för dagens A_fysisk. Skäl: ingen överlappning med statets täckning som ger information,
låg specificitet och bara årsdata. Kan sparas som årligt kontext- eller kontrollmått om A_fysisk någon gång definieras om
bakåt mot 1870. Då krävs ett nytt state och en ny förregistrering.
Förregistrerbar prövning: ingen.

## 6. WUPI (World Pandemic Uncertainty Index, FRED)

**Data (ny hämtning).** 123 kvartal, 1996Q1–2026Q3. **57 % av kvartalen är exakt 0**, och minsta värde över noll är 0,042.
Serien är alltså kvantiserad i några få omnämnanden per kvartal och mycket gles.
**Läckage.** Ordlistan med pandemiord (sjukdomsnamn som SARS, H1N1, Ebola, Zika och Covid) konstruerades enligt minnet år 2020,
*efter* episoderna. Det är **overifierat**, eftersom artikeln inte nåtts. Om listan består av namnen på kända episoder är måttet
efterhandsdefinierat på samma episoder som A:s fönster valdes runt (§0).
**PIT.** Kvartal, publicerat cirka 2 veckor efter kvartalet. Revideringar okända (ALFRED nås inte). Väckningen 2003-03-27 ligger
fyra dagar före kvartalsslutet, så Q1-värdet är nästan helt från tiden före väckningen. Kvartalsvärden får inte göras om till
dagliga mätningar.
**Cirkularitet.** Serie: oberoende (EIU-landrapporter). Mekanism: **svag.** Måttet mäter ekonomisk osäkerhet om pandemi i
landrapporter, inte fysisk spridning eller dödlighet.
**Dubbelräkning.** Samma metod och författarkrets som WUI och EPU-familjen (Baker–Bloom–Davis och Ahir–Bloom–Furceri). EPU-
kandidater finns i spår D (EPUNATSEC, EPUINDXD) och F (EPUTRADE). WUPI mäter alltså i grunden "osäkerhet i text" och skulle
dubbelräkna samma osäkerhetsdimension över states.

**Bedömning: FÄLLT.** Skäl: led 2 brister (osäkerhet, inte fenomenet), troligen efterhandsvald ordlista, kvartalsfrekvens mot
två dagliga väckningar, 57 % nollor och dubbelräkning med EPU-familjen.
Förregistrerbar prövning: ingen. Får möjligen redovisas som kontext.

---

## 7. Vilken statistisk prövning är alls möjlig?

- Antal väckningar: 2. Episoder inom fönstren utan väckning: ebola 2014, mpox 2022 och (om inom fönstret) mpox 2024. Ebola 2026
  och H1N1 2009 ligger **utanför** fönstren (UNKNOWN) och får inte användas som "ej väckt".
- Ingen inferens är möjlig: inga p-värden, ingen AUC, ingen precision eller recall med konfidensintervall. Med n ≤ 5 episoder
  skulle varje sådan siffra vara meningslös. Den skulle också i praktiken mäta hur fönstren valdes (§0).
- Möjligt och förregistrerbart:
  1. **PHEIC-tabell per episod** (ebola 2014, COVID, mpox 2022, mpox 2024): deklarationsdatum, första väckning i fönstret eller
     "ingen", ledtid i dagar. SARS redovisas separat med "global alert" 2003-03-12 som ett annat instrument, om det låses.
  2. **Överdödlighet COVID 2020**: veckotabell enligt §4 med specificitetsreferens 2017–2018. Övriga episoder redovisas som
     "kan inte mätas".
  3. Alla episoder, även de som inte väcktes, ska stå i samma tabell. Inga episoder får läggas till eller tas bort efter att
     resultatet har setts.
- Grundfrågan som rödteamet lämnar till ägaren: A_fysisk kan inte prövas meningsfullt så länge den är UNKNOWN utanför
  efterhandsvalda fönster. En verklig prövning kräver att statet får värden kontinuerligt (minst 2007– med PHEIC som jämförelse,
  helst 1996– med en ren DON-baserad händelselista). Det är en ändring av statet och ingår inte i det här uppdraget.

## Sammanfattning

1. PHEIC: HÅLLER MED VILLKOR, bara som tidpunktsmått (ledtid) för 4 episoder inom fönstren. SARS 2003 saknas (före IHR). Inga negativa fall inom fönstren.
2. Pandemifas 6 (2009): FÄLLT. 2009 ligger utanför A:s fönster (UNKNOWN), och datumen är delvis overifierade.
3. DON-intensitet: FÄLLT. Serien bygger på samma WHO-fallsiffror i SARS, ebola 2014 och mpox, inte bara SARS. COVID har inga poster efter 2020-01-21.
4. DON-datum: 30/30 i stickprovet stämmer, men kontrollen mot texternas datumrader hittar 10 fel. Bland dem ligger SARS "Update 18" (2 april) på 2003-02-02, vilket är läckage.
5. Veckovis överdödlighet: HÅLLER MED VILLKOR, bara för COVID 2020 (n = 1), på referensvecka och med låst baslinje. Låg specificitet (influensan 2017 slog i 12 av 32 länder).
6. Årlig dödlighet (Norge, USA): FÄLLT. Ingen informativ överlappning med A:s täckning, och bara årsdata.
7. WUPI: FÄLLT. Mäter textosäkerhet (EPU-familjen), har 57 % nollor, kvartalsfrekvens och troligen en efterhandsvald ordlista (overifierat).
8. Ebola 2026 och H1N1 2009 är UNKNOWN och inte "ej väckt". De får inte ingå som negativa episoder.
9. Bara deskriptiv episodjämförelse är möjlig. Huvudproblemet är att fönstren valdes i efterhand, inte bristen på mått.
