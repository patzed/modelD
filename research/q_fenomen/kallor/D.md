# Spår D – geopolitisk eskalering: oberoende fenomenmått (källinventering)

Uppdrag: Q-STATE-SELECTOR-DAILY-1870-2026, enligt `research/q_fenomen/BRIEF.md`. Underagent för spår D, 2026-12-22 (UTC).
Statet som ska prövas (SEL-CLAUDE-1 v1.1): `2^(-dagar/28)` från senaste händelse i en fryst lista skriven ur minnet
(1950-06-26 … 2023-10-09), nollställs av fyra avspänningsdatum, UNKNOWN före 1950-01-01.

Allt nedan är verifierat med nedladdning från containern 2026-12-22 om inget annat sägs. "Overifierat" betyder att jag
inte kunnat kontrollera uppgiften. Inga tester mot D:s aktiveringar har körts: det görs först efter förregistrering
(punkt 4 i uppdraget). Jag har bara läst filerna beskrivande (kolumner, datum, luckor, revideringar mellan vintages).

Filer: `research/q_fenomen/data/D/` (57 MB). Skript: `research/q_fenomen/scripts_D/`
(`inspect_D.py`, `inspect_gpr.py`, `gpr_revisions.py`, `inspect_rda.py`, `fr_download.py`), alla körda med `python3 -I`.
Paket installerade för läsningen: `xlrd` 2.0.2, `pyreadr` (PyPI).

Nekade värdar (testade en gång): `www.matteoiacoviello.com`, `correlatesofwar.org`, `ucdp.uu.se` (proxy 403).
GPR, COW och UCDP hämtades i stället från speglar på `raw.githubusercontent.com` (se respektive tabell).

---

## 1. Caldara–Iacoviello GPR (Geopolitical Risk Index) – historisk månadsserie och daglig serie

Källa: författarens egen webbplats-repo `iacoviel/iacoviel.github.io` (samma filer som matteoiacoviello.com serverar;
sidtexten `gpr.Rmd` i repot länkar `/gpr_files/data_gpr_export.xls`).

| Fält | Månadsfil `data_gpr_export.xls` | Dagsfil `data_gpr_daily_recent.xls` |
|---|---|---|
| URL | https://raw.githubusercontent.com/iacoviel/iacoviel.github.io/master/gpr_files/data_gpr_export.xls | https://raw.githubusercontent.com/iacoviel/iacoviel.github.io/master/gpr_files/data_gpr_daily_recent.xls |
| Original | https://www.matteoiacoviello.com/gpr_files/data_gpr_export.xls (nekad värd) | https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls (nekad värd) |
| Frekvens | Månad | Dag (alla kalenderdagar, 7 dagar/vecka) |
| Första datum | GPRH (historisk, 3 tidningar): 1900-01; GPR (recent, 10 tidningar): 1985-01 | 1985-01-01 |
| Sista datum i filen | 2026-11 | 2026-12-21 |
| Rader/kolumner | 1523 × 115 | 15330 × 11 |
| Viktiga kolumner | `month, GPRH, GPRHT (hot), GPRHA (handlingar), SHARE_GPRH (andel artiklar, ej normerad), N3H, GPR, GPRT, GPRA, SHARE_GPR, N10, SHAREH_CAT_1..8, GPRH_NOEW, GPRH_AND, GPRH_BASIC, GPRC_xxx (44 länder)` | `DAY, N10D, GPRD, GPRD_ACT, GPRD_THREAT, date, GPRD_MA30, GPRD_MA7, event, var_name, var_label` |
| Luckor | GPRH: 0 saknade månader 1900-01..2026-11. GPR: saknas före 1985 (by design) | GPRD: 0 saknade dagar |
| Publiceringsfördröjning | Uppdateras i början av nästa månad. Vintage `data_gpr_export_202110` innehöll data t.o.m. 2021-09, `…_202606` t.o.m. 2026-05: värdet för månad t är känt ca dag 1–5 i månad t+1 | Uppdateras veckovis (måndagar; vintages 2026: 0105, 0112, 0120, …). Vintage daterad måndag innehåller även måndagens (preliminära) värde: värdet för dag t blir känt 0–7 dagar senare |
| Revideringar/vintage | Vintagearkiv: `gpr_archive_files/gpr_vintages_YYYY.tar.xz`, 2021 (bara 202110–202112) till 2026. Jämförelse 202110-vintage mot dagens fil: GPRH/GPRHA/GPRHT 1900-01..2021-09 median relativ revidering 0,0000, max 1,7–2,3 %; GPR max 14 % (bara senaste månaden 2021-09) | Vintages från 2022-02-24. Jämförelse 20220224-vintage mot dagens fil: korr 0,995, median |rev| 2,7 %, p95 11 %; sista dagarna reviderades kraftigt uppåt (2022-02-23: 296 → 431; 2022-02-24: 255 → 371) eftersom tidningar läggs till i databasen med fördröjning |
| Logg | `gpr_files/log.txt`: en rad, 2024-02-07 "missing articles from 2021 onwards" lagda tillbaka | samma |
| Licens/åtkomst | Fri nedladdning, akademisk källa. Nås från containern: **ja** (via raw.githubusercontent.com) | **ja** |
| sha256 | `78b4329f756fc51aed4f06371e78212aa27e05b5ed2ed4751d1a80eed1bf9c7d` | `dac0727fae68f996db5eda66b33f67ba8c18ccfa28d14d716e3140dab277265e` |

