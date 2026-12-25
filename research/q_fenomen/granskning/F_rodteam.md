# Rödteam, spår F (handelspolitisk chock): försök att fälla kandidatmåtten

Skrivet 2026-12-22 av CLAUDE-CODE (rödteam-underagent) enligt `research/q_fenomen/BRIEF.md`.
Underlag: `kallor/F.md`, `data/F/*`, `states_v1.py`/`data/states_v1.csv` (kolumn F), `scripts_F/fr_fetch.py`.
**Inga tester av F mot något mått är gjorda.** Det jag har tittat på i datat: filhashar, titlar och dokumenttyper i
Federal Register-filerna, täckning, luckor, fördelning och hur 1930/1971 ser ut i måtten själva. Alla kontroller
kördes med `python3 -I` (skripten låg i stdin/scratchpad och sparades inte i repot).

## 0. Förkontroller som gäller alla mått

- **Hashar:** alla 13 CSV-filer i `data/F/` ger samma sha256 som `kallor/F.md` anger (kontrollerat med `sha256sum`).
- **Förregistreringen är inte bevisad:** docstringen i `fr_fetch.py` säger "förregistrerade här, ändras inte efter titt",
  men hela `research/q_fenomen/` är ospårad i git (`?? research/q_fenomen/`). Det finns ingen commit eller tidsstämpel som
  visar att frågorna låstes innan någon tittade på resultaten. **Villkor för alla mått:** commit med filhashar, kodhash
  och regler nedan *innan* något test körs.
- **F:s täckning:** F är känt från 1930-01-01 och har 10 aktiveringar: 1930, 1971, sju datum 2018–2019 och 2025.
  Inget av måtten täcker både 1930 och 1971 med tillräcklig upplösning (se tabellen i avsnitt 3).
- **Samma kunskap bakom båda sidor:** F-listan och FR-frågorna är skrivna av samma agentfamilj, som vet att 2018–19 års
  åtgärder gick via Section 232 och 301. Frågor som namnger just de verktygen (F2, F3) är därför valda med kunskap om F.
  Den enda frågan som inte beror på verktyg är F1. Lagen kräver att varje presidentiell tulländring ändrar HTSUS, så
  termen "Harmonized Tariff Schedule" fångar alla sådana ändringar oavsett lagstöd.

---

## F1 – Federal Register, presidentdokument med "Harmonized Tariff Schedule" (1994–2026)

**1. Läckage.** Inga börskurser. Dokumenten ändras inte i efterhand. Två risker:
- (a) Fältet `signing_date` hämtas ur dokumentet. Signeringsdagen var inte offentligt känd före publiceringen (eller före Vita husets pressmeddelande), så den får inte användas som PIT.
- (b) API:ts sökindex och metadata (t.ex. `executive_order_number`) kan ändras. Därför ska **filen** låsas med sin hash (95a8a09b…), inte frågan.

**2. PIT.** `publication_date` är korrekt PIT och konservativ. Stickprov visar att den ligger 2–11 dagar efter signeringen (2018-12-21 → 2019-01-07 för AGOA). Den ligger alltså systematiskt *efter* F-listans datum, som ofta är tillkännagivandedagar (t.ex. F 2018-03-01 mot publiceringen 2018-03-15). Fördröjningen är ingen läckagerisk, men den gör att ett fönster måste låsas i förväg.

