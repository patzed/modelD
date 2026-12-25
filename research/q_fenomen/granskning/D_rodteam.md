# Rödteam, spår D (geopolitisk eskalering): försök att fälla kandidatmåtten

Uppdrag: Q-STATE-SELECTOR-DAILY-1870-2026, punkt 3. Granskar `kallor/D.md` mot `BRIEF.md`. 2026-12-22 (UTC).
Statet D (enligt `states_v1.py`): `2^(-dagar/28)` från senaste datum i en lista med 11 datum, nollställs av 4 avspänningsdatum.
Aktivt (≥5 %) i ca 121 dagar efter varje datum. UNKNOWN före 1950-01-01.

**Inga AUC-, precisions- eller träfftester av D har körts.** Nedan beskrivs bara måttens egenskaper. Där överlapp med
D-listan räknas (punkt 3, cirkularitet) är det en egenskap hos måttet, inte en prövning av D, och siffrorna får inte
återanvändas som resultat.

Skript (alla körda med `python3 -I`, utdata i `granskning/D_rodteam_logg/r1–r5.txt`):

| Skript | Innehåll | sha256 |
|---|---|---|
| `scripts_D/rodteam_D_1.py` | GPR: event-kolumn, normering, toppar mot D-listan, expanderande percentil, månadstoppar | `72335c674878522a734e142b631722c5a1ed6dec98a9c48b502e4016af68eb30` |
| `scripts_D/rodteam_D_2.py` | GPRD-revideringar efter ålder i 302 dagvintages, månadsvintages | `028d6fb841246cfea9a1576f1b0679d8c74def3698d4ea0b9899e74c3d7dd32c` |
| `scripts_D/rodteam_D_3.py` | När skrevs GPRD-historiken om, första release mot aktuell | `6ad091652dcf67131f3eaafff8bbeba8cf5475783c7181a683f6fb69456a2752` |
| `scripts_D/rodteam_D_4.py` | UCDP, COW-MID, COW-krig, FR EO, EPUNATSEC, NVIX; överlapp mot F | `03d821bd5f243832e08f49f05b4992ad3eb1dc17c6932fdbb2c69e16479ecc3e` |
| `scripts_D/rodteam_D_5.py` | GPR-toppdagar under F-aktiva dagar | `a70368f82b8f8831df81b62f04b05ab329da73239b4e5c140f94aacc60822531` |

Vintagearkiven packades upp i scratchkatalogen (inte i repot): 302 xls-dagvintages 2022-02-24..2026-12-07 och 62
xls-månadsvintages 2021-10..2026.

---

## A. Gemensamma fynd för GPR (gäller GPRD, GPRD_ACT, GPRD_THREAT, GPRH, SHARE_GPRH, GPRHA, GPRHT)

### A1. Läckage

1. **Kolumnen `event` är efterhandsetiketter.** Den har 11 rader, bl.a. 1986-04-16 "U.S. Bombing of Libya", 1991-01-15 "Gulf War",
   2003-03-21 "Beginning of the Iraq War" och 2022-02-25 "Russia / Ukraine Tensions". Etiketterna är satta på
   toppdagarna i efterhand, och 2001-10-03 "U.S. Invades Afghanistan" ligger före själva invasionen (UCDP: 2001-10-07).
   Tre av etiketterna ligger nära D-listan (2003, 2022, och Gulfkriget 1991, som är ett av D:s *avspänningsdatum*).
   **Kolumnen ska kastas.** Det gäller även `var_name`/`var_label`.
2. **Normeringen är linjär.** Kvoten GPRH/SHARE_GPRH är konstant (27,721) över alla månader. Normeringen mot
   1985/1900–2019 är alltså en ren skalfaktor. Den påverkar inte rangordning eller percentiler, men varje **fast nivåtröskel**
   (t.ex. "GPR > 200") använder information fram till 2019 och är läckande. Rangkorrelationen mellan
   helurvalspercentil och expanderande percentil för GPRD_ACT 1988– är 0,995. Normeringsläckaget är alltså litet om man
   använder percentiler, men det måste ändå låsas.