Vintagearkiv (nedladdade till `data/D/gpr_vintages/`, sha256):
2021 `5abb21fe…9a62`, 2022 `13287bad…5051`, 2023 `b41f977c…2b85`, 2024 `a195d86e…8bfa`, 2025 `c2bd095a…9d1f`,
2026 `bfccb29f…7c45` (fullständiga hashar: kör `sha256sum data/D/gpr_vintages/*`). Antal xls-vintages: 3, 78, 70, 71, 72, 70.

Konstruktion och oberoende:
- Byggd ur nyhetstext: andel artiklar i NYT, Chicago Tribune och Washington Post (historisk) resp. 10 tidningar (recent)
  som träffar ordlistor i åtta kategorier (krigshot, fredshot, militär upprustning, kärnvapenhot, terrorhot,
  krigsutbrott, eskalering, terrordåd). **Inga börskurser i konstruktionen** (enligt sidtext och kolumnförteckning;
  index normeras till medel 100 för 1900–2019 resp. 1985–2019).
- Texten är samtida (artiklarna skrevs i realtid), men ordlistan valdes av forskarna i efterhand (artikeln publicerad
  2022, AER) med kännedom om historien. Det är ett mildare efterhandsproblem än D:s minneslista: det som räknas är
  artikelvolym, inte vilka händelser någon minns. Risken är ändå att ordlistan har stämts av mot just de kanoniska
  topparna (Korea, Kuba, 11 sep, Irak), som också finns i D:s lista. Detta är en restcirkularitet att redovisa.
- PIT-fallgropar: (a) kolumnen `event` i dagsfilen är efterhandsetiketter (11 st, t.ex. "Beginning of the Iraq War")
  och **får inte användas**. (b) GPRH/GPRD är normerade mot hela urvalet till 2019; använd `SHARE_GPRH`/`SHARE_GPR`
  (ej normerade andelar) eller rangordna bara inom data kända vid t. (c) MA30/MA7 är bakåtblickande och ok, men bygg
  hellre egna. (d) Dagsdata finns bara från 1985. Månadsdata får inte göras om till dagliga värden: före 1985 kan
  D bara prövas på månadsnivå.

## 2. Manela–Moreira NVIX och kategorin War

| Fält | Värde |
|---|---|
| URL | https://asaf.manela.org/papers/mm/nvix/nvix_and_categories_timeseries_mar2016.xlsx (asafmanela.github.io svarar 301 till asaf.manela.org) |
| Råtext/kod | https://asaf.manela.org/papers/mm/nvix/wsj_page_one_articles_monthly_and_vxo.zip (WSJ förstasidans n-gram, svmlight, mål = VXO) |
| Frekvens | Månad (månadsslut) |
| Första/sista datum | 1889-07-31 – 2016-03-31 |
| Kolumner | `Date, NVIX, Government, Intermediation, Natural Disaster, Securities Markets, War, Unclassified` |
| Luckor | 1 saknad månad (1892-02); War: 7 NaN; 7,2 % av War-värdena negativa (variansbidrag kan bli negativt) |
| Publiceringsfördröjning | Ej realtidsserie. Publicerad i efterhand (JFE 2017); filen uppdaterad en gång med data t.o.m. 2016-03. Ingen löpande uppdatering |
| Revideringar | En version (mar2016). Readme: "Updated with data up to 201603 by applying essentially the same model trained to the same training sample" |
| Åtkomst från containern | **ja** |
| sha256 | xlsx `6eea5284fe04fb31207f7c52d0a87e2d0e8d9e0c63223eb8f1e2632b7770ac68`; zip `443cdd86fb7d7ba85d1156d287fd00b5435b3cdc85fa50355121668b6869d63e` |

