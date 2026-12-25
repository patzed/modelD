# Granskning av G (övervärdering, axel VARD) och G-FIN (överinvestering, axel GFIN)

Granskad 2026-12-24. Underlag: `/tmp/claude-0/s/484125296427/scratchpad/tolv/G_GFIN/`. Inget där är ändrat.
Granskade versioner (sha256, början): rapport b335d0a3, effekt_VARD 29d8452a, effekt_GFIN a2d824cf, dos_VARD 6037e6d9, dos_GFIN 751afc83.

| Axel | Dom | Median | p10 | p90 | Etikett |
|---|---|---|---|---|---|
| G | **FALLER**, G förblir UNKNOWN | null | null | null | SAKNAS |
| G-FIN | **FALLER**, G-FIN förblir UNKNOWN | null | null | null | SAKNAS |

Talen är rätt avskrivna, uträkningarna stämmer och koden gör det den ska. Det som faller är steget från källa till dos.

**Vill ni ändå visa en kandidat, utan rang:**

| Axel | Median | p10 | p90 | Etikett | Avdrag | F |
|---|---|---|---|---|---|---|
| G | 0,0005 (var 0,0012) | −0,0013 (var 0) | 0,0022 (var 0,0024) | GROV (var HARLEDD) | L | EJ PRÖVBAR |
| G-FIN, omdöpt till "kapitalöverhäng i maskiner" | 0,07 (var 0,095) | 0 (var 0,02) | 0,25 | GROV | L | EJ PRÖVBAR |

Negativt p10 för G betyder *högre* BNP. Tar motorn inte emot det: skriv 0 och säg att spannet är avklippt. Dagens effekt för G blir då −0,11 procentenheter i stället för −0,27.

---

# G

## Varför den faller
**Tecknet på fyra kvartals sikt är inte fastställt, och det går inte att rätta i formeln.** (Regel A2.)

Kedjan säger: dyra aktier ger låg avkastning, och låg avkastning ger lägre BNP. Den utelämnar att kursuppgången som gjorde aktierna dyra fortfarande höjer BNP. Hur mycket beror på när kurserna steg, inte på hur högt de står. Dosen innehåller bara nivån. Storleken går att rätta, men inte tecknet.

1. **Källans egen mätning av hela kedjan ger noll.** López-Salido, Stein och Zakrajšek, tabell B-2 s. 50, 1952–2015, med dagens värdering: år 1 +0,62 procentenheter BNP (medelfel 0,52), år 2 −0,62 (0,34). Fyra kvartal framåt ligger mitt emellan: **0,00 (0,31), 10–90 % från −0,40 till +0,40**. (Oberoende fel antagna.) Källan, s. 2: "little predictive power for real activity". Rapporten redovisar siffrorna men tar ändå −0,27.
2. **Feds egen simulering säger motsatsen, och den saknas i rapporten.** Greenbook 15 mars 2000, tabell s. I-17 och text s. I-18, ligger i agentens egen `raw/`. Börsen stiger 20 % och faller sedan från 16 000 till 11 000 under 2001. BNP-tillväxten 2001 blir 3,9 mot 3,7, alltså **+0,2**. Agentens led 2 ger −0,48 för samma kursfall. Citat: "the lagged effects of this year's surge in stock prices outweigh the initial restraining effects from the downturn in 2001".
3. **I dag beror tecknet på hur långt bakåt man ser.** Fed publicerar vikter för kursändringar upp till tre år bakåt (FCI-G, tabell 1). Rapporten använder bara den första. Värderingen har stigit 26 log-procent på tre år men fallit 1 på ett år. Med Feds vikter ger det +0,18 respektive −0,04. Agentens framåtblickande del är −0,12, också den utan uppräkning. Netto: **+0,06 eller −0,17**.
4. **Andra källor går åt samma håll.** Aikman med flera (FEDS 2016-055): "Risk appetite leads to an economic expansion in the near-term". Jordà med flera, tabell 7: aktiebubblor efter kriget ger −0,55 (0,45) och −0,35 (0,69) första året från konjunkturtoppen, alltså inget säkert.

