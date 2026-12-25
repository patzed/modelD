# INST: rödteamsgranskning av förslagen operationalisering och fenomenmått

Skriven 2026-12-22 av rödteamsagent (CLAUDE-CODE). Underlag: `kallor/INST.md` och data i `data/INST/`.
Inga tester av state mot fenomenmått har körts, och inga krisfönster, börsfall eller avkastningar har använts.
Det som redovisas är egenskaper hos varje serie för sig, samt hur mycket serierna överlappar med kreditstress.

**Reproducerbarhet**
- Skript: `skript/INST/rodteam_INST.py` (sha256 `17dea698…`) och `skript/INST/rodteam_INST_ifr.py` (`42a24c56…`). Båda körs med `python3 -I`.
- Fullständig utdata: `granskning/INST_rodteam_utdata.txt` (`3a3dca28…`).
- Nytt hämtat underlag:
  - FRED BAA10Y, NFCI, BAA och AAA i `data/INST/rodteam_fred/` (BAA10Y `5b116152…`, NFCI `7b2d6517…`). Nuvarande vintage, hämtad 2026-12-22.
  - Federal Register, dokumentnivå, alla RULE från Fed, Treasury, FDIC och OCC 1994–2026, i `data/INST/rodteam_fr_ifr/` (132 filer). Checksummor finns i `data/INST/SHA256SUMS_rodteam_fr_ifr.txt`.

---

## Gemensamt fynd: vad mäter typerna egentlig?

Enligt BRIEF är fenomenet för INST att "spelreglerna ändras". Exemplen är guldmyntfot, Bretton Woods, börsstängning, kapitalkontroller, moratorier, Basel och QE-start.

Alla fyra typerna mäter i stället främst **när en myndighet agerar akut**. Bara några av träffarna är faktiska regeländringar. Två saker visar det:
- Planerade regimskiften fångas inte. Exempel: QE1/TABS 2008-11-25 kl. 08:15, obegränsad QE 2020-03-23 kl. 08:00, Basel III-uttalandet 2010-09-12 (som har kategorin "Banking…" och inte MP) och AIG 2008-09-16 kl. 21:00 (kategori "Other").
- Rena räntebeslut räknas som INST trots att de bara är ett befintligt instrument som används (INST-B och INST-C).

Om typerna behålls måste statet därför döpas om och avgränsas till **"akut institutionell akt utanför ordinarie rytm"**. Det ska stå uttryckligen att planerade regel- och regimskiften inte täcks.

---

## INST-A: Feds Monetary Policy-meddelanden på helg, kl. ≥18:00 eller <08:00 ET (2006–)

**1. Läckage.**
- INST.md motiverar själv regelvalet med kända krisdatum. Där står att nyckelordsvarianten förkastades "eftersom den missade BTFP 2023-03-12". Regeln är alltså inte blind.
- Trösklarna saknar extern motivering och träffbilden är mycket känslig för dem. Basregeln ger 17 unika dagar. Varianterna ger:

| Variant | Dagar | Förändring mot basregeln |
|---|---|---|
| 17/08 | 31 | +14, mest rutinmässiga godkännanden av diskonto kl. 17 |
| 18/09 | 29 | +12, bland annat 2008-10-14, 2008-11-25 (QE1), 2011-11-30 och 2020-03-23 |
| 19/08 | 15 | 2008-09-19 och 2020-03-17 faller bort |
| 18/07 | 16 | 2008-10-08 faller bort |
| alla kategorier | 51 | |

- Gränsen 08:00 skiljer alltså 2008-10-08 (kl. 07:00, med) från 2020-03-23 (kl. 08:00, ute).

**2. PIT.**
- Alla 468 poster utan klockslag ligger mellan 2006-01-03 och 2008-08-25. Av dem är 70 MP-poster på vardagar. Bland dessa finns 2007-08-10, 2007-08-17, 2007-12-12, 2008-03-07, 2008-03-11, 2008-03-14 och 2008-01-22. För vardagar under den perioden är regeln blind, och om den perioden kodas som "ej aktiv" blir det systematiskt fel.
- JSON-filen visar webbplatsens nuvarande innehåll och har ingen vintage. Titlar och poster kan ha ändrats i efterhand (overifierat).

