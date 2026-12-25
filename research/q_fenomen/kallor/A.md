# Spår A_FYSISK – pandemins fysiska väckning: oberoende fenomenmått (källinventering)

Uppdrag: Q-STATE-SELECTOR-DAILY-1870-2026 enligt `research/q_fenomen/BRIEF.md`. Underagent för spår A_fysisk, 2026-12-22 (UTC).
Fenomen som statet påstår sig mäta: *en smittsam sjukdom sprids internationellt med allvarlig dödlighet*.
Statet i dag (SEL-CLAUDE-1 v1.1) byggs av fallsiffror (JHU CSSE, WHO SARS-listor, ebola 2014, OWID mpox). Det är HIGH bara
2003-03-27 (två dagar, SARS) och från 2020-02-21 (COVID). Utanför episodfönstren är det UNKNOWN.

Det här är bara en källinventering. Inga tester mot A_fysisks aktiveringar har körts: de körs först efter förregistreringen
(punkt 4). Inga pandemispecialisttester, inget om exit eller återinträde. Filerna har bara lästs beskrivande: kolumner, datum,
luckor och en sanitetskontroll av att de årliga dödlighetsserierna innehåller kända pandemiår.

- Data: `research/q_fenomen/data/A/` (kontrollsummor i `SHA256SUMS.txt`)
- Skript (alla körda med `python3 -I`, utanför datakatalogen): `research/q_fenomen/scripts_A/`
  `fetch_don.py`, `redate_don.py`, `scrape_don_dates.py`, `merge_don.py`, `parse_ihr.py`, `sanity_annual.py`
- "Overifierat" betyder att jag inte har kunnat kontrollera uppgiften mot en primärkälla.
- Proxyn nekade (testat en gång): `data.cdc.gov`, `wonder.cdc.gov`, `www.mortality.org`, `ourworldindata.org`. Webbsöket
  pekade på `stacks.cdc.gov`, `iris.who.int` och `nber.org`, som inte finns på listan över tillåtna värdar.
- `fred.stlouisfed.org` och `fraser.stlouisfed.org` är tillåtna, men under arbetspasset (cirka 23:30–23:50 UTC) gav de bara
  anslutningsfel (HTTP/2 INTERNAL_ERROR, tomt svar). FRED-serierna nedan är därför verifierade via WebFetch av seriesidan,
  inte nedladdade.

---

## 0. Viktigt PIT-fynd: WHO:s DON-API har fel publiceringsdatum för cirka 2 300 av 3 217 poster

`PublicationDate` i WHO:s OData-API är **migreringsdatum** för stora delar av arkivet:
- 1996–2003 samt de flesta poster från 2019–2020 står som 2021-01…2021-07. Exempel: "Pneumonia of unknown cause – China",
  2020-DON229, står som 2021-01-27 men publicerades 2020-01-05.
- En andra migrering 2022–2024 gav till exempel `1998DON233` och `1999DON229` datumet 2024-03-14.
- `LastModified` är 2021-07 för 2 040 poster och duger alltså inte som vintage.

Ett fenomenmått som läser API-datumet rakt av ger både framåtläckage (gamla poster hamnar för sent) och falska kluster.
Rekonstruktionen i `who_don_final.csv` tar datum i den här ordningen:
1. datum i `UrlName` (`yyyy_mm_dd`, 1 957 poster, eller `d-month-yyyy`, 523 poster)
2. datumet som visas på who.int-sidan (`span.timestamp`), skrapat för alla övriga 736 poster
3. första datumet i texten: en post (2021-07-21, avian influenza). Sidan saknade tidsstämpel, så datumet är approximativt.

Kolumnen `date_source` anger vilken regel som användes för varje rad. Tio rader har ett DonId vars år skiljer sig från
datumet, men det beror på WHO:s inkonsekventa DonId-numrering. URL- och webbdatumen är rimliga.

---

## 1. WHO Disease Outbreak News (DON), hela arkivet