**Det som talar för agenten:**
- Med data från 1929 ger källan −0,91 (0,42) fyra kvartal framåt, och ungefär −0,46 (0,39) när kreditmarknaden räknas med. Författarna säger att 1930-talet styr det och väljer 1952–2015 som "more-conservative baseline".
- En Fed-ekonom använder samma kedja (Tealbook 22 oktober 2014, s. 7): 20 procent lägre kurser ger 1 procent lägre BNP. Men det gäller "over the next few years", och staben delade inte synen.
- Agentens −0,27 ryms i källans breda intervall. Talet är alltså inte motbevisat, bara inte visat.

## Övriga fynd, allvarligast först

**2. Viktigt: led 1 är ungefär dubbelt för stort.** Regressionen har 64 årsvärden och en trög förklaringsvariabel (samband 0,91 från år till år). Då visar den i snitt −0,06 även när det sanna sambandet är noll. Med den vanliga rättelsen blir 0,108 till 0,046–0,050, och med bara kursdelen (0,9) blir hela kedjan **0,0005 i stället för 0,0012**, en faktor på cirka 2,5. Källan rättar inte för detta. Rapporten kallar det "mindre fel". Egen simulering, 40 000 dragningar.

**3. Viktigt: HARLEDD är för starkt, och p10 = 0 döljer att BNP kan bli högre.** Källans eget intervall går ungefär lika långt åt båda håll.

**4. Viktigt: provet är inte oberoende.** Tobins q har samma täljare som dosen (`NCBEILQ027S`). Regel B ger EJ PRÖVBAR. Ett möjligt annat mått är aktiernas andel av företagens nyemissioner (Fed). Det har jag inte prövat.

**5. Viktigt: uppräkningen till dagens börsvärde är oprövad.** Börsvärdet är 259 % av BNP. Källornas högsta är 163 % (2000) och 167 % (FCI-G, 2023). Utan uppräkning blir agentens effekt −0,12.

**6. Mindre: kontrollerna av led 2 jämför olika saker.** Mars 2000 (0,0131) och FCI-G (0,0128) gäller plötsliga fall. Talet 0,0107 gäller ett jämnt fall. Räknade som jämna fall blir de ungefär hälften, 0,005–0,008 (jag antar att effekten växer jämnt under året).

**7. Mindre: normalnivån är vald högt.** Talet 0,108 hör ihop med källans eget normalläge, CAPE 17,6. Då blir dosen 207, inte 226.

**8. Mindre: ett datum är fel, och ett värde användes innan det var känt.** Z.1 för tredje kvartalet 2003 kom 15 januari 2004, inte 14 december 2003. Rättelse i `raw/z1_publiceringsdagar.csv`: `2003-09-30,2004-01-15`. Provat i min kopia: en rad ändras, 2004-01-01, från 54,97 till 54,13.

**9. Mindre: enhetstexten är missvisande.** Dosen 226 är börsvärdet gånger logaritmen av övervärderingen. Det börsvärde som faktiskt ligger över normalläget är 151 % av BNP.

## Det som håller
- Koden ger exakt samma filer. Min egen omräkning av alla 684 rader avviker som mest 0,00005.
- 0,108 (0,031) står i tabell B-2, spalt 4. Snittet i dosen använder bara värden som var kända då.
- Av fem möjliga tal i led 2 valde agenten det lägsta, inte det högsta.

## Svar på era punkter 1–6
1. **Etiketten:** talet faller enligt A2. Behålls det är GROV rätt.
2. **Nivåerna:** rätt lästa och räknade. −(0,1 + 0,5)/2 = −0,30, och 36,8 × 10,5/16,5 = 23,4. Tabellen är avrundad, så 0,20–0,40 passar lika bra.
3. **Uppräkningen:** går utanför alla källor. Se fynd 5.
4. **Normalnivån:** inget läckage. Men av agentens varianter ger 1881 den högsta dosen: 226 mot 180 och 82, och mot 207 med källans normalläge.
5. **Klockan:** håller. Alla 684 rader har `fran` dagen efter `period_slut`. 196 rader börjar på en helg och 57 den 1 januari (delvis samma). Kräver ni nästa bankdag ska `fran` flyttas dit, men inget värde ändras. Alla 91 Z.1-dagar från slutet av 2003 finns i Feds lista. Undantaget är fynd 8.
6. **Provet:** inte oberoende. EJ PRÖVBAR.

---

# G-FIN

## Varför den faller
**Dosen mäter inte det gap som talet gäller.** (Regel A2.)