**3. Cirkularitet.** INST-A och INST-C publiceras båda via Feds pressarkiv, alltså samma kanal och samma beslutsfattare. 2008-10-08 finns i båda, och 2020-03-15/16 också sedan felet i INST-C rättats. A och C kan därför inte pröva varandra.

**4. Dubbelräkning.** Percentilerna beräknas för 1994–2026 och avser värdet före händelsedagen.

| Mått | Andel av INST-A-dagarna (n=17) över p90 | Basnivå | Median |
|---|---|---|---|
| BAA10Y | 0,65 | 0,10 | p96 |
| NFCI (nuvarande vintage, revideras) | 0,47 över p90, 0,76 över p80 | 0,10 resp. 0,20 | |

Omvänt ligger bara 35 % av BAA10Y-dagarna ≥p90 för 2006–2026 inom 121 dagar efter en INST-A- eller INST-C-händelse (41 % för NFCI-veckorna). INST är alltså ingen kopia av stress. Men när INST är aktivt sammanfaller det oftast med ett kredit- eller likviditetsstate.

**Utfall: HÅLLER MED VILLKOR (som state-operationalisering).** Följande ska låsas:
1. Täckningen börjar 2008-08-26, eftersom alla poster har klockslag därefter. 2006-01-03 till 2008-08-25 är UNKNOWN.
2. Regeln låses exakt som i INST.md: kategori "Monetary Policy", helg eller kl. ≥18:00 eller <08:00 ET, inga nyckelord. Ingen ny tröskel får väljas, eftersom granskaren nu har sett utfallen. Varianterna 17/08, 18/09, 19/08 och "alla kategorier" ska förregistreras som obligatorisk känslighetsredovisning. Rapporten ska ange att regeln inte är blind för kända datum.
3. Kunskapsdag: meddelanden före 16:00 ET gäller samma handelsdag. Övriga, liksom helg och helgdag, gäller nästa handelsdag. Avklingningen är 2^(-d/28).
4. Analysenheten är episoden, där händelser inom 28 dagar slås ihop. Efter 2008-08-26 finns 16 dagar men bara cirka 7 episoder: hösten 2008, 2010-05, 2013-10, 2015-07, 2020-03, 2023-03 och 2024-01.
5. Statet byter namn till "akut institutionell akt". Det ska stå uttryckligen att planerade regimskiften inte fångas.
6. Överlapp med M och C ska redovisas för varje aktivering. I stateväljaren får INST-A inte läggas till som en oberoende risk när C eller M redan är HIGH. Det används då som mekanismetikett.
7. Underlaget fryses: `fed_press_all.json` sha256 `ae2a5f0c…`.

### Fenomenmått för INST-A

**Federal Register, daglig RULE-volym (facetter): FÄLLT.**
- Säsong: december har 13,3 % av dokumenten för Fed, Treasury, FDIC och OCC, mot 8,3 % vid jämn fördelning.
- Politisk cykel: november–januari kring presidentskiften har i snitt 80 dokument, mot 57 andra år.
- Trend: cirka 230 dokument per år kring 2000 och cirka 110–170 efter 2017.
- 58 % av vardagarna har 0 dokument och p99 är 6.
- Volymen domineras av rutin. Treasury-RULE innehåller dessutom OFAC-sanktioner, till exempel för Irak 2003, vilket ger dubbelräkning mot D. Det finns också FinCEN- och skatteregler.
- Volymen mäter alltså inte fenomenet.