| Fält | Värde |
|---|---|
| Namn | WHO Disease Outbreak News |
| URL (direkt) | `https://www.who.int/api/news/diseaseoutbreaknews?$select=...&$orderby=PublicationDate asc&$top=100&$skip=N` (OData; samma innehåll på `/api/hubs/diseaseoutbreaknews`). Webbsida per post: `https://www.who.int/emergencies/disease-outbreak-news/item/<UrlName>` |
| Frekvens | Händelsestyrd. Posterna har dagsdatum (efter 2021 även klockslag), men det finns inte en post varje dag: cirka 40–280 per år |
| Första datum | 1996-01-22 ("1996 – Global Cholera Update"). Sista hämtade: 2026-12-20 (2026-DON638, MERS – China) |
| Antal | 3 217 poster |
| Publiceringsfördröjning | Ingen: datumet är publiceringsdagen. Efter 2021 skiljer sig DateCreated och PublicationDate med under 1 dygn (median 0) |
| Revideringar | Texten ändras i efterhand: för 80 % av posterna efter 2021-08 ligger LastModified mer än 1 dygn efter publicering (median 68 dagar). API-datumet är migrerat, se §0. Inga vintages finns |
| Luckor | Inga poster på upp till 51 dagar (2012-12-12 → 2013-02). Under COVID 2020 publicerade WHO lägesrapporter i stället för DON: bara 75 DON hela 2020, varav få om COVID. Publiceringstakten styrs av redaktionella beslut (fler korta uppdateringar 2003–2009 och 2014–2016, färre och längre från 2018) |
| Åtkomst | Ja (www.who.int tillåten). Kräver en User-Agent-header, annars 403 |
| Licens | WHO:s webbvillkor; fritt att läsa |
| Filer, sha256 | `who_don_raw.json` aa82408f21384664a91cd9283918b953860ad89723805f4d815a83cf877b97e4 · `who_don_index.csv` 3bee7d075812e3b87cca79f3fa4f3d5927da18a97cc1553bbc10869ac499d498 · `who_don_redated.csv` 8c4f4dc220393ca47e0c51cadfc15c95dd12bfd8914560d9ed94b09960e3c4c9 · `who_don_web_timestamps.csv` ccf05aa756ad229acdccfe818c4442fecba6535f3d2fe7e22abd2570cd5a50f7 · **`who_don_final.csv`** d1a7293302e7866041b0d4472bcecbfad1ec8bbc73143c5fb4c6f1d27b78fd0e |
| Kolumner (final) | `date_reconstructed, date_source, api_publicationdate, UrlName, DonId, Title`. I raw finns även Overview (HTML-text), Summary, DateCreated och LastModified |

Möjliga fenomenmått, för förregistrering: (a) antal DON om samma patogen under en rullande 28-dagarsperiod; (b) antal
olika länder i rubrikerna för samma patogen ("multi-country"); (c) DON som innehåller "Disease Outbreak Reported"
eller "global alert". Oberoende: **delvis**. WHO:s egna SARS-uppdateringar i DON innehåller samma SARS-fallsiffror som
A_fysisk bygger på (led 1 brister 2003). För COVID är serien nästan tom. Led 2 är i övrigt bra, eftersom DON är händelsebaserad
övervakning och inte bygger på fördubblingstider.

## 2. WHO PHEIC-deklarationer (IHR 2005), med datum

IHR (2005) trädde i kraft 2007. Någon PHEIC kunde därför inte deklareras för SARS 2003. För SARS finns WHO:s "global
alert" 2003-03-12 (DON `2003_03_12-en`, verifierad i datat).