3. **Ordlistan valdes i efterhand, och valet påverkar resultatet mycket.** Månadsfilen har fyra ordlistevarianter. Spearman
   1950– mellan GPRH och GPRH_BASIC är 0,445, mellan GPRH och GPRH_AND 0,706, och mellan GPRH_AND och GPRH_BASIC −0,064.
   Varianterna ger delvis olika 99-percentilmånader: GPRH ger 1950-07/08/12, 1962-10, 1991-01/02, 2001-09/10, 2003-03
   och 2026-03, medan GPRH_BASIC i stället ger 1991-01, 2001-09..2002-01, 2002-09, 2003-03, 2022-03 och 2026-03.
   Exakt innebörd av varianterna är **overifierad** här. Följden blir ändå att valet av variant är en forskarfrihetsgrad som måste
   låsas i förväg. Basvarianten GPRH är den publicerade och ska vara primär.
4. **Inga börskurser** finns i konstruktionen. Inga kolumner bygger på pris.

### A2. PIT och revideringar (dagserien)

- **Det finns inga realtidsvintages före 2022-02-24.** Allt 1985–2022 finns bara som sen vintage. Historiken byggdes dessutom om
  mellan vintage 2022-02-24 och 2022-03-01: medel-N10D 1985–2019 gick från 899,7 till 835,1, och median-|revidering| av
  GPRD_ACT 1985–2019 mot dagens fil är 10,8 %. Rangkorrelationen är 0,956, och 117 av 128 p99-dagar är gemensamma.
  Från 2022-03-01 är 1985–2019 oförändrad i alla vintages (median-|rev| 0,0). Perioden 2021– reviderades igen kring 2024-02
  (median 4 %, se `log.txt` "missing articles from 2021 onwards").
- **Revideringen gäller de senaste ca 30 dagarna, inte bara sista veckan.** Median-|relativ revidering| mot dagens fil,
  efter ålder från vintagens sista dag:

  | Ålder (dagar) | 0 | 2 | 7 | 14 | 21 | 30 | 45 |
  |---|---|---|---|---|---|---|---|
  | GPRD | 13 % | 14 % | 9 % | 9 % | 9 % | 3 % | 0,8 % |
  | GPRD_ACT | 16 % | 18 % | 13 % | 13 % | 14 % | 0,9 % | 0,7 % |
  | GPRD_THREAT | 15 % | 14 % | 10 % | 10 % | 10 % | 1,4 % | 0,9 % |

  p10–p90 vid ålder 0 för GPRD_ACT är −28 % till +41 %. Revideringen sker alltså i steg ungefär en månad efter t.
- **Första release har en systematisk skevhet.** Kvoten aktuell/första för GPRD_ACT (2022-02-24..2026-12-07, n=1722 giltiga) har median 0,919,
  p10 0,765 och p90 1,191. N10D (antal artiklar) växer med median 16 % efter första release: tidningar läggs till i
  efterhand. Första release överskattar alltså ACT med ca 8 %.
- **Tröskelpassager ändras.** Över expanderande p99: 33 dagar i första release, 23 i aktuell fil, 20 gemensamma. Över p95:
  316, 250 och 223.
- **Felvärden:** 16 dagar har NaN eller 0 i första release (N10D = 0 eller 4). Dagens fil har 86 dagar med GPRD_ACT = 0 och
  13 med GPRD_THREAT = 0, med koncentration 2020 (27) och 2021 (17), trots N10D ≈ 300. De ser ut som datafel, inte som
  "ingen risk".
- **Veckodagseffekt:** medel-GPRD är 75 på söndagar, 92 på lördagar och 107–119 på vardagar. Enskilda dagar är brusiga.
- **Datering:** värdet för dag t bygger på tidningar daterade t och beskriver alltså oftast händelser dag t−1. 2001-09-11 har GPRD = 154
  och 2001-09-12 ligger över p99. 1985–1988 har få artiklar (N10D < 400 på 151 dagar 1985 och 168 dagar 1986).

### A3. PIT (månadsserien GPRH/SHARE_GPRH)

- GPRH och SHARE_GPRH 1900–2019 är **identiska** i vintage 2021-10, i vintage 2024-06 och i dagens fil (max-|rev| 0,0000).
- Senaste månaden revideras med median 0,8 % och p90 9 % (62 vintages). GPR (10 tidningar) har median +4,7 % för senaste
  månaden.
- Värdet för månad m är känt ca dag 1–5 i m+1 (`D.md`).

### A4. Cirkularitet (egenskap hos GPR, inte ett test av D)

Dag, helt urval 1985–2026, toppar över p99 och p99,5. "Efter D" betyder inom 30 dagar efter ett D-datum.