Oberoende: **fäller led 2.** NVIX är en supportvektorregression där målvariabeln är VXO (optionsbaserad
volatilitet på S&P 100), tränad på 1996-01–2009-12 och testad på 1986-01–1995-12 (datum ur kommentarfälten i TF_train.txt och TF_test.txt i zip-filen); värdena 1889-07–1985-12 är prediktioner (TF_predict.txt). War-kategorin är War-ordens bidrag
till den VXO-predikterade variansen. Måttet är alltså kalibrerat mot börsdata, och vikterna för perioden före 1986 är
satta med data från framtiden. Dessutom slutar det 2016 (täcker inte 2022, 2023). Duger högst som kontroll.

## 3. UCDP/PRIO Armed Conflict Dataset (via R-paketet peacesciencer)

| Fält | Värde |
|---|---|
| URL (spegel) | https://raw.githubusercontent.com/svmiller/peacesciencer/master/data/ucdp_acd.rda |
| Original | https://ucdp.uu.se/downloads/ (nekad värd) |
| Frekvens | Händelse-/konflikt-år-data med exakta datum: `start_date` (konfliktens start), `start_date2` (episodens start), `ep_end_date`, precisionskod `start_prec` |
| Första/sista | År 1946–2024; 5652 rader |
| Kolumner | `conflict_id, year, gwno_a, gwno_a_2nd, gwno_b, gwno_b_2nd, incompatibility, intensity_level, type_of_conflict (bl.a. interstate), start_date, start_prec, start_date2, start_prec2, ep_end, ep_end_date` |
| Publiceringsfördröjning | UCDP släpper årsversion ungefär halvåret efter årets slut (overifierat för exakt datum). Händelsedatumet t är alltså känt långt efter t; som realtidsserie: årlig fördröjning |
| Revideringar | Ja, efterhandskodning revideras mellan versioner (startdatum, intensitet). peacesciencers versionstabell anger "UCDP Armed Conflicts 20.1", men filen innehåller år till 2024; exakt version är **overifierad** |
| Luckor | Inga data före 1946 |
| Åtkomst från containern | **ja** (spegel) |
| sha256 | `e040581fa00a27a21544c5cc8d012fb841d64f2bb99d1a483c6ae68c465e6bdc` |

Oberoende: kodad i efterhand men efter objektiva trösklar (≥25 stridsdödsfall/år, 1000 för krig), inte efter
marknads- eller krisberättelser. Inga börskurser. Klarar led 1 och 2. Fenomenpassning är däremot partiell: flera av
D:s händelser är inte mellanstatliga konfliktstarter (oljeembargot, ambassadockupationen, 11 sep., Hamas 2023), och
Kuba 1962 och Kuwait 1990 bör synas men behöver kontrolleras efter förregistrering.

## 4. Correlates of War: Militarized Interstate Disputes (MID v5) och Gibler–Miller–Little-MID (via peacesciencer)

| Fält | COW-MID `cow_mid_disps` | GML-MID `gml_mid_disps` |
|---|---|---|
| URL (spegel) | https://raw.githubusercontent.com/svmiller/peacesciencer/master/data/cow_mid_disps.rda | https://raw.githubusercontent.com/svmiller/peacesciencer/master/data/gml_mid_disps.rda |
| Original | correlatesofwar.org (nekad värd) | (overifierat var originalet ligger) |
| Version (enl. peacesciencer) | MID 5 | GML 2.2.1 |
| Frekvens | Händelse med startår + startmånad (`styear, stmon`), ingen dag i spegeln | samma |
| Första/sista | 1816 – 2014 (2436 tvister) | 1816 – 2010 (2174 tvister) |
| Kolumner | `dispnum, styear, stmon, outcome, settle, fatality, mindur, maxdur, hiact, hostlev, recip` | samma |
| Publiceringsfördröjning | Flerårig (MID v5 släpptes 2021 för data t.o.m. 2014); ingen realtidskaraktär | samma |
| Revideringar | Ja, kraftiga mellan versioner (GML är en omkodning av COW-MID) | — |
| Åtkomst | **ja** (spegel) | **ja** |
| sha256 | `b0dedb0e905411c506edc29c102766056f61c3fce9c67b7a925e7076028ed34a` | `a0eedf4fa05b60d3015437aeeee410a0b080e7a2e317ab8a2899479e878f450d` |