| Händelse | Deklarerad | Verifiering | Slut |
|---|---|---|---|
| H1N1 | 2009-04-25 | DON `2009_04_25-en`, text: "constitutes a public health emergency of international concern" | 2010-08-10 (overifierat) |
| Polio, internationell spridning | 2014-05-05 | DON `20-February-2019-polio-png-en`: "On 5 May 2014 … declared" | pågående enligt DON 2019+; slutdatum overifierat |
| Ebola, Västafrika | 2014-08-08 | DON `2014_08_08_ebola-en`: kommittémöte 6–7 aug. Själva deklarationsdatumet är overifierat mot primärsida (gissad URL gav 404) | 2016-03-29 (overifierat) |
| Zika | 2016-02-01 | who.int news item `01-02-2016-who-statement-on-the-first-meeting-…zika…` svarar HTTP 200 | 2016-11-18 (overifierat) |
| Ebola, DRC Kivu | 2019-07-17 | WHO speeches-API 2019-07-17; DON 2019-DON198 och 2020-DON284: "on 17 July 2019 … declared" | 2020-06-26 (overifierat) |
| COVID-19 | 2020-01-30 | WHO speeches-API: DG:s uttalande 2020-01-30 | 2023-05-05 (news item svarar HTTP 200) |
| Mpox | 2022-07-23 | news item `23-07-2022-second-meeting-…monkeypox` svarar HTTP 200 | 2023-05-11 (overifierat) |
| Mpox, klad I | 2024-08-14 | news item `14-08-2024-who-director-general-declares-mpox-…` svarar HTTP 200 | 2025-09-05 (overifierat) |
| Ebola Bundibugyo, DRC och Uganda | 2026-05-17 | DON 2026-DON603 och 2026-DON615: "On 17 May 2026 … determined … PHEIC" | pågående? (overifierat) |

| Fält | Värde |
|---|---|
| URL | Se `pheic_events.csv` (källkolumn per rad). Kommittéöversikt: `https://www.who.int/teams/ihr/ihr-emergency-committees`. Gruppsidorna laddar listorna med JavaScript, så bara 2 länkar gick att tolka (`ihr_ec_statements.csv`) |
| Frekvens | Händelse med dagsdatum (9 deklarationer 2009–2026) |
| Första datum | 2009-04-25 |
| Publiceringsfördröjning | 0 dagar: tillkännages samma dag (presskonferens eller uttalande). Kommittén möts 1–3 dagar före |
| Revideringar | Inga. Datumen är beslutsdatum |
| Luckor | Inget före 2007. Också gula febern-, MERS- och ebola Equateur-kommittéerna möttes **utan** att deklarera PHEIC. Även de besluten är fenomeninformation, men datumen är inte hämtade (overifierat) |
| Åtkomst | Ja, via DON-texter och speeches-API:t (`https://www.who.int/api/news/speeches`, 2 122 poster) |
| sha256 | `pheic_events.csv` 7780e5c3e5e9f97e40771898a98bc6c5cf2b8f3fdfcd2c9cbd2dce38e05375ac · `ihr_ec_statements.csv` 4244588922c8b5e69477cb6bdeb144ea26eced471f1a27e5bc48e9b42c18f69b · sidor i `ihr_ec_pages/` (se SHA256SUMS.txt) |

## 3. WHO:s pandemifaser 2009

| Fält | Värde |
|---|---|
| Datum | Fas 4: 2009-04-27 (overifierat). Fas 5: 2009-04-29 (overifierat). Fas 6: 2009-06-11 (delvis verifierat: webbsöket citerar DG:s uttalande om höjning från fas 5 till 6, men primär-URL:en gav 404). DON finns för alla tre dagarna, men fastexten står inte i dem |
| Frekvens | Händelse med dagsdatum, 3 poster |
| Åtkomst | Delvis |
| sha256 | `who_pandemic_phase_2009.csv` e33359a5347df697977cbf30dd2ba2e78ded79d732b0680bec8175ad011c824a |

## 4. HMD Short-Term Mortality Fluctuations (STMF), veckovis död av alla orsaker – GitHub-spegel

| Fält | Värde |
|---|---|
| URL | Spegel: `https://codeload.github.com/djdanov/STMF/tar.gz/HEAD` (mapp `STMF/`, STMF-indatafiler). Original: `https://www.mortality.org/Public/STMF/Inputs/STMFinput.zip` (nekad värd) |
| Frekvens | **Veckovis** (ISO-vecka). Inte daglig |
| Första datum | FIN 1990, NLD 1995, de flesta länder 2000 (AUT, BEL, CHE, ESP, FRA, GBR_SCO, HUN, NOR, POL, PRT, SWE …), DNK 2007, USA 2015. Spegeln slutar 2019–2021 |
| Publiceringsfördröjning | Nationella källor släpper veckodata efter cirka 2–8 veckor, och sena registreringar läggs till i flera månader (gäller originalet; exakt fördröjning per land är overifierad) |
| Revideringar | Ja. Spegeln är en enda slutlig vintage från 2024, utan PIT |
| Luckor | Inget före 1990. Täckningen varierar per land. Ingen global aggregering |
| Åtkomst | Ja (spegel) |
| Kolumner | `PopCode, Area, Year, Week, Sex, Age, AgeInterval, Deaths, Type, Access` |
| sha256 | 35 filer i `stmf_mirror_2021/`, se SHA256SUMS.txt |