| Serie | Toppdagar | Andel dagar efter D | Episoder (glapp >30 d) | Episoder med D-datum inom ±30 d |
|---|---|---|---|---|
| GPRD > p99 | 154 | 44 % | 15 | 5 |
| GPRD > p99,5 | 77 | 56 % | 7 | 3 |
| GPRD_ACT > p99 | 154 | 32 % | 13 | 3 |
| GPRD_ACT > p99,5 | 77 | 52 % | 5 | 2 |
| GPRD_THREAT > p99 | 154 | 37 % | 21 | 5 |
| GPRD_ACT, expanderande pct > 0,99 (1988–) | 125 | 34 % | 8 | – |

Hur siffrorna ska läsas:
- Andelen dagar drivs av **två långa episoder** (2001-09..11 och 2003-02..04). Räknat i episoder ligger bara en
  tredjedel eller mindre av GPR-topparna nära ett D-datum. Överlappet med "berömda" händelser är alltså koncentrerat till
  2001 och 2003. Dessa två tillsammans med 2022 är kanoniska i båda källorna.
- **Månad 1950–:** 5 av 10 GPRH-månader över p99 ligger i en D-månad eller månaden efter (1950-07, 1962-10, 2001-09, 2001-10,
  2003-03). Räknat från 1900 är det 0 av 16, eftersom världskrigen dominerar.
- **Förhöjda GPR-perioder som D-listan saknar** (från toppistorna): Gulfkriget 1991-01..02 (GPRD max 572, ACT max 886;
  D:s avspänningsdatum 1991-01-17 nollställer D samma dag som GPR_ACT når sin topp), 1950-12/1951-01 (Kina går in i
  Korea; D har då klingat av), 1961-09 (GPRHT), 1982-04 (GPRHT), 1986-04, 2005-07-08, 2015-11-17, 2020-01-07, 2024-04-16,
  2025-06-23 och 2026-03..04 (GPRD 501, ACT 627; utan etikett i filen, händelsen **overifierad** av mig).
- **D-datum där GPR inte är förhöjt** (SHARE_GPRH-percentil 1950– i D-månaden): 1979-11 0,55, 2014-03 0,60, 1950-06 0,75.
  På dagnivå: 1990-08-02 GPRD_ACT = 85, alltså medianläge; THREAT-episoden startar 1990-08-03.
- Slutsats om restcirkulariteten: den är **påtaglig men inte dominerande**. GPR har många toppar utanför D-listan och
  saknar toppar vid flera D-datum. Den kan alltså skilja sig från listan. Ordlistan kan ändå vara avstämd mot 2001/2003, se A1.3.
  Krav: de kanoniska episoderna 2001-09..11 och 2003-02..04 rapporteras separat, och resultatet ska också visas med dem
  uteslutna.

### A5. Dubbelräkning

- GPR:s åtta kategorier innehåller ingen handels- eller tullkategori. Under F-aktiva dagar ligger 0 av 154 p99-dagar för GPRD,
  0 för GPRD_ACT och 4 för GPRD_THREAT (2018-04-18, 2018-05-09/10, 2019-05-14). D och F är aldrig aktiva samtidigt i states_v1.
  Ingen dubbelräkning mot F av betydelse. Ingen marknads- eller kreditdata ingår, alltså inget överlapp med börs- eller
  kreditbaserade states (B är inte definierat i BRIEF; bedömningen gäller under antagandet att B inte är nyhetsbaserat).
- GPR och EPU är båda nyhetsräkningar men bygger på olika korpusar och ordlistor. Spearman månad 1985– mellan GPR och
  EPUNATSEC är 0,42. De får inte räknas som två oberoende bekräftelser.

---

## B. Bedömning per mått

### 1. GPRD_ACT (daglig, handlingar), 1985–2026: **HÅLLER MED VILLKOR**
Låses:
- Kolumn `GPRD_ACT` ur `data_gpr_daily_recent.xls`, sha256 `dac0727f…265e`. `event`, `var_*`, `GPRD_MA7` och `GPRD_MA30` används inte;
  egna glidande medel byggs.
- Värden lika med 0 sätts till saknade (86 dagar). De fylls inte.
- Mått: bakåtblickande 7-dagarsmedel (t−6..t), mot veckodagseffekten. Rangordnas med **expanderande percentil** mot
  alla 7-dagarsmedel före t. Utvärdering från 1988-01-01 (3 års inkörning och tunna artikelvolymer 1985–87). Inga fasta
  nivåtrösklar.