Oberoende: händelsekodning i efterhand men med fasta kriterier (hot, uppvisning eller användning av militärt våld:
`hostlev` 1–5). Inga börskurser. Täcker 1870 (bäst täckning bakåt av alla kandidater), men bara på månadsnivå och slutar
2014. Global och spretig: de flesta tvister är små och saknar marknadsrelevans. Filtrera i förväg på t.ex. `hostlev>=4`
och stormaktsinblandning. Det filtret måste förregistreras.

## 5. Correlates of War: Inter-State War v4 och Intra-State War v4.1 (via peacesciencer)

| Fält | Inter-State `cow_war_inter` | Intra-State `cow_war_intra` |
|---|---|---|
| URL (spegel) | https://raw.githubusercontent.com/svmiller/peacesciencer/master/data/cow_war_inter.rda | https://raw.githubusercontent.com/svmiller/peacesciencer/master/data/cow_war_intra.rda |
| Frekvens | **År** (dyad-år; `year, cowinteronset, cowinterongoing`). Originalet har dagsdatum (start/slut), men originalvärden är nekad, och dagsdatum i originalet är därför **overifierade** härifrån | År |
| Första/sista | 1823 – 2003 | 1818 – 2008 |
| Publiceringsfördröjning | Flerårig; v4 publicerad 2010 | v4.1 2016 |
| Revideringar | Ja, mellan versioner | Ja |
| Åtkomst | **ja** (spegel, bara årsnivå) | **ja** |
| sha256 | `d727523be3ab6f35653adc62a9b893101c8342e152af084d96f1297bb9a56131` | `0c0a9bfe2cc566c7bd6d4e893fa7d507da85489d8ad6de1c478dbc7a3186e993` |

Oberoende: som MID. Årsdata får inte göras dagliga, så detta duger bara som grov årskontroll (fanns det ett pågående
mellanstatligt krig under året?). Slutar 2003.

## 6. Baker–Bloom–Davis EPU, kategori National security (FRED)

| Fält | `EPUNATSEC` | (jämförelse) `USEPUINDXD` daglig EPU | `USEPUINDXM` |
|---|---|---|---|
| URL | https://fred.stlouisfed.org/graph/fredgraph.csv?id=EPUNATSEC | https://fred.stlouisfed.org/graph/fredgraph.csv?id=USEPUINDXD | https://fred.stlouisfed.org/graph/fredgraph.csv?id=USEPUINDXM |
| Frekvens | Månad | Dag (7 dagar) | Månad |
| Första/sista | 1985-01 – 2026-10 (502 obs) | 1985-01-01 – 2026-12-21 (15330 obs) | 1985-01 – 2026-11 |
| Publiceringsfördröjning | FRED "Updated Nov 30, 2026" med senaste obs okt 2026: ca 1–2 månader | 1 dag (obs 2026-12-21 uppdaterad 2026-12-22) | ca 1 månad |
| Revideringar | Ja: Access World News-urvalet (>2000 tidningar) ändras, så hela serien kan räknas om. Vintages finns i ALFRED, men alfred.stlouisfed.org är nekad värd, och api.stlouisfed.org kräver nyckel: **overifierat** | samma | samma |
| Luckor | Inga i nedladdad fil | Inga | Inga |
| Åtkomst | **ja** | **ja** | **ja** |
| sha256 | `92bbf917584ceb433a52365926059d45903050338f8e8e82c0749392958e058a` | `6107ac9680aff4a71d5a3efba55be6d569f920e4fed9b4abf12b8f71f974f57c` | `e29ca4ffe0ddaeff5e483f173c25827d07b3ff031d57dfb67ceac08f7345ff47` |

Oberoende: enligt FRED-noten "based solely on news data". Inga börskurser. Men EPU kräver att artikeln också innehåller
ekonomi- och osäkerhetsord, så måttet blandar in den ekonomiska kanalen, och fenomenet blir "osäkerhet om
säkerhetspolitik med ekonomisk koppling" snarare än eskalering. Startar 1985. Allmän daglig EPU (`USEPUINDXD`) mäter
inte geopolitik och är **inte** ett D-mått; den finns bara med som referens.
Historisk EPU från 1900 finns på policyuncertainty.com (nekad värd); om den har en national security-kategori är
**overifierat**.