## 5. World Mortality Dataset (Karlinsky & Kobak), veckovis eller månadsvis död av alla orsaker

| Fält | Värde |
|---|---|
| URL | `https://raw.githubusercontent.com/akarlinsky/world_mortality/main/world_mortality.csv` |
| Frekvens | Veckovis (26 464 rader) eller månadsvis (8 219 rader) beroende på land. Inte daglig |
| Första datum | 2015 (12 rader har år = 0 för Fiji, ett datafel i källan) |
| Sista datum | 2024. 128 länder |
| Publiceringsfördröjning | Datasetet startade 2020; varje lands siffror kom med veckors till månaders fördröjning. Ingen PIT |
| Revideringar | Ja, löpande via commits. Vintages kan i princip rekonstrueras ur git-historiken (inte gjort) |
| Åtkomst | Ja |
| sha256 | 7d096958a4f7a85bcfce9031b173a698f2ff7ef8990262327acf4273d07b8984 |

## 6. OWID excess mortality (P-poäng)

| Fält | Värde |
|---|---|
| URL | `https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/excess_mortality/excess_mortality.csv` |
| Frekvens | Veckovis eller månadsvis |
| Första och sista datum | 2020-01-05 – 2024-12-31, 130 områden. Basnivån är 2015–2019 och projektionsbaserad |
| Revideringar | Ja. Arkivet är fryst |
| Åtkomst | Ja |
| Oberoende | Samma underlag som WMD och HMD (dödsregister), **inte** OWID:s fallsiffror. OWID som organisation är dock också mpox-källan för statet. Det gör inte datat beroende, men samma aggregator förekommer på båda sidor |
| sha256 | f270056193ae21feab16dc8f682ef68822728b57982fb6297e7943cdbaf3abd9 |

## 7. HMD Norge, årliga dödsfall och befolkning 1846–2024 – GitHub-spegel

| Fält | Värde |
|---|---|
| URL | `https://codeload.github.com/robjhyndman/vital/tar.gz/HEAD` → `data-raw/Deaths_1x1.txt`, `data-raw/Population.txt` (HMD-filer, "Last modified: 09 Sep 2025") |
| Frekvens | **Årlig**. Får inte göras om till dagliga mätningar |
| Första datum | 1846 |
| Publiceringsfördröjning | År t blev känt tidigast året därpå (SSB). HMD-versionen är en sentida rekonstruktion och inte PIT |
| Revideringar | Ja (HMD-protokoll v6) |
| Sanitetskontroll (inget test) | Dödstal i förhållande till föregående 5 års median: 1890 = 1,08, 1918 = 1,27, 1957/58 = 1,03/1,04, 1968/69 = 1,03/1,06, 2020 = 0,98. Även icke-pandemiår ligger högt (1861–63, 1875–76, 1882, 1899, 1963, 2022). Signalen är låg-specifik och nationell |
| Åtkomst | Ja (spegel). Andra HMD-länder nås inte (mortality.org nekas) |
| sha256 | `Deaths_1x1.txt` 0c812fc24532ab37f255ab28a9bf3fba9cc9a8631db2968dbfec34debf9684f6 · `Population.txt` a5b6823ea57915af7146923cb2d7a6056678cfdf62378db3192ac40895aca298 |

## 8. CDC/NCHS historiska åldersstandardiserade dödstal 1900–2018, inklusive influensa och pneumoni