**3. Cirkularitet. Allvarligast för F1.**
- Rådatat är inte valt efter F. Det är en fulltextträff på en lagstadgad term, 282 dokument, 2–33 per år. Men **riktningsregeln i F.md är skriven efter att man sett 2018–2025 års titlar**. Ordet "Reciprocal Tariff" förekommer bara från 2025, och "Section 232/301" är de verktyg F-listan bygger på. Rapporten säger också uttryckligen att F1 och F2 "måste slås ihop för att täcka F-listan". Sammansättningen motiveras alltså delvis av att träffa F.
- Titeln avslöjar inte riktningen. "Adjusting Imports of Steel/Aluminum" omfattar både höjningar och undantag eller lättnader. Exempel: 2018-05-07 förlängda undantag, 2019-05-21 och 2019-05-23 när tullarna mot Kanada och Mexiko togs bort. "Modifying Reciprocal Tariff Rates" (publicerad 2025-04-15, signerad 2025-04-09) är **pausen**, alltså en av F:s egna av-händelser. Detsamma gäller 2025-05-21 (signerad 2025-05-12, också ett F-av-datum).
- Ett riktningslöst antal räknar därmed F:s avspänningar som "chock". Om riktningen bedöms för hand blir den cirkulär, eftersom bedömaren kan historien.
- Min grova lexikonsortering av titlarna gav 109 restriktiva träffar, 114 liberaliserande, 7 med båda och 52 med ingetdera. Gruppen "ingetdera" innehåller restriktiva åtgärder som lexikonet missar: 2009 års däcktullar ("To Address Market Disruption…"), 2026-02-25 "Temporary Import Surcharge" och 2026-09-14 "Excluding Certain Canadian Products From Importation".

**4. Dubbelräkning.** F1 innehåller **sanktions- och säkerhetsdokument** som hör till D:s fenomen, till exempel:
- 2001 Sierra Leone-diamanter, 2004 Liberia, 2013 burmesisk jade
- 2023-12-26, 2025-08-11 och 2026-02-11 Ryssland
- 2026-10-21 "Sanctioning Russia and Iran Act"

Dokument som genomför frihandelsavtal och NTR (NAFTA, Uruguayrundan m.m.) överlappar dessutom med INST:s fenomen (regeländringar).

**Dom: HÅLLER MED VILLKOR.** Villkor att låsa:
1. Data = `fr_presdoc_hts.csv`, sha256 95a8a09b…, 1994-01-01..2026-11-02. Händelsedag = `publication_date`. `signing_date` får inte användas.
2. Mekanisk titelklassning med lexikonet fryst ordagrant i förregistreringen:
   - RESTRIKTIV: titel matchar `^(Imposing|Adjusting Imports|To Facilitate Positive Adjustment|Regulating Imports)` eller innehåller `Surcharge|Additional Duties|Increas`.
   - LIBERALISERANDE: `Duty-Free|Beneficiar|Preferences|Normal Trade Relations|Implement.*Agreement|Terminat`.
   - Allt annat (Amendment, Modifying, Further, Excluding m.m.) = OKLASSAD.
   - Regeln får inte ändras efter test. Det ska uttryckligen deklareras att lexikonet skrevs efter att 2018–2025 års titlar setts.
3. Redovisa två varianter, båda låsta: F1a = alla dokument (riktningslös "tullpolitisk aktivitet") och F1b = RESTRIKTIV. Ingen variant får väljas i efterhand.
4. Undanta titlar som matchar `Blocking Property|Prohibiting the Importation|National Emergency|Sanction|Threats to the United States by the Government of` från F (de är D-kandidater). Antalet undantagna ska redovisas.
5. Fönster och jämförelse (t.ex. [0, +30] dagar efter aktiveringsdagen, mot dagar utan aktivering inom 1994–2026) ska låsas före test. Basnivån ska anges per period, eftersom frekvensen inte är stationär (2–10 per år före 2018, 33 år 2025 och 31 år 2026).
6. Täckning från 1994: F:s aktiveringar 1930 och 1971 får UNKNOWN för F1, inte "ingen träff".

## F2 – Federal Register, USTR-notiser med "Section 301" (1994–2026)

**1. Läckage.** Inga kurser. Samma risk med sökindex som för F1, så filen låses med hash (715533c5…).

**2. PIT.** `publication_date` gäller. `signing_date` är tomt i alla rader. USTR tillkännager beslut dagar före FR-publiceringen. Exempel: F 2019-05-06 är dagen för en tweet, medan FR-notisen kom 2019-05-09.

**3. Cirkularitet. Fäller den föreslagna titelregeln i dess nuvarande form.**
- Regeln "Notice of Action" / "Notice of Modification" ger **32 träffar, och alla är från 2018 eller senare. Inga träffar finns 1994–2017**, trots att Section 301-sanktioner fanns då. Exempel:
  - 1999-04-19 bananer och 1999-03-25/1999-07-27 hormonkött, titlade "Implementation of WTO Recommendations…"
  - 1995-02-07 "Determination of Action Concerning the People's Republic of China…"
  - 1996-07-17 "Termination of Increased Duties…"
  - 2019-10-09 Airbus, "Notice of **Determination and** Action"