## 7. EMV-trackern National Security (FRED) – utesluten

| Fält | Värde |
|---|---|
| URL | https://fred.stlouisfed.org/graph/fredgraph.csv?id=EMVNATSEC |
| Frekvens/period | Månad, 1985-01 – 2026-11 |
| Åtkomst | **ja** |
| sha256 | `b91898f0f1c71f128156b47a198f7f09bb25349eef01e03a0ae6dd1eebc5659a` |

FRED-noten: "The Equity Market Volatility tracker moves with the VIX and with the realized volatility of returns on
the S&P 500". Den är skalad mot börsvolatilitet. **Fäller led 2. Utesluten.** Laddades ner bara för dokumentation.

## 8. Federal Register: presidentens executive orders (alla resp. "national emergency")

| Fält | Värde |
|---|---|
| URL (API) | https://www.federalregister.gov/api/v1/documents.json?conditions[type][]=PRESDOCU&conditions[presidential_document_type][]=executive_order (+ `conditions[term]="national emergency"`), se `scripts_D/fr_download.py` |
| Frekvens | Händelse med två datum: `signing_date` (undertecknande) och `publication_date` |
| Första/sista | Undertecknade 1993-12-30 – 2026-12-11 (1580 EO). "National emergency": 1994-05-07 – 2026-10-16 (234 EO) |
| Publiceringsfördröjning | Median 5 dagar (p90 6) från undertecknande till publicering; använd `publication_date` som PIT-datum |
| Revideringar | Nej i praktiken (officiell kungörelse); sökträffar kan ändras om API:ets fulltextindex ändras |
| Luckor | API:t täcker bara 1994–. FR från 1936–1993 finns som skannade nummer (govinfo, nekad värd: **overifierat**). Formella krigsförklaringar är för få (1898, 1917, 1941–42) för att bära ett mått |
| Åtkomst | **ja** |
| sha256 | `FR_EO_all.json` `934b3f5bb9e2a2f41ed0c3cd02804a9b8fe4fb1e99e918c260499082ce0e9a62`; `FR_EO_national_emergency.json` `0946331e457232303d05899a780aca237aeb2291cb9b8a9348fb212a7cde7fa8` (innehåller hämtningstid, så ny hämtning ger annan hash) |

Oberoende: realtidsdaterade officiella handlingar, inga börskurser, ingen efterhandsurval. Men måttet mäter amerikansk
policyrespons (sanktioner under IEEPA), inte eskalering i sig. **Dubbelräkningsrisk mot spår F:** 2025 har 33
"national emergency"-EO, varav en stor del är IEEPA-tullar. Ett filter som skiljer sanktioner från tullar måste
förregistreras, annars blandas D och F. USA-centrerat.

## 9. Militärutgifter: FRED `FDEFX` (USA:s försvarskonsumtion och investeringar, NIPA)

| Fält | Värde |
|---|---|
| URL | https://fred.stlouisfed.org/graph/fredgraph.csv?id=FDEFX |
| Frekvens | Kvartal, SAAR, mdr USD |
| Första/sista | 1947Q1 – 2026Q3 |
| Publiceringsfördröjning | ca 1 månad efter kvartalet (BEA GDP-release; senaste uppdatering 2026-11-25) |
| Revideringar | Ja, NIPA-revisioner (årliga och omfattande); vintages i ALFRED (nekad värd) |
| Åtkomst | **ja** |
| sha256 | `160aa4d9feb3e32abece9a9597b55025348d584352910c0624f777d59ff67421` |

Oberoende: inga börskurser, men fel mekanism och ledtid. Utgifterna reagerar på krig med kvartals- till årsfördröjning
(budgetprocessen) och mäter inte eskaleringens tidpunkt. Kvartalsdata får inte göras dagliga. SIPRI (från 1949, global)
ligger på nekad värd: **overifierat**.

## 10. Kandidater som inte kunde nås eller inte undersöktes i detalj

- **Correlates of War original** (correlatesofwar.org, dagsdatum för krig): nekad värd. Ägaren kan ladda upp
  `Inter-StateWarData_v4.0.csv` till Drive, eller så kan en spegel på GitHub sökas.
- **UCDP original/GED** (ucdp.uu.se): nekad värd. Spegeln ovan räcker för ACD.
- **International Crisis Behavior (ICB)**, krisutlösare med dagsdatum 1918–: inte undersökt, värd okänd, **overifierat**.
  Ett krisdataset är för övrigt efterhandsurval av kriser (oberoendeproblem i led 2).