**FR-IFR (nytt förslag från rödteamet): HÅLLER MED VILLKOR.** Måttet bygger på RULE-dokument på dokumentnivå där fältet `action` börjar med "Interim final rule", alltså regler som införs utan föregående remiss.
- Underlag: 213 IFR totalt. 97 av dem har minst en av Fed, FDIC eller OCC och ligger på 92 unika publiceringsdagar. Antal per år: 2008 13, 2016 8, 2020 22, övriga år 0–6.
- Led 1, serien: oberoende. Annan utgivare och lagstadgad kungörelse, och urvalet sker efter rättslig form och inte efter klockslag.
- Led 2, mekanismen: delvis samma akt. FR-IFR är ett eko av besluten med några dagars eftersläpning. Exempel: pressmeddelandet 2008-09-19 kl. 18:00 publicerades i FR 2008-09-26. Urvalsprincipen skiljer sig dock från statets: rättslig form mot tidpunkt.
- Det måttet prövar är om en akt utanför rytmen faktiskt är en regeländring och inte bara kommunikation.

Följande ska låsas:
1. Bara dokument där Fed, FDIC eller OCC står som myndighet. Treasury-ensamma dokument utesluts.
2. Bara `publication_date`. `effective_on` får aldrig användas: 33 IFR har ikraftträdande före publicering, till exempel publicerat 2008-09-19 med ikraftträdande 2008-09-14.
3. Titlar om inflationsjustering av sanktionsavgifter och tekniska eller följdändringar utesluts (7 st.).
4. Fönstret är 0 till +30 kalenderdagar efter statets kunskapsdag. Jämförelsen görs mot en stressmatchad kontroll: dagar med BAA10Y ≥p90 utan INST-A-aktivering. Annars kommer överensstämmelsen bara från gemensam stress.
5. Episoden är analysenhet (cirka 7). Utfallet "otillräcklig styrka" ska förregistreras som giltigt.
6. Att `action`-fältet är komplett för åren 1994–2001 är overifierat, eftersom de åren har mycket få IFR. Det påverkar inte INST-A, som börjar 2008-08-26.

---

## INST-B: Bank Rate ändras en annan veckodag än torsdag (1870–1971)

**1. Läckage och veckodagsregeln.** Torsdag är den ordinarie dagen under hela perioden. Andelen torsdagsändringar per decennium:

| Decennium | 1840 | 1850 | 1860 | 1870 | 1880 | 1890 | 1900 | 1910 | 1920 | 1930 | 1950 | 1960 | 1970 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Andel torsdag | 0,84 | 0,93 | 0,82 | 0,83 | 0,97 | 0,94 | 0,94 | 0,87 | 1,00 | 0,94 | 0,93 | 0,88 | 0,75 (n=4) |

På 1940-talet skedde inga ändringar. Regeln är alltså inte fel i sig och har ingen uppenbar efterhandsjustering. Däremot är 19 av de 38 träffarna 1870–1971 från 1870-talet, då 17 % av alla ändringar gjordes en annan dag än torsdag och det alltså var rutin.

**2. PIT.**
- Datumen är beslutsdagar och inte ikraftträdandedagar. Bara 4 träffar faller på en fredag, och kända datum stämmer: 1890-11-07, 1914-07-31, 1914-08-01, 1931-09-21 och 1967-11-18.
- 9 träffar ligger på onsdag och 4 på fredag. Om datumen kan vara fel med ±1 dag kan alltså 13 av 38 träffar vara torsdagar som daterats fel. Det kan inte kontrolleras mot primärkälla (London Gazette eller The Economist nås inte), så det är overifierat.

**3 och 4. Mekanism och dubbelräkning.** Detta är den avgörande punkten. Under guldmyntfoten 1870–1913 har höjningar utanför torsdag samma profil av guldutflöde som torsdagshöjningar. Måttet är fyra veckors förändring i Issue Departments coin and bullion, enligt senaste Bank Return före händelsen.

| Period och dag | n | Median percentil | Andel ≤p20 |
|---|---|---|---|
| Torsdag 1870–1879 | 32 | 0,12 | 0,69 |
| Annan dag 1870–1879 | 19 | 0,17 | 0,63 |
| Torsdag 1880–1913 | 74 | 0,12 | 0,65 |
| Annan dag 1880–1913 | 9 | 0,15 | 0,67 |