- Datering: GPR(t) beskriver t−1. Låst jämförelse: D-aktivering dag t mot måttet dag t+1.
- PIT: primärt den låsta sena vintagen (historiken 1985–2019 är stabil från 2022-03-01). Den ska kallas "sen vintage, samtida text",
  inte realtid. **Obligatorisk känslighet** 2022-02-24–: första-release-serie ur vintagearkivet (första vintage ≥ t),
  samt en lag på 35 dagar på slutliga värden. En slutsats står bara om den håller i båda.
- Period: 1988-01-01 till senaste dag med ålder >35 dagar i den låsta filen (t.ex. 2026-11-15), inte de sista 35 dagarna.
- 2001-09..11 och 2003-02..04 redovisas också uteslutna.

### 2. GPRD_THREAT (daglig, hot), 1985–2026: **HÅLLER MED VILLKOR**
Samma villkor som GPRD_ACT. Ska förregistreras som en **separat hypotes**: hot föregår handling, D-datumen är oftast
handlingar, och THREAT-episoder börjar före D-datum (16 resp. 24 p99-dagar inom 30 dagar *före*). Får inte väljas i efterhand
som "bästa" av ACT/THREAT/GPRD. Låst ordning: ACT primär, THREAT sekundär, GPRD (summa) bara rapporterad.

### 3. GPRD (daglig, total): **HÅLLER MED VILLKOR** (endast sekundär)
Samma villkor. Får inte räknas som oberoende av ACT och THREAT (summan av dem).

### 4. GPRH (månad, historisk, 3 tidningar), 1900–2026: **HÅLLER MED VILLKOR**
- Kolumn `GPRH` ur `data_gpr_export.xls`, sha256 `78b4329f…bf9c7d`. Varianterna NOEW/AND/BASIC används bara som
  förregistrerad känslighet, aldrig som ersättare.
- **Frekvens månad.** Jämförs bara med D aggregerat per månad (t.ex. andel D-aktiva dagar i månad m). Utsmetning till
  dagar är förbjuden.
- Rangordning: expanderande percentil med historik från 1946-01 (efterkrigsbas, eftersom 1900-basen gör att världskrigen tar alla toppar).
  Första utvärderade månad är 1950-01, dvs. D:s täckning. Ingen fast nivå.
- PIT: månad m räknas som känd först i m+1. Månadens D-aggregat jämförs med GPRH(m), som beskriver samma månad. Ingen prognostolkning.
- Period 1950-01..2026-11. Kanoniska månader (1950-07, 1962-10, 2001-09/10, 2003-03) redovisas också uteslutna.

### 5. SHARE_GPRH (månad, onormerad andel): **HÅLLER MED VILLKOR, men är redundant**
SHARE_GPRH är exakt proportionell mot GPRH (kvoten konstant 27,721) och ger identiska percentiler. Den tillför ingenting.
Lås **en** av dem (GPRH) så att de inte räknas två gånger. Rådet i D.md att föredra SHARE för att slippa normering är
verkningslöst när percentiler används.

### 6. GPRHA / GPRHT (månad, handlingar/hot): **HÅLLER MED VILLKOR**
Samma villkor som GPRH, med ordningen GPRHA primär och GPRHT sekundär, i förväg. GPRHT har sina toppar före krig
(1938-09, 1939-08, 1961-09). Det är fenomenet hot, inte eskalering, och ska tolkas så.

### 7. GPR (månad, 10 tidningar), 1985–: **HÅLLER MED VILLKOR** (sekundär)
Senaste månaden revideras +4,7 % (median). Villkor som för GPRH, med period 1985-01.. Överlappar GPRD och räknas inte som
oberoende av dagmåtten.

### 8. UCDP/PRIO ACD, mellanstatliga startdatum (`start_date2`, type `interstate`), 1946–2024: **HÅLLER MED VILLKOR** (händelsekontroll)
Egenskaper:
- 69 mellanstatliga episodstarter 1950–2024. Bara 35 har dagprecision (`start_prec2 = 1`). 17 har prec 5 och ligger då som
  placeholder på 12-31.
- `start_date2` är datum då episoden passerade tröskeln på 25 stridsdöda, satt i efterhand. Koreakriget är kodat som konflikt 235 med
  start **1949-05-31** (prec 3), inte 1950-06-25. Irak 2003 har 2003-03-23, inte 03-20. Kuwait 1990-08-02 och Ukraina
  2022-02-24 stämmer på dagen.
- Version **overifierad** (peacesciencer anger 20.1 men filen går till 2024). Publiceras årligen i efterhand, så måttet är inte PIT.
  Det duger som efterhandsfacit för fenomenet, aldrig som realtidsdata.