| Fält | Värde |
|---|---|
| URL | Spegel: `https://codeload.github.com/datasets/us-historical-mortality/tar.gz/HEAD` (`data/major-causes.csv`, `data/death-rates-life-expectancy.csv`). Original: data.cdc.gov `6rkc-nb2q` och `w9j2-ggv5` (nekad värd) |
| Frekvens | **Årlig** |
| Första och sista datum | 1900 – 2018 |
| Publiceringsfördröjning | Årsstatistik kom 1–2 år efter året. Serien är omräknad till 2000 års standardbefolkning, alltså inte PIT |
| Luckor och brott | Före 1933 täcks bara "Death Registration States", med växande täckning. ICD-revisioner bryter orsaksserierna |
| Sanitetskontroll (inget test) | Influensa och pneumoni i förhållande till 5 års median ≥ 1,15: 1916, 1917, 1918 (2,57), 1926, 1928, 1929, 1957, 1958, 1960, 1963, 1985, 1986 |
| Åtkomst | Ja (spegel). Licens: US public domain |
| sha256 | `major-causes.csv` 6a44976a667f12735e8b36216b3082109f2cf88a9b680d8f9f79eff5867bb9a7 · `death-rates-life-expectancy.csv` f04c42b26214f459bc1ae601335c8ce08556d226ffb5a51e08d17d79657420de |

## 9. World Pandemic Uncertainty Index (WUPI), Ahir–Bloom–Furceri, på FRED