- **Caldara–Iacoviello AI-GPR** (`ai_gpr_data_monthly.csv`, 1960–): nämnd i sökresultat men inte nedladdad;
  LLM-baserad och därmed efterhandsbedömning med modern kunskap (läckagerisk). **Overifierat.**
- **GDELT**: förbjudet enligt regler.

---

## Rangordning: tvåleds-oberoende mot D:s operationalisering

D bygger på en fryst händelselista skriven ur minnet. Den bästa motpolen är alltså ett mått som (1) inte är en
händelselista och inte bygger på samma minne, och (2) varken är börsbaserat eller valt utifrån vilka kriser som
"blev viktiga".

| Rank | Mått | Led 1 (annan data) | Led 2 (annan mekanism, ej börs, ej efterhandsurval) | Frekvens/täckning | Kommentar |
|---|---|---|---|---|---|
| 1 | **GPR historisk** (`SHARE_GPRH`, `GPRHA`, `GPRHT`), månad 1900–2026 | Ja | Ja, med reservation: ordlistan vald i efterhand och kanoniska toppar delas med D:s lista | Månad, täcker hela D:s period från 1950 | Huvudkandidat. Använd ej normerad andel; ingen `event`-kolumn |
| 1b | **GPR daglig** (`GPRD_ACT`, `GPRD_THREAT`, `N10D`), 1985–2026 | Ja | Samma som ovan | Dag från 1985 (6 av D:s 11 händelser: 1990, 2001, 2003, 2014, 2022, 2023) | Enda äkta dagsmåttet. Veckovisa vintages från 2022-02 gör PIT-kontroll möjlig; sista veckans värden revideras 10–45 % |
| 2 | **UCDP ACD**, mellanstatliga startdatum 1946–2024 | Ja | Ja: objektiva dödströsklar, ingen marknadskoppling | Exakta händelsedatum, men årlig publicering | Bra för episodkontroll. Fenomenpassning partiell (terror, embargo och gisslan ingår inte) |
| 3 | **COW-MID v5** (hostlev ≥4, filter förregistreras), 1816–2014 | Ja | Ja | Månad (startmånad), enda källan som når 1870 | Bra bakåt, men slutar 2014 och är brusig |
| 4 | **EPU National security** (FRED), 1985– | Ja | Delvis: nyhetstext men kräver ekonomiord; korrelerad med GPR (räkna inte båda som oberoende bekräftelser) | Månad | Andrahandskontroll |
| 5 | **FR executive orders** (national emergency), 1994– | Ja | Ja för PIT, men mäter USA:s policyrespons; dubbelräkning mot F | Händelse/dag | Kräver förregistrerat filter sanktion/tull |
| 6 | **COW Inter-State War** (år), 1823–2003 | Ja | Ja | År | Bara grov årskontroll |
| 7 | **FDEFX** militärutgifter | Ja | Nej (fel ledtid och mekanism) | Kvartal | Inte ett eskaleringsmått |
| 8 | **NVIX War**, 1889–2016 | Ja | **Nej:** tränad mot VXO (börs) med framtida träningsdata | Månad | Bara kontroll, slutar 2016 |
| – | **EMVNATSEC** | Ja | **Nej:** skalad mot VIX/S&P-volatilitet | Månad | Utesluten |

Förslag till förregistrering (för granskningsagenten och punkt 4, inte testat här):
- Primärt fenomenmått: GPR. På dagsnivå 1985– används `GPRD_ACT` (och `GPRD_THREAT` separat), rangordnat bara mot
  historik känd vid t (expanderande fönster). På månadsnivå 1950– används `SHARE_GPRH` med samma regel. Månadsvärden
  jämförs bara med månadsaggregat av D (t.ex. andel aktiva dagar per månad), aldrig utsmetat till dagar.
- Pröva bara på D:s aktiveringar: ligger GPR i övre del av sin egen fördelning (känd vid t) under D-aktiva perioder
  jämfört med D-inaktiva? Och missar D topparna i GPR (falska negativa)? Aldrig mot avkastning eller krisfönster.
- Sekundärt: UCDP ACD-starter med `type_of_conflict == interstate` och COW-MID `hostlev>=4` som händelsekontroll.
- Kassera `event`-kolumnen och alla normerade nivåer; logga sha256 för exakt den fil och vintage som används.