Att ändringen sker en annan dag skiljer alltså inte ut någon egen mekanism. Det är samma försvar av reserven som vid torsdagshöjningar, det vill säga likviditets- och reservstress (M). Själva ändringen av Bank Rate är dessutom ingen regeländring. Undantagen, 1914-07-31/08-01, 1931-09-21 och 1967-11-18, fångas för att räntan råkade ändras samtidigt, inte för att regeln mäter regimskiften.

**Utfall: FÄLLT som INST-operationalisering.** Skälen är att måttet inte mäter det fenomen statet anger, och att det i data inte går att skilja från reservstress. Typen kan på sin höjd utredas som en akutmarkör inom M-familjen, men det ligger utanför INST.

**Fenomenmått INST-D för INST-B: FÄLLT.** Se nedan. Det finns i dag inget annat oberoende mått för Storbritannien före 1972. Paret kan inte förregistreras.

---

## INST-C: Feds målränta ändras mellan möten (1994–2020)

**1. Läckage.** Regeln är mekanisk och inte vald efter krisdatum.

**2. PIT och implementeringsfel.**
- I `derive_events.py` räknas också **oplanerade** möten (2020-03-02 och 2020-03-15) som ordinarie rytm. Därför blir 2020-03-16 felaktigt "ordinarie". När bara planerade möten räknas blir den en träff.
- 2020-03-04 blir en träff bara för att FRED daterar på ikraftträdandedag. Beslutet annonserades 2020-03-03.
- DFEDTAR före 1994-02-04 används korrekt inte.
- Ikraftträdandedagen ligger alltid samma dag som annonseringen eller senare, så den ger ingen framåtblick. Den kan däremot ge en dags fördröjning.

**3. Cirkularitet.** INST-C har samma kanal som INST-A, se ovan. 2001-09-17 är dessutom **exakt samma datum** som en D-händelse i SEL-CLAUDE-1, vilket ger dubbelräkning mot D.

**4. Dubbelräkning.** Av de 8 mellanmötesändringarna ligger 50 % ≥p80 i BAA10Y (median p81) och 50 % ≥p90 i NFCI.

**Utfall: FÄLLT som eget par.**
- Bara 9 händelser på 27 år när felet rättats.
- Det är ett räntebeslut och inte en regeländring.
- Det finns inget oberoende fenomenmått. FR-IFR är inte mekanismen bakom räntebeslut, och FR-volymen är redan fälld.

Om INST-C behålls som beskrivande komponent ska följande låsas:
1. Den ordinarie rytmen definieras bara av planerade möten.
2. Annonseringsdag används där den finns, annars ikraftträdandedag, som är konservativ.
3. Serien förlängs till 2026 med DFEDTARU.
4. Dubbletter mot INST-A och D slås ihop.

Komponenten testas inte.

---

## INST-D: stegbyten på ≥1 % i BoE:s fiduciary issue (1844–1939, veckovis)

- **Frekvens och PIT.** Bank Return-datumen är onsdagar (4 266) och lördagar (688). Veckodagen då returnen publicerades är overifierad, så kunskapsdagen är minst +1 dag. Tröskeln är känslig: 0,5 % ger 25 steg, 1 % ger 23, 2 % ger 19 och 5 % ger 15.
- **Mekanism.** Före 1923 är de flesta stegen sannolikt rutinmässiga överföringar av utgångna sedelrättigheter från landsortsbanker enligt 1844 års lag. Det gäller 1855, 1861, 1866, 1881, 1887, 1890, 1894, 1900, 1902, 1903 och 1923. Steget 1928-11-28 föreskrevs av en lag som antogs i juli 1928. Steget 1936-12-16 är en teknisk guldöverföring till EEA. Klassningen bygger på allmän historik och har inte kontrollerats mot primärkälla (overifierat). Bara ett fåtal steg är regelbrott eller akuta beslut, till exempel 1857, 1931 och 1939.
- **Som fenomenmått för INST-B.** 0 av 33 träffar 1870–1939 har ett D-steg inom ±28 dagar, mot cirka 1,3 väntat av slump. Inom ±56 dagar är det 2 mot 2,6 och inom ±91 dagar 2 mot 4,3. Serierna mäter olika saker och antalet händelser är för litet. Båda kommer också från samma sammanställning (Millennium v3.1), vilket ger svagt källoberoende.
- **Utfall: FÄLLT** både som fenomenmått för INST-B och som dagligt state, eftersom det är veckodata och inte får göras om till dagliga värden. Möjlig senare väg: klassa varje steg efter rättslig grund (Order in Council, lag eller Treasury minute) med primärkällor, och använd det bara på veckonivå.