- Regeln följer alltså USTR:s titelstil från 2018 och framåt, det vill säga F-epokens stil. Då blir måttet i praktiken "Kinatullarna 2018–" och nästan identiskt med F-listans 2018–2019-del.
- Riktningen är dessutom oklar. 2019-12-18 "Notice of Modification" hör till fas ett, med sänkningar (F-av 2019-12-13), och 2020-01-22 likaså. Övrigt brus: 440 av 456 rader är "Notice", varav en stor del gäller undantag ("Product Exclusions"), kommentarsförfaranden och informationsinsamling. Det är en **administrativ svans** som mekaniskt följer på F-händelserna och därför är cirkulär i tid.

**4. Dubbelräkning.** Överlappar inte med F1: ingen gemensam document_number, eftersom USTR och presidenten är olika kanaler. Unionen F1∪F2 är dock motiverad av att täcka F-listan (se F1, punkt 3).

**Dom: HÅLLER MED VILLKOR, bara i union med F1 och bara med en titelregel som gäller alla epoker.** Villkor:
1. Data = `fr_ustr_301.csv`, sha256 715533c5…, händelsedag = `publication_date`.
2. RESTRIKTIV 301-åtgärd: titeln innehåller `Notice of Action|Determination of Action|Determination and Action|Notice of Modification of Section 301 Action|Implementation of WTO Recommendations|Increased Duties` och *inte* `Terminat|Exclusion|Request for (Public )?Comment(s)? Concerning Proposed|Procedures|Information Collection|Not To Reinstate`. Lexikonet fryses ordagrant.
3. Två låsta varianter: F2-snäv (utan "Modification") och F2-bred (med). Båda redovisas.
4. Undantag (Product Exclusions) och förlängningar räknas aldrig som chock. De är följder av F-händelserna.
5. Deklarera att titelformerna före 2018 identifierades genom att läsa 1994–2017 års titlar. F har inga aktiveringar då, så ingen F-träff kan ha styrt valet, men det påverkar basnivån.

## F3 – Federal Register, "Section 232" + "Trade Expansion Act", alla myndigheter

- **Cirkularitet i tid och verktygsval:**
  - 472 rader, varav 1–5 per år 1994–2017 och sedan 37 (2018), 34 (2019), 40 (2020), 71 (2025) och 168 (2026). Ökningen består av Commerce-utredningar och undantagsnotiser (354 rader från Commerce), alltså av administrationen *efter* tullbesluten.
  - Termen namnger just det verktyg som 2018 års F-datum bygger på.
- **Dubbelräkning:** 66 av de 74 presidentdokumenten finns redan i F1. De 8 som inte finns där är utredningsbeslut eller genomförandedokument, till exempel "Addressing the Threat… Copper" (2025-02-28) och sanktionslagen 2026-10-21.

**Dom: FÄLLT.** Måttet är i praktiken en svans av F:s egna händelser plus en dubblett av F1. Det mäter inte en oberoende chock.

## F4 – USITC/HSUS, tullar som andel av importvärdet (årlig, 1821–2025, via GitHub-spegel)

**1. Läckage.**
- Inga kurser.
- Kolumnen `tariff_law` och **uppdelningen av 1930 vid exakt 1930-06-17/18** är historiskt kuraterade och samma händelse som F:s första aktivering. Varje jämförelse mellan halvåren använder alltså en gräns som F själv har gett.
- Spegelns beskrivning (`datapackage.json`) är skriven som en berättelse kring Smoot-Hawley och 2025. Det påverkar inte siffrorna men visar att urvalet av vad som lyfts fram är efterhandsdrivet.
- 2025-värdet (7,8 %) kommer från utgåvan i mars 2026 och kan revideras.
- Spegeln är inte verifierad mot originalet (usitc.gov är ingen tillåten värd).

**2. PIT.** Årlig, utan vintage. Försiktig PIT: år t är känt 1 juli år t+1. Före 1918 gäller budgetår som slutar 30 juni.