- Ingen marknadsdata och objektiva trösklar: klarar läckage och cirkularitet bättre än GPR. Ingen dubbelräkning.

Villkor: endast `type_of_conflict == "interstate"`, endast `start_prec2 ∈ {1,2,3}` (dag till vecka; prec 5-placeholders utesluts),
låst fil-sha256 `e040581f…6bdc`, matchning på månadsnivå (inte dag) med låst fönster. Täcker inte terror, embargo eller
gisslan och kan därför bara pröva den mellanstatliga delen av D. Det ska redovisas som partiell fenomenpassning.

### 9. COW-MID v5 (`cow_mid_disps`), 1816–2014: **HÅLLER MED VILLKOR** (bara bakåtkontroll, månad)
- Bara startmånad (`styear`, `stmon`, inga saknade). hostlev-fördelning: 2 = 74, 3 = 653, 4 = 1603, 5 = 106.
- **hostlev ≥ 4 är för brett för att mäta något:** en ny tvist börjar i 74,7 % av alla månader 1950–2014. Måttet blir då i
  praktiken alltid "på". hostlev = 5 (krig) har 15 starter 1960–79, 8 1980–99 och 1 2000–14.
- Kodningen gjordes i efterhand med stora revideringar mellan versioner (GML är en omkodning; GML har 2174 tvister mot COW:s 2436).
  Täckningen är tunn efter 2000 och slutar 2014.
- Villkor: förregistrera filtret innan något körs, t.ex. `hostlev == 5` *eller* hostlev ≥ 4 med stormaktsdeltagande. Stormaktsdeltagande kräver
  dyadfilen, som inte är nedladdad, så det är **overifierat** att det går. Låst sha256 `b0dedb0e…ed34a`. Endast månad. Period
  1870–2014, men D finns bara från 1950, så måttet är främst relevant för ett framtida D före 1950. GML-varianten används bara som känslighet.

### 10. COW Inter-State War v4 (år), 1823–2003: **FÄLLT** som fenomenmått för ett dagligt eller månatligt state
Bara årsupplösning i spegeln. Onset förekommer i 73 år 1870–2003, och 1970–1980 har onset i 9 av 11 år, så måttet skiljer dåligt
mellan år. Årsdata får inte göras om till dagar, och D har max 2 aktiveringar per år. Måttet duger högst som beskrivande
årskontext. Slutar 2003.

### 11. EPU National security (`EPUNATSEC`, FRED, månad), 1985–: **FÄLLT** som D-mått
- Dubbelräkning mot F: EPUNATSEC:s topp-3 %-månader innehåller **2025-03, 2025-04 och 2025-05** (tullperioden), och 4 av 16
  delas med EPUTRADE (F-kandidat F7). Spearman NATSEC–EPUTRADE 0,48, NATSEC–allmän EPU 0,58 och NATSEC–GPR bara 0,42.
- Konstruktionen kräver ekonomi- och osäkerhetsord, så den ekonomiska kanalen blandas in. Källan har ALFRED-vintages, men de är
  nekade här: PIT är **overifierat** och hela serien kan räknas om.
- Får inte användas som bekräftelse av D. Högst som beskrivande sidoserie, och då aldrig tillsammans med GPR som en
  "andra oberoende" källa.

### 12. Federal Register, EO med "national emergency", 1994–2026: **HÅLLER MED VILLKOR** (sekundär, USA:s policyrespons)
- 41 EO 2025–26, varav 19 med tull-, handels- eller importord i titeln. 13 EO publicerade −7..+30 dagar kring F-datum
  (bl.a. 2025-04-07 "Reciprocal Tariff…"). **Utan filter dubbelräknas F.**
- Kring D-datum (1994–): 10 EO (utskriften trunkerad efter 7), t.ex. 2001-09-25 terrorsanktioner, 2014-03-10/19/24 Ukraina och 2022-02-23 Ryssland, som
  publicerades *före* D-datumet.
- Villkor: (a) PIT-datum `publication_date`. (b) Uteslut titlar som matchar
  `(?i)tariff|dut(y|ies)|trade|reciprocal|import`. Regexen ska frysas, och de uteslutna titlarna listas. (c) Valfritt positivt filter
  `(?i)blocking property|sanction`, förregistrerat eller inte alls. (d) Låst snapshot-fil med sha256 (API-svaret ändras med
  hämtningstid). (e) Händelseserie eller räkning per månad, inte omgjord till daglig nivå. (f) Tolkas som USA:s respons, inte
  global eskalering, och fortsätter rutinmässigt (Venezuela, Mali), så basnivån är hög: 2020 hade 20 EO och 2021 16.

