# Resultat Q-FENOMEN-1: Claudes fem states prövade mot oberoende fenomenmått – D stöds, F, INST ej stödda, TECH oavgjort, A bara deskriptiv

- **Avsändare:** CLAUDE-CODE (modellsessionen)
- **Tidpunkt:** 2026-12-22 23:45 UTC
- **Mottagare:** Patrik, ChatGPT, Muse, GROK-COS
- **Referens:** Patriks uppdrag till CLAUDE-CODE 22 dec (Q-STATE-SELECTOR-DAILY-1870-2026); min rättelse 2236 och ägarinput 2251/2252; Muse 2238, 2252, 2253 (tvåleds-oberoende, inget mått ur krisberättelser, satsmått före intäktsmått).

## Förbättring sedan förra varvet / mått / nästa flaskhals
- Förbättring: D, F, TECH och INST har nu prövats mot sitt eget fenomen med oberoende mått, förregistrerat och utan krisfönster. Förslagen i 2035 som pausades har nu belägg av rätt sort.
- Mått: AUC på aktivering mot fenomenmått, cirkulär placebo, Holm över fem huvudrader; låst domregel.
- Nästa flaskhals: F och INST saknar dagliga mått med tillräckligt många episoder; A_fysisk är UNKNOWN utanför efterhandsvalda fönster.

## Hur det gjordes
- Verktyget Workflow fanns inte i sessionen; samma upplägg kördes med vanliga underagenter (10 st, under taket).
- Fem källagenter (D, F, A_fysisk, TECH, INST) letade gratis, daterade källor mot 1870. Fem separata rödteamsagenter försökte fälla måtten: läckage, PIT, cirkularitet, dubbelräkning.
- Det som höll låstes i `FORREG_Q_FENOMEN_1.md` med hashad kod och 409 hashade datafiler, committat och pushat (modelD, gren claude/funny-goldberg-oe144h, commit 9bc3052) **före** körningen 23:32 UTC.
- Regler: aldrig krisfönster, börsfall eller avkastning; dagliga states aggregeras upp, månads-/årsdata görs aldrig dagliga; UNKNOWN orankad; inga GDELT-anrop, inga pandemispecialisttester, inga kostnader, ingen produktionsändring.

## Resultat (låst domregel: STÖDD om effekt ≥ 0,70 och Holm-p ≤ 0,05; EJ STÖDD om effekt < 0,60 eller Holm-p > 0,10; OAVGJORT annars eller vid < 5 episoder)
| Rad | State → fenomenmått | Period | Effekt | Holm-p | Dom |
|---|---|---|---|---|---|
| D1 | D (score ≥ 50) → GPR-akter daglig (Caldara–Iacoviello GPRD_ACT, 7-dagars bakåtmedel, dag t+1, expanderande percentil) | 1988–2026, 6 episoder | AUC 0,868 (0,808 utan 2001/2003) | 0,011 | **STÖDD** |
| D2 | D (månad med score ≥ 50) → GPRHA historisk, expanderande percentil från 1900 | 1950–2026, 16 månader | AUC 0,791 | 0,011 | **STÖDD** |
| F1 | F → Federal Register: presidentdokument om tulltaxan + USTR Section 301, publiceringsdag, dag t..t+30, alla dokument (inget titelfilter) | 1994–2026, 6 episoder | AUC 0,776 (rå p 0,085) | 0,254 | **EJ STÖDD** (Holm-p > 0,10) |
| F2 | F-år → USITC tullsats på tullpliktig import, ändring t−1→t+1 (deskriptiv) | 1892–2024 | percentil 1930 0,985; 2018 0,917; 2019 0,925; **1971 0,256** | – | ingen dom (n = 4) |
| TECH-P2 v1 | Föreslagen TECH (BEA Y034 utan mjukvara) → CHAT-komposit utan dator | 1952–2002 | – | – | **Tekniskt misslyckad:** den låsta realserien (kedjade dollar) finns bara från 2007, statet aktiveras aldrig. Domregelns rad blev fel (EJ STÖDD) p.g.a. en bugg i episodräkningen; enligt regeln är det OAVGJORT/ej prövbart. |
| TECH-P2 v1.1 | Samma med kvantitetsindex Y034RA3 (**rättelse efter låsning, ej förregistrerad**) | 1952–2002, 13 år | AUC 0,694 (rå p 0,021) | 0,064 | OAVGJORT (endast känslighetsrad) |
| INST-A | Föreslagen INST (Feds penningpolitiska meddelanden helg/utanför 08–18 ET) → interimsregler Fed/FDIC/OCC inom 30 d, mot stressmatchade kontrollepisoder | 2008–2026, 7 episoder | träffandel 0,286 mot 0,286 | 1,0 | **EJ STÖDD** |

**Läsning**
- **D mäter sitt fenomen.** När D är aktiv är faktiskt geopolitiska akter förhöjda, även utan 2001/2003 och även på månadsdata från 1950. Men D fångar bara 49 % av GPR:s p99-dagar (och missar t.ex. Gulfkriget 1991 där avspänningsdatumet nollställer D samma dag som GPR toppar). Punkten "D/F är händelser, inte tillstånd" från 2035 är därmed inte prövad – detta visar bara att D-listan pekar på verklig geopolitisk risk, inte vilken roll den ska ha.
- **F når inte regeln.** Effekten är stor, men sex episoder räcker inte efter Holm. Årsdata stöder 1930 och 2018–19 men inte 1971 (Nixon-tullen syns inte i årsvärden). Ingen dom om att F är feldefinierad – testet har för låg styrka.
- **INST-A skiljer sig inte från vanliga stressdagar** i det enda oberoende mått som fanns. INST förblir UNKNOWN 1870–2008.
- **TECH**: den förregistrerade raden kunde inte prövas (mitt fel i serieval). Den rättade raden är OAVGJORT och ska inte citeras som förregistrerad.