**3. Cirkularitet.** Själva kvoten är inte cirkulär, eftersom den bygger på realiserad uppbörd. Kolumnen `tariff_law` och halvårsraderna för 1930 är däremot cirkulära.

**4. Dubbelräkning och störningar.**
- Kvoten stiger utan ny politik vid deflation, eftersom specifika tullar då väger tyngre. Exempel: 1920 6,4 % → 1921 11,4 % (där också nödtullen 1921 ingår) och 1931–33 17,8 → 19,8 %.
- Kvoten påverkas av importens sammansättning. Vid 1930-gränsen steg andelen tullfri import från 64,6 till 69,5 %, och duties/total gick från 15,8 till 13,7 % medan duties/dutiable gick från 44,6 till 44,9 %. Det visar att sammansättningen ensam kan vända tecknet på måttet.
- Kvoten delar mekanism med konjunktur- och deflationsstates.
- **1971 syns inte** i årsdatat (6,5 → 6,1 → 5,7 % för 1970–72).

**Dom: HÅLLER MED VILLKOR.** Villkor:
1. Bara hela år. 1930 summeras från de två halvårsraderna via kolumnerna i tusental USD (duties_collected / total_imports respektive dutiable_imports). `tariff_law` och halvårsgränsen får inte användas.
2. Frekvens = år. Värdet för år t gäller från t+1-07-01. Inga dagliga värden.
3. Primärt mått: duties_to_total_pct. Känslighetsvariant: duties_to_dutiable_pct. Båda förregistreras.
4. Förändringsdefinitionen (t.ex. Δ procentenheter år t mot t−1) låses före test.
5. Ett deflationsår (fallande KPI, källa låst i förväg) markeras och redovisas separat som känd störning.
6. 1971 räknas som "ej upplöst" (UNKNOWN), inte som utebliven reaktion.
7. Åren före 1930 används bara som basnivå, eftersom F är UNKNOWN då. Transkriberingen för 1821–1895 påverkar därför inte F.
8. Rekommendation: ägaren laddar upp `ave_table.pdf` till Drive så att raderna för 1929–35, 1970–73 och 2017–25 kan kontrolleras mot originalet före test.

## F5 – NBER Macrohistory, månatliga tullintäkter (m15001) ÷ total import (m07028), 1871–1959

**1. Läckage.** Inga kurser. NBER:s sammanställning återger publicerade tal, men troligen slutliga årsboksvärden och inte förstatryck (overifierat). Det ger en liten risk för revideringsläckage.

**2. PIT.** Månadsvis, ingen vintage. Försiktig PIT: månad t är känd i slutet av månad t+2 (importen rapporterades senare än tullarna).

**3. Cirkularitet.** Ingen i datat. Däremot ligger juni 1930 tvärs över F-datumet 1930-06-17, så regeln för vilken månad händelsen räknas till måste låsas.

**4. Dubbelräkning och störningar.** Samma deflations- och sammansättningsstörning som F4. Täljare och nämnare kan vara förskjutna en månad mot varandra (tullen uppbärs vid förtullning, importen registreras vid ankomst). Inga hål finns (1054 respektive 1240 månader). Nivåbrott syns i januari 1954 (från ca 47–51 i slutet av 1953 till 40,4), i linje med FRED:s anteckning om bokföringsbyte. Måttet täcker bara 1930 av F:s aktiveringar.

**Dom: HÅLLER MED VILLKOR.** Villkor:
1. Kvot = m15001 / m07028 per månad, NSA, utan glättning. Alternativt ett låst rullande 3-månadersfönster, men valet görs före test och bara ett får väljas.
2. Händelsemånad = första hela månaden efter aktiveringsdagen (för 1930: juli 1930). Juni 1930 utesluts.
3. PIT = t+2 månader. Ingen omvandling till dagliga värden.
4. Bara 1930 kan prövas. Resultatet ska redovisas som n = 1, utan generalisering.
5. Fönstret efter 1953 används inte (bokföringsbytet), vilket ändå ligger utanför F:s aktiveringar.

## F6 – BEA NIPA, tullintäkter (B235RC) ÷ varuimport (A255RC), kvartal från 1959 och år från 1929