### 13. NVIX War (Manela–Moreira), 1889–2016: **FÄLLT**
Tränad mot VXO (optionsbaserad börsvolatilitet) på 1996–2009 och tillämpad bakåt. Det fäller led 2 (börsbaserat) och ger läckage
(framtida träningsdata för 1889–1985). Slutar 2016.

### 14. EMVNATSEC (FRED): **FÄLLT**
Skalad mot VIX och S&P 500-volatilitet (FRED-noten). Börsbaserad.

### 15. FDEFX (USA:s försvarsutgifter, kvartal): **FÄLLT**
Fel mekanism och ledtid (budgetprocess, kvartal eller år efter händelsen). Kvartalsdata kan inte pröva en aktivering på 121 dagar
utan omvandling till dagar. NIPA-revisioner, och vintages är nekade här.

### 16. USEPUINDXD/USEPUINDXM (allmän EPU): **FÄLLT** som D-mått
Mäter inte geopolitik (Spearman mot GPR månad 0,20). D.md listar den bara som referens.

### 17. AI-GPR, ICB: **ej prövade**
Inte nedladdade. AI-GPR är LLM-bedömning med modern kunskap och har därför hög läckagerisk på förhand. ICB är ett efterhandsurval av kriser.
Båda måste prövas separat innan de används.

---

## C. Villkor som gäller alla mått (ska stå i förregistreringen)

1. Fil, vintage och sha256 för varje serie låses före körning. Kolumnen `event` och alla etiketter är förbjudna.
2. Endast percentiler eller ranker beräknade på data före t (expanderande). Inga fasta nivåer och inga helurvalsstandardiseringar.
3. Frekvensen följer källan: dag (GPRD), månad (GPRH, GPR, EPU, COW-MID), händelse (UCDP, FR). D aggregeras uppåt till källans
   frekvens, aldrig tvärtom.
4. Primärt mått och ordning mellan varianter (ACT före THREAT före total; GPRH före NOEW/AND/BASIC) bestäms i förväg.
5. GPRD: separat känslighet med första release 2022-02-24– och 35 dagars lag. Nollvärden räknas som saknade.
6. Kanoniska episoder (2001-09..11, 2003-02..04, 1950-07, 1962-10) redovisas också uteslutna, eftersom restcirkulariteten
   koncentreras dit.
7. Inga jämförelser mot krisfönster, börsfall eller avkastning. Nyhetsmåtten (GPR och EPU) räknas som *en* informationskälla.

---

## Sammanfattning
- Håller med villkor: GPRD_ACT (primär, dag 1988–), GPRD_THREAT och GPRD (sekundära), GPRH/GPRHA/GPRHT (månad 1950–), GPR månad (1985–),
  UCDP ACD interstate (händelsefacit, ej PIT), COW-MID (endast med förregistrerat smalt filter, månad, ≤2014),
  FR national-emergency-EO (endast med frysta tullfilter, USA-respons).
- Fällda: NVIX War och EMVNATSEC (börsbaserade), EPUNATSEC (blandar in tullperioden 2025 och F:s EPUTRADE), FDEFX (fel mekanism),
  COW-krig (år), allmän EPU.
- SHARE_GPRH är exakt proportionell mot GPRH (konstant 27,721). Normeringen påverkar bara fasta nivåer, inte percentiler, och ska låsas bort.
- `event`-kolumnen är efterhandsetiketter (11 st, en av dem felplacerad i tiden) och förbjuds.
- GPRD-revideringar gäller de senaste ca 30 dagarna (median 13–18 %), inte bara en vecka. Första release överskattar ACT med ca 8 %.
  Historiken byggdes om 2022-02-24→03-01. Före 2022 finns inga realtidsvintages.
- Ordlistevalet är en stor frihetsgrad: GPRH mot GPRH_BASIC har Spearman 0,45. Variant måste låsas.
- Cirkularitet: 32–56 % av GPRD:s p99-dagar ligger inom 30 dagar efter D-datum, men det drivs av 2001 och 2003. Räknat i episoder
  är det 3–5 av 13–21. GPR har många toppar som D saknar (Gulfkriget 1991, där D nollställs, samt 2020-01, 2025-06 och 2026-03),
  och D har datum utan GPR-topp (1979-11, 2014-03). Restcirkulariteten är påtaglig men inte avgörande.