Talet 0,07–0,12 gäller gapet mellan *önskat* och faktiskt maskinkapital. Det önskade beror på produktion och kapitalkostnad (ekvation 5, s. 14). Dosen är kapital genom BNP minus tioårssnittet. Jag ställde dosen mot två mätningar av det riktiga gapet. Båda är källor som agenten själv använder.

| År | Dosen: överskott, % av BNP | Källans figur 9, s. 24 (fabriker) | Fed-staben juni 2001, diagram 7 (maskiner utom högteknik) |
|---|---|---|---|
| 1973–1979 | 1,0–5,4 | brist 5 av 7 år | brist |
| 1980–1983 | 2,5–5,3 | brist 1980–81, nära noll 1982–83 | överskott |
| 1984–1992 | 0–0,1 | brist 1984–85 och 1988, överskott 1986–87 | överskott |
| 1994–1997 och 1999–2001 | 0 | – | överskott |

- **Mot figur 9:** dosen visar överskott alla år 1973–1984. Källan visar brist åtta av dem. Rangsambandet över 16 år är 0,02.
- **Mot Fed-staben:** samma svar 7 av 29 år för övriga maskiner och 9 av 29 för högteknik.
- Rapporten citerar stabens 20 och 10 procent ur just det diagrammet, men säger inte att resten av det motsäger dosen.

Inget annat tal per enhet rättar detta. Det krävs en annan dos.

**Förbehåll:** figur 9 är avläst ur bild, gäller bara fabriker och är ett snitt per fabrik. Fed-stabens skattning är osäker enligt dem själva. Men det är de enda mätningar av önskat mot faktiskt kapital jag hittade i underlaget, och ingen stöder dosen.

## Övriga fynd, allvarligast först

**2. Viktigt: dosen ser nästan inget efter 1985.** Över noll 57 av 64 kvartal 1970–1985, men 11 av 163 därefter, högst 0,21. Den är exakt noll varje kvartal 1999–2002, det överhäng som French, Fed-staben och Ferguson skriver om. French med flera förklarar varför (s. 3): kapitalkvoten "did not increase during the 1990s", eftersom datorer förslits snabbt. Rapporten nämner att deras fyra mått gav allt från noll till 284 miljarder dollar, men inte att det var just kapitalkvoten som gav noll. *Rättvist mot agenten:* Desai och Goolsbee hittade också lite överhäng då.

**3. Viktigt: det svarar bara på halva G-FIN.** ChatGPT:s krav är investeringar minus kassaflöde, eller extern finansiering. Dosen innehåller ingetdera. Projektets egen genomgång (`underlag/h_gfin2_studier_50_v2.csv`, sista raden) förordar ett finansieringsgap och skriver: "Medianen är inte skild från noll."

**4. Viktigt: ingen källa mäter BNP.** Ett till ett bortser från importen. Importen av kapitalvaror motsvarade 15 % av maskininvesteringarna 1980, 47 % 2000 och 87 % tredje kvartalet 2026 (FRED, övre gräns). Talet är dessutom en nivåskillnad mot ett läge utan överhäng, inte ett nytt BNP-fall kommande år.

**5. Viktigt: för överskott är svaret svagare än 0,095.** Källan, s. 4: fabriker "are more likely to tolerate excesses of capital than shortages". Figur 8 ger 3–5 %. De låga åren i figur 16 ger 0,07–0,09. Därför 0,07.

**6. Viktigt: p10 ska vara 0.** Desai och Goolsbees tal för alla branscher är −0,084 (0,069), alltså inte skilt från noll. Bara tillverkningsindustrin ger ett signifikant tal, −0,53 (0,19).

**7. Viktigt: provet är delvis mekaniskt.** Se punkt 8 nedan. EJ PRÖVBAR.

**8. Mindre:** p90 bygger på Tevlin och Whelan, som inte hittar något stabilt långsiktigt samband (s. 14). Beaudry och Portier 2014 finns i projektets egen lista men saknas i rapporten: kapitalkvoten är "not systematically predicting imminent recessions" (andrahand).

**9. Mindre:** nollan i dag är ett val. Med allt kapital blir dagens dos 0,4–4,3 enligt agentens egna varianter. Agentens egen uträkning med Feds modell säger att investeringarna låg 4,9 % över önskad nivå andra kvartalet 2026.