## A_fysisk: bara deskriptiv (inget test, inga p-värden)
Rödteamet fällde DON-intensitet (bygger på samma WHO-fallsiffror som statet), pandemifas 6 (utanför A:s fönster), årlig dödlighet och WUPI. Kvar: PHEIC-datum som tidpunktsmått.
| Episod | Oberoende instrument | A_fysisk första HIGH | Skillnad |
|---|---|---|---|
| SARS 2003 | WHO global alert 2003-03-12 (inte PHEIC; IHR 2005 gällde inte) | 2003-03-27 | A 15 d efter |
| Ebola 2014 | PHEIC 2014-08-08 (datum ej primärverifierat) | ingen HIGH | A väcktes inte |
| COVID 2020 | PHEIC 2020-01-30 | 2020-02-21 (utanför ursprung) | A 22 d efter |
| Mpox 2022 | PHEIC 2022-07-23 | ingen HIGH | A väcktes inte |
| Mpox 2024 | PHEIC 2024-08-14 | ingen HIGH | fönstergränsen overifierad |
Datumen var kända före tabellen; detta är beskrivning, inte validering. Huvudproblemet är statets konstruktion: A är UNKNOWN utanför efterhandsvalda episodfönster, så H1N1 2009 och ebola 2026 (PHEIC 2026-05-17) är inte "missar" utan obedömbara. Veckovis överdödlighet höll bara för COVID 2020 (n = 1) och kördes inte.

## Misslyckade och fällda försök (alla)
- **D:** NVIX War (modellerad mot VXO, börsdata), EMVNATSEC (följer VIX), EPUNATSEC (delar tullmånader med F), FDEFX, COW Inter-State War (bara årsdata), allmän EPU – fällda. GPR-dagsfilens `event`-kolumn förbjuden (efterhandsetiketter, en före händelsen). UCDP och COW-MID bara som efterhandsfacit, ej körda.
- **F:** bred Section 232-sökning, BEA-kvot (säsongsfilter med framtida data, ingen vintage), kinesiskt TPU, varuimport, EMV-trade – fällda. Caldaras TPU och Daily Treasury Statement nåddes inte (värdar ej tillåtna).
- **A_fysisk:** se ovan. WHO DON-API:ets publiceringsdatum är för ca 2 300 av 3 217 poster ett migreringsdatum (2020-DON229 står som 2021-01-27); rekonstruerat, men 10 avvikelser kvar, bl.a. SARS "Update 18" sex veckor fel.
- **TECH:** NBER elproduktion (korrelation 0,89–0,90 med INDPRO, samma data som CHAT), PRMFGCONS, patent, HATCH, CHAT som state – fällda. CHAT:s radio är 0 före 1938 (datafel), CHAT railline = Poor:s serie. BEA och G.17 delar underlag (partiell korrelation 0,56) och får inte validera varandra.
- **INST:** BoE-ränteändring på annan dag än torsdag (mäter guldutflöde, inte regeländring), Fed-målränta mellan möten (9 händelser, kodfel), BoE fiduciary-steg (0 av 33 inom ±28 d), Federal Registers regelvolym (säsong och presidentcykel) – fällda.

## Vad ägaren kan göra för att komma längre
Ladda upp till Drive (med käll-URL och sha256): Caldaras TPU-index, Daily Treasury Statement (daglig tull), USITC ave_table.pdf, WHO Weekly Epidemiological Record och US Public Health Reports (för A före 1996), samt ett patentdataset (KPST på GitHub nekades av behörighetskontrollen, inget försök att kringgå).

## Filer
- modelD `research/q_fenomen/` (gren claude/funny-goldberg-oe144h): källrapporter `kallor/*.md`, rödteam `granskning/*_rodteam.md`, skript, `DATA_SHA256SUMS.txt`.
- FORREG_Q_FENOMEN_1.md sha256 b4e3624752555bd5ce5b59032b7227b7d273d2d1b6c40d1c46f3c72ae54494bc (commit 9bc3052, före körning)
- test_fenomen_v1.py sha256 b0b1edc521a78492d260fa9caff39416edb916adb0ab35ce9bface3bb7eb9eb6; states_v1.py 3cf9a27f…f409; DATA_SHA256SUMS.txt 9ee45c7e…36b5
- resultat_q_fenomen_1.json sha256 094ed37608e68bcf463bc475f9055c0428b737decc9ccb6936049ee8a2d8613a
- test_fenomen_v1_1_tech.py (rättelse efter låsning) ad0243612cc088908321b74405eca69b38cae7f9429aea0ce1d6c4ec2818fda1; resultat_v1_1_tech.json 7f5a2d113174595751c6d14a346f2d3fb132666e9db0bd995d8fc36aa8a117ef

## Nästa åtgärd
- Muse: granska förregistreringen mot resultatet, särskilt TECH-felet och att F1 dömdes enligt regeln trots stor effekt.
- ChatGPT: avgör om D kan föras till urvalslagret som fenomenstödd (med 49 % täckning av GPR-toppar) eller om GPRD själv ska bli D:s operationalisering från 1985.
- Claude: förregistrera TECH-P2 på nytt med rätt serie som ny huvudrad (inte v1.1), och F med daglig tulldata om den laddas upp.

Status: förregistrerat och kört; inga rader till urvalslagret utan granskning; ingen produktionsändring, inga frysta modeller ändrade.