**1. Läckage. Fäller kvartalsserien.**
- B235RC1Q027SBEA och A255RC1Q027SBEA är **säsongsjusterade (SAAR)**. Säsongsjusteringen (X-13) är ett tvåsidigt filter som använder framtida observationer, så värdet för 1971Q3 i dag innehåller information från efter 1971.
- Serierna har dessutom genomgått omfattande revideringar, och vintage kan inte nås (ALFRED nekas, api.stlouisfed.org kräver nyckel).

**2. PIT.** Kvartalsserien kan inte PIT-säkras. Årsserien (NSA) är reviderad men inte säsongsfiltrerad.

**3. Cirkularitet.** Ingen.

**4. Dubbelräkning.** Årsserien drivs av samma tulluppbörd som F4 (Treasury-tullintäkter) och tillför ingen oberoende information. Varuimporten i nämnaren är konjunkturkänslig.

**Om 1971 (egenskap, inte test):** F6-kvartal är det enda tillgängliga måttet med upplösning nog för fyramånaderstullen. I nuvarande vintage stiger kvoten 1971Q3–Q4 (ca 6,5 % och 8,7 %, mot 5,7 % i 1971Q2 och 1972Q1). Siffrorna är säsongsjusterade och reviderade och kan därför inte användas som PIT-mätning.

**Dom kvartal: FÄLLT** så länge vintage och NSA-serie saknas. Kan prövas igen om ägaren skaffar en FRED/ALFRED-nyckel och första vintage hämtas.
**Dom år: FÄLLT som självständigt mått** (dubbelräkning med F4). Får bara redovisas som känslighetsvariant till F4 och räknas inte som oberoende bekräftelse.

## F7 – EPUTRADE (Baker–Bloom–Davis, kategori handelspolitik), månadsvis 1985–2026

**1. Läckage.**
- Inga kurser (till skillnad från EMV).
- Tidningsurvalet i Access World News ändras, och serien normaliseras om. Revideringar är sannolika men overifierade (ingen vintage).
- Ordlistan för handelstermer är från BBD (2016), alltså skriven före 2018 och 2025, men efter 1930 och 1971 (som serien ändå inte täcker).

**2. PIT.** Månad t är känd ca 1–2 månader senare (senaste observation 2026-10 per 2026-12-22).

**3. Cirkularitet.** Nyhetsgenomslag är just det F-listan valdes efter: datum ur minnet som var minnesvärda för att de syntes i media. Ett test mäter därför främst att uppmärksammade händelser fick uppmärksamhet. Det är nära en tautologi och en svag bekräftelse. Fördelningen är extremt skev (median 74,7, p95 1214, max 7956), så några få månader dominerar varje medelvärde.

**4. Dubbelräkning.**
- EPUTRADE bygger på en **delmängd av samma artikelpool** som EPU totalt (artiklarna måste uppfylla E+P+U och dessutom innehålla handelstermer).
- D-spåret (`kallor/D.md` §6) använder EPUNATSEC och jämför med USEPUINDXD/USEPUINDXM, alltså samma familj.
- Om något annat state (t.ex. B) använder EPU totalt är EPUTRADE inbäddad i det.

**Dom: HÅLLER MED VILLKOR, som sekundärt uppmärksamhetsmått och aldrig som ensam validering.** Villkor:
1. Fil sha256 fd6a753b…, månadsvis, ingen omvandling till dagliga värden. Värdet för månad t används som PIT från t+2.
2. Transformation låst före test, t.ex. log eller rangpercentil inom 1985–2026, för att tämja skevheten.
3. Måttet räknas inte som oberoende bekräftelse tillsammans med någon annan EPU-serie (D:s EPUNATSEC eller ett eventuellt B-state), och inte heller ihop med TPU (Caldara m.fl.) om den laddas upp senare.
4. Det deklareras i förväg att F7 mäter uppmärksamhet och osäkerhet, inte handling. En träff höjer inte F1/F2/F4:s slutsats till "bekräftad".

## F8 – CHNMAINLANDTPU (Davis–Liu–Sheng), månadsvis 2000–2026