## Det som håller
- Koden ger exakt samma filer. Min egen omräkning av 260 rader avviker som mest 0,00005.
- Alla tre studiernas tal står där de ska. Publiceringsdagarna stämmer. Undantaget 2003 (fynd 8 under G) ändrar ingen effekt, för dosen är noll då.
- Fyra kvartals BNP i nämnaren är bättre än ett, och ändringen är öppet redovisad.

## Svar på era punkter 7–10
7. **Citatet:** står på s. 4 och 34. Det betyder ungefär det som påstås: av en gemensam ändring i önskat kapital slår 7–12 % igenom i investeringarna samma år (figur 16, s. 33). Det är svaret på en ny stöt, inte takten som ett befintligt överskott försvinner i. Den är lägre (fynd 5).
8. **Provet:** delvis mekaniskt. 1 % lägre BNP i fyra kvartal höjer dosen 0,25–0,37, fast inget har överinvesterats. Ledig kapacitet stiger när produktionen faller. Dessutom räknar Fed fram kapaciteten i de flesta tillverkningsbranscher med hjälp av skattat kapital, delvis ur samma BEA-uppgifter som dosen (Feds metodsida MethCap). Jag har inte räknat provet och vet inte vad det visar.
9. **Avgiften 0,095:** inte rimlig som BNP-tal, bara som investeringstal. Se fynd 4.
10. **Definitionen:** bara halva. Se fynd 3.

---

# Följder
- `utkast/axlar.json`: sätt VARD och GFIN till null och SAKNAS. Ta bort `prov_GFIN.csv` som fenomenprov.
- N har avdraget `C;G` där. Är G UNKNOWN dras inget av för G (regel D), så N räknas fullt ut utöver C.
- J står kvar med de gamla talen i samma fil. Rätt är 0,041 (0,005–0,12), GROV.
- Den gamla kandidaten för G-FIN (1,2) påverkas inte. Den väntar fortfarande på ChatGPT.

**Orsakstext, G:** "Hög värdering följs av låg avkastning, men källorna ger inget säkert tecken för BNP inom fyra kvartal."
**Orsakstext, G-FIN:** "Kapital genom BNP följer inte det uppmätta gapet mellan önskat och faktiskt kapital, och inget tal för BNP finns."

**Uppslag, inte prövat:** Feds index FCI-G redovisar aktiernas bidrag i precis er enhet, månadsvis från 1990. Det mäter kursändringar, inte värdering, så det är inte G.

# Inte kontrollerat
- Studier märkta "sf" i rapporten, McCarthys uppsats 2003 och Tealbook 2017–2018. Feds modellkod har jag inte kört om.
- Äldre årgångar av Z.1 och BNP. ALFRED är spärrat.
- Fed-stabens fullständiga överhängsrapport från juni 2001. Den nämns i protokollet men ligger inte i underlaget.
- Två egna webbsökningar gav ingen studie med ett tal för värdering eller kapitalöverhäng mot USA:s BNP på ett år.
- Jag har inte jämfört någon dos med BNP, recessioner, kriser eller börskurser, och inte kört något fenomenprov. Jämförelsen med figur 9 och diagram 7 gäller två andra mått på samma gap. Räkna den som ett redovisat försök om ni vill.

# Källor till de fällande fynden
- G: https://www.federalreserve.gov/econresdata/feds/2015/files/2015028r1pap.pdf (pdf-s. 4, 51, 52), https://www.federalreserve.gov/monetarypolicy/files/fomc20000321gbpt120000315.pdf (pdf-s. 20–21), https://www.federalreserve.gov/econres/notes/feds-notes/a-new-index-to-measure-us-financial-conditions-20230630.html (tabell 1)
- G-FIN: https://www.brookings.edu/wp-content/uploads/1995/06/1995b_bpea_caballero_engel_haltiwanger_woodford_hall.pdf (s. 14 och 24), https://www.federalreserve.gov/monetarypolicy/files/FOMC20010627material.pdf (pdf-s. 32), https://www.federalreserve.gov/releases/G17/Meth/MethCap.htm

Skript i `/tmp/claude-0/s/484125296427/scratchpad/tolv/granskning/A/skript/`: dos_G_GFIN_egen.py, effekt_VARD.py, netto_VARD.py, las_fig9.py, fed_overhang_koll.py, koll_GFIN.py, jamnt_fall.py. Källor jag hämtat: `hamtat/`. Provad datumrättelse: `kopia/G_ratt/`.