| Fält | Värde |
|---|---|
| URL | `https://fred.stlouisfed.org/series/WUPI` (csv: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=WUPI`) |
| Frekvens | **Kvartal**. Senaste värde: 2026 Q3 = 0,10849, uppdaterat 2026-10-15 |
| Första datum | Overifierat (förmodligen 1996 Q1 enligt WUI-artikeln; inte kontrollerat) |
| Konstruktion | Andelen "uncertain" nära pandemiord i EIU:s landrapporter × 1 000 |
| Publiceringsfördröjning | Cirka 2 veckor efter kvartalet (Q3 publicerades 15 okt) |
| Revideringar | Okända (overifierat) |
| Åtkomst | Värden är tillåten, men nedladdningen misslyckades under passet. Ingen fil, ingen sha256 |
| Oberoende | Led 1 klaras: textdata från EIU, inte fallsiffror. Led 2 är svagare, eftersom serien mäter osäkerhet om pandemi och inte spridning eller dödlighet |

## 10. Prövade och förkastade (eller ej nåbara) kandidater

| Kandidat | Status | Skäl |
|---|---|---|
| FRED `INFECTDISEMVTRACKD` (Baker–Bloom–Davis EMV Infectious Disease Tracker, dagligt till 2026-12-21) | **Förkastad** | Bygger på tidningsartiklar om *aktiemarknadsvolatilitet* och smitta, vilket bryter mot regeln om inga mått byggda på börsen (led 2) |
| JHU CSSE, WHO SARS-listor, OWID mpox, ebola 2014-fall och liknande | Förkastade | Samma data som bygger statet (led 1) |
| Efterhandslistor över pandemier (1889–90, 1918–20, 1957, 1968) ur minne eller sammanställningar | Förkastade som mått | Krisberättelser i efterhand. Får bara användas som kontext |
| WHO Weekly Epidemiological Record (veckovis sedan 1926) | **Ej nåbar** | Arkivet ligger på `iris.who.int`, som inte är tillåten. www.who.int visar bara de senaste numren. Bästa historiska kandidaten från 1926 |
| US Public Health Reports (veckovis sedan 1878; utlandsrapporter om kolera, pest, gula febern, smittkoppor, influensa) | **Ej nåbar / overifierad** | Utgåvorna ligger på `stacks.cdc.gov` (inte tillåten). Att FRASER har titeln är overifierat: min gissade URL gav en bläddringssida, och FRASER svarade sedan inte |
| CDC WONDER, data.cdc.gov (NCHS veckovis överdödlighet 2017–) | Ej nåbar | Nekad värd |
| HMD (alla länder, årligt sedan 1751/1816/1841) | Ej nåbar, bara spegel för Norge | mortality.org nekas |
| GDELT | Ej använd | Förbjudet enligt reglerna |

---

## Rangordning: tvåleds-oberoende mot A_fysisk

Led 1 = inte samma data som statet. Led 2 = annan mekanism eller ledtid och inte efterhandsdefinierad.

| Rank | Mått | Led 1 | Led 2 | Frekvens | Täckning | Kommentar |
|---|---|---|---|---|---|---|
| 1 | **PHEIC-deklarationer** (§2) samt pandemifas 6 2009 (§3) | Delvis. WHO:s beslut bygger på samma nationella anmälningar som fallsiffrorna, men serien är ett beslut och inte räkningar | Ja. Definitionen "internationell spridning + allvarlig risk" motsvarar fenomenet exakt, beslutet är ex ante och dagsdaterat utan revision | Händelse, dag | 2009–2026 (9 händelser) | Bästa PIT-egenskaperna, men täcker inte SARS 2003 (före IHR 2005) och har få händelser |
| 2 | **Död av alla orsaker, vecka** (STMF §4, WMD §5, OWID §6) | Ja. Dödsregister, inte fallrapporter | Ja. Mäter dödlighet och har en annan ledtid än fallens fördubbling | Vecka/månad | 1990/2000–2021 (STMF); 2015–2024 (WMD) | Nationellt, inte internationell spridning. Värmeböljor och influensasäsonger ger falska positiva. Ingen PIT och registreringsfördröjning på veckor |
| 3 | **WHO DON, händelseintensitet** (§1) | Delvis. SARS-uppdateringarna 2003 innehåller WHO:s SARS-fallsiffror (beroende); för andra episoder ok | Ja (händelsebaserad övervakning) | Händelse, dag | 1996–2026 | Kräver rekonstruerade datum (§0). Redaktionella regimskiften. Nästan tom för COVID 2020 |
| 4 | WUPI (§9) | Ja | Svag (osäkerhet, inte fysisk spridning) | Kvartal | ca 1996– (overifierat) | Får inte göras om till dagliga mätningar |
| 5 | Årlig dödlighet: Norge 1846–, USA influensa+pneumoni 1900–2018 (§7–8) | Ja | Ja, men låg specificitet | År | 1846/1900– | Det enda som når före 1990 från containern. Bara på årsnivå, så det kan inte pröva dagliga aktiveringar. Möjligen som årsvis kontroll av "pandemiår" |

Före 1990 (och före 1996 för händelsedata) finns ingen dagsdaterad, oberoende källa som nås från containern. För att nå
mot 1870 behöver ägaren göra något av följande: (a) tillåta `iris.who.int` (WER 1926–) och `stacks.cdc.gov` (Public
Health Reports 1878–), eller (b) ladda upp de PDF-filerna eller HMD-filerna till Drive. Även då blir datat veckovis och
inte dagligt.

## Sammanfattning

1. WHO DON (1996–2026, 3 217 poster) är hämtad. API:ts publiceringsdatum är migreringsdatum för cirka 2 300 poster och
   ger PIT-fel om det används rakt av. Rekonstruerade datum finns i `who_don_final.csv`.
2. PHEIC-deklarationerna (9 stycken, 2009-04-25 till 2026-05-17) är verifierade mot WHO-texter, ett par bara indirekt.
   De passar fenomenet bäst och är dagsdaterade utan revision, men SARS 2003 saknas.
3. Död av alla orsaker är det mest dataoberoende måttet: STMF-spegeln (vecka, 1990/2000–2021), WMD (2015–2024) och OWID
   (2020–2024). Måtten är veckovisa, nationella och saknar PIT-vintages.
4. Årlig dödlighet når 1846 (Norge) och 1900 (USA). Den är bara årlig och har låg specificitet: 1918 syns tydligt, men
   1957, 1968 och 2020 (Norge) syns svagt eller inte alls.
5. Förkastat: EMV Infectious Disease Tracker (börsbaserad) och alla fallsiffror (samma data som statet). WER och Public
   Health Reports nås inte från containern.
6. Rekommendation för förregistrering: PHEIC som primärt mått och veckovis överdödlighet som sekundärt. DON-intensitet
   bara utanför SARS 2003, där DON innehåller samma fallsiffror som statet.