---

## Federal Register-volym som eget state

**FÄLLT** av samma skäl som ovan: säsong, politisk cykel, trend och rutin dominerar. Treasury-delen ger dessutom dubbelräkning mot D (sanktioner).

---

## Vad kan förregistreras?

| Par (state-operationalisering, fenomenmått) | Status |
|---|---|
| (INST-A låst enligt villkor 1–7, täckning från 2008-08-26; FR-IFR Fed/FDIC/OCC på dokumentnivå enligt villkor 1–6) | **Kan förregistreras.** Det ska märkas "ej blind" och "led 2 delvis samma akt". Kontrollen ska vara stressmatchad och analysenheten episoden. |
| (INST-A; FR daglig RULE-volym) | Kan inte. Måttet är fällt. |
| (INST-A; INST-C) och (INST-C; INST-A) | Kan inte. Samma kanal, cirkulärt. |
| (INST-B; INST-D) | Kan inte. Båda är fällda, utan samvariation och utan gemensam mekanism. |
| (INST-C; FR-volym eller FR-IFR) | Kan inte. Måttet mäter inte den mekanism som ligger bakom räntebeslut. |
| (INST-D; något mått) | Kan inte. Veckodata och ingen klassning efter rättslig grund. |

Konsekvens: INST täcks bara 2008-08-26–2026 (USA). Åren 1870–2008 förblir UNKNOWN. Det är ärligare än att fylla perioden med INST-B, som mäter reservstress.

## Sammanfattning
- INST-A håller med villkor: täckning först från 2008-08-26, eftersom 70 MP-poster på vardagar saknar klockslag 2006–2008. Regeln låses som i INST.md, med obligatorisk känslighetsredovisning och märkningen "ej blind". Statet byter namn till "akut institutionell akt".
- INST-A är starkt överlappande med kreditstress: 65 % av aktiveringarna ligger ≥p90 i BAA10Y, mot 10 % som bas. Det får inte läggas till som oberoende risk när M eller C redan är HIGH.
- INST-B fälls. Veckodagsregeln stämmer (torsdag 82–100 % per decennium). Men höjningar utanför torsdag har samma guldutflödesprofil som torsdagshöjningar, så de mäter reservstress och inte regeländring. Hälften av träffarna är från 1870-talet.
- INST-C fälls som eget par. Skript-felet med oplanerade möten (2020-03-16) och dateringen på ikraftträdandedag (2020-03-04) ska rättas om typen behålls. N=9 och dessutom samma datum som D (2001-09-17).
- INST-D fälls: 0 av 33 B-träffar inom ±28 dagar, steg som mest är lagstyrd rutin, och veckodata.
- Federal Registers dagliga volym fälls: säsong i december, presidentskiften, trend och rutin, samt sanktioner som överlappar D.
- Rödteamets nya förslag FR-IFR (Fed, FDIC och OCC, dokumentnivå, bara publiceringsdag) håller med villkor som fenomenmått för INST-A.
- Det enda par som kan förregistreras är (INST-A låst, FR-IFR låst), med stressmatchad kontroll och episoder (cirka 7) som enhet. Utfallet "otillräcklig styrka" ska tillåtas.
- Åren 1870–2008 förblir UNKNOWN för INST.