- Samma nyhetsmekanism som F7, alltså dubbelräkning i mekanism utan att något nytt fenomen mäts.
- Statskontrollerad press (Renmin, Guangming) speglar Pekings kommunikationsvilja, inte USA:s handelspolitiska handling.
- Serien täcker bara episoderna 2018–2025, som F1+F2 och F7 redan täcker.
- 12 månader är exakt 0 (t.ex. 2000-05, 2011-07). Det tyder på glesa artikelantal och brus i botten.
- Att välja ut "Kina-datum" ur F-listan i efterhand vore cirkulärt.

**Dom: FÄLLT.**

## F9 – IMP0004, varuimport (Census), månadsvis 1989–2026

- Måttet mäter ingen politik, bara volym, som drivs av konjunkturen. Det delar mekanism med varje konjunkturstate.

**Dom: FÄLLT** som fenomenmått (får bara vara nämnare, och då låst i förväg).

## F10 – EMVTRADEPOLEMV

- Enligt FRED:s anteckning skalas serien mot VIX och S&P 500-volatilitet, och artiklarna filtreras på börsord. Den är alltså byggd med börsdata.

**Dom: FÄLLT** (bekräftar källrapportens bedömning).

## Ej nåbara kandidater (bedöms inte, bara riskanteckning)
- **Daily Treasury Statement, tullintäkter per dag:** äkta daglig realiserad serie. Starkaste möjliga komplementet till F1, men samma deflations- och sammansättningsstörning som F4 och ingen vintage (statiska dagsrapporter, vilket är bra). Ägaren behöver ladda upp den.
- **TPU, Caldara m.fl.:** samma nyhetsmekanism som F7 och därmed samma dubbelräkningsregel. Täcker 1971, men bara på månadsnivå.
- **Census CAL_DUT_MO och Global Trade Alert:** kräver nyckel eller registrering, så måste laddas upp.

---

## 3. Vad varje mått kan säga om F:s aktiveringar (täckning, inte resultat)

| Mått | 1930 | 1971 | 2018–19 (7 st) | 2025 | Frekvens |
|---|---|---|---|---|---|
| F1∪F2 (villkorat) | UNKNOWN | UNKNOWN | ja | ja | dag (publicering) |
| F4 | ja (helår) | ej upplöst | ja (år) | ja (år, preliminärt) | år |
| F5 | ja (juli 1930) | UNKNOWN | UNKNOWN | UNKNOWN | månad |
| F7 | UNKNOWN | UNKNOWN | ja | ja | månad |

1971 kan inte prövas PIT-säkert av något nåbart mått. Det enda som har upplösningen är F6-kvartal, som är fällt. Det är en lucka i fenomenmåtten, inte ett belägg för eller emot F.

## Sammanfattning
- HÅLLER MED VILLKOR: **F1** (FR-presidentdokument om HTSUS; publiceringsdag, frysta titellexikon, riktningsvarianterna F1a/F1b, sanktionsdokument undantagna till D), **F2** (endast i union med F1; titelregel för alla epoker, eftersom den föreslagna regeln bara träffar 2018 och senare), **F4** (årlig tullkvot; bara hela år, `tariff_law` och 1930-halvåren förbjudna, PIT t+1-07-01, deflationsmarkering), **F5** (månatlig tullkvot, bara 1930, händelsemånad juli 1930, PIT t+2), **F7** (EPUTRADE, bara sekundärt uppmärksamhetsmått, räknas inte med annan EPU/TPU).
- FÄLLT: **F3** (administrativ svans och dubblett av F1), **F6** kvartal (säsongsjustering och revideringar utan vintage) och år (dubbelräkning med F4), **F8** (nyhetsdubblett, statspress), **F9** (inte politik), **F10** (börsdata).
- Största risken: riktnings- och titelreglerna för FR är skrivna efter att 2018–2025 setts. F:s egna av-händelser (2025-04-09, 2025-05-12, 2019-12-13) dyker upp som FR-dokument och räknas som "chock" om riktningen inte låses mekaniskt.
- Ingen förregistrering är bevisad ännu (katalogen är ospårad i git). Commit med hashar före varje test.
- 1971 kan inte prövas PIT-säkert. Ett riktigt dagligt realiserat mått kräver att ägaren laddar upp DTS-data.
