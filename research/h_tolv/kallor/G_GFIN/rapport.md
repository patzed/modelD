# G Övervärdering (VARD) och G-FIN Överinvestering (GFIN)

Källagentens rapport, 2026-12-24. Inget här är jämfört med BNP, recessioner, kriser eller andra tillstånds effekter. Jag har bara tittat på täckning och storlek.

## Kort svar
| | G, Övervärdering | G-FIN, Överinvestering |
|---|---|---|
| Bör det förbli UNKNOWN? | Nej | Nej, men det är på gränsen |
| Etikett | HARLEDD | GROV |
| Effekt per 1 procent av BNP i dosen | -0,0012 (0 till -0,0024) | -0,095 (-0,02 till -0,25) |
| Dos i dag | 226 | 0 |
| Effekt i dag, procentenheter BNP | -0,27 (0 till -0,54) | 0 |
| Störst sedan 1970 | dos 241, september 2026: -0,29 | dos 5,7, fjärde kvartalet 1980: -0,54 |

Ingen studie jag hittade ger en säker BNP-effekt på fyra kvartal för någon av doserna. Båda talen bygger därför på två led.

## G, Övervärdering
**Dosen** är övervärderingen gånger börsvärdet i procent av BNP.
- Övervärderingen är hur många log-procent CAPE (kurs genom tio års inflationsjusterade vinster) ligger över snittet av alla värden sedan 1881 som var kända den dagen. I november 2026 är CAPE 39,3 mot normalt 16,4, alltså 87 log-procent.
- Börsvärdet är de icke-finansiella bolagens, ur Feds sektorräkenskaper (Z.1): 259 procent av BNP i senast kända kvartal. Det måste med, för samma procentuella kursfall kostar hushållen mer när börsen är stor. BIS årsrapport 2026 s. 24: "A major equity market correction could have larger macroeconomic consequences today than in the past."
- Nollan: aktierna är inte dyrare än sitt långa snitt. Låg värdering räknas också som noll.
- Tiden (REVISED_EXPOST_PUBLICATION_LAG): månadsvärden som gäller från första dagen i nästa månad. Konsumentpriset släpar en månad, vinsterna fem, och börsvärdet gäller från den dag Z.1 kom ut. Konsumentpriset för oktober 2025 publicerades aldrig, där används september.

**Effekten, två led.**
1. Värdering till avkastning. López-Salido, Stein och Zakrajšek (FEDS 2015-028r1), tabell B-2 s. 50, USA 1952-2015: 1 log-enhet högre CAPE ger 0,108 (medelfel 0,031) lägre log-avkastning nästa år.
2. Kursfall till BNP. Fed-stabens simulering 16 augusti 2001, "P-E ratio adjustment" (s. I-15 och I-17): P/E sjunker jämnt från 26 till 18 till slutet av 2002, styrräntan oförändrad. Tabellen anger tillväxt per halvår. Omräknat blir BNP-nivån 0,30 procentenheter lägre efter fyra kvartal, när 23,4 av 36,8 log-procent av fallet har skett: 0,0128 per log-procent. Börsen var då värd 119 procent av BNP, alltså 0,0107 per 1 procent av BNP i förlorat börsvärde.
3. 0,108 × 0,0107 = 0,0012. I dag betyder det 9 procentenheter lägre väntad avkastning än normalt, alltså ungefär stillastående kurser i stället för normal uppgång. Det är inte en förutsagd krasch.

**Spannet.** Övre änden: 0,108 + 1,28 × 0,031, gånger Fed-simuleringen från 20 juni 2002 (0,0161 per 1 procent av BNP). Nedre änden är noll, och det är ett eget antagande (se svaghet 2).

**Kontroller av led 2**, per 1 procent av BNP i förlorat börsvärde:
- Fed-simuleringarna mars 2000, juni 2001 och december 2001: 0,013, 0,013 och 0,017.
- Feds index för finansiella förhållanden (FCI-G, 2023): 0,013. Tumregeln 3 cent per dollar (Tealbook 9 mars 2018 s. 40), jämnt fall under året: 0,015.
- Avviker: bara konsumtionsekvationerna i dagens offentliga Fed-modell ger 0,003-0,004. Där saknas investeringar och följdverkningar. Skulle det stämma blir dagens effekt omkring -0,07.

**Dubbelräkning.** Delar kanal med L, G-FIN och P+3. Överskottsregeln mot L. Inget avdrag mot B och C, för simuleringen håller styrräntan fast och har ingen kreditpremie.

**Fenomenprov.** `prov_VARD.csv` är Tobins q: börsvärde genom bolagens nettoförmögenhet till återanskaffningsvärde (Z.1). Provet är inte helt oberoende, eftersom samma börsvärde ingår i dosen. Något fritt värderingsmått utan börskurs hittade jag inte. Läs ett positivt utfall som svagt stöd.

**Svagheter, de tre största först.**
1. Vad som är normalt avgör. Med snittet sedan 1952 blir dagens dos 180 (-0,22), med 30 års rullande snitt 82 (-0,10).
2. Den direkta mätningen stöder inte talet. Med källans egna tal hänger dagens värdering ihop med 0,6 procentenheter *högre* BNP-tillväxt året efter (medelfel 0,5) och 0,6 *lägre* året därpå (0,3). Källan jämför årsmedel, så de närmaste fyra kvartalen ligger ungefär mitt emellan, alltså nära noll (min tolkning).
3. Led 2 är en modellsimulering från 2001, uppräknad till ett börsvärde långt över det som källorna prövat (högst 163 procent av BNP, år 2000). Räknas talet upp som i dagens Fed-modell blir effekten -0,19, och utan uppräkning -0,12.
4. Mindre fel: avkastningen i led 1 innehåller utdelningar, och kursdelen är 10-28 procent mindre. Feds grundprognos innehöll redan ett litet kursfall, vilket drar åt andra hållet. Regressionen har 64 årsvärden och en trög förklaringsvariabel, vilket brukar överdriva sambandet. BNP ligger i nämnaren, men 2 procent lägre BNP höjer bara dosen 2 procent.

## G-FIN, Överinvestering
**Svar på frågan, för de tre stockmåtten.**
| Stockmått | Publicerat tal | Duger det? |
|---|---|---|
| Kapitalöverhäng | 7-12 procent av gapet slår igenom i investeringarna på ett år. Inget tal för BNP | Ja, som GROV |
| Överkapacitet | Inget tal för BNP. Lågt kapacitetsutnyttjande följs av svagare investeringar i två kvartal, sedan starkare | Nej, bara som fenomenprov |
| Skuldfinansierad investering | USA: real BNP efter fyra kvartal cirka +0,03 till +0,05 per procentenhet av BNP i ökad företagsskuld på tre år, 90-procentsband cirka -0,1 till 0,2 (Albuquerque, avläst ur figur) | Nej: noll, och skuldspåret är redan prövat i projektet |

**Dosen.** Icke-finansiella bolags maskiner och utrustning till dagens priser (Z.1) i procent av de fyra senaste kvartalens BNP, minus snittet av kvoten de tio föregående åren.
- Källan mäter just maskinkapital, och normalt är där ett fast förhållande mellan kapital och produktion. French, Klier och Oppedahl (Chicago Fed 2002) använder samma kvot, för allt kapital, som ett av sina fyra överhängsmått.
- Ändrad i dag: med ett enda kvartals BNP i nämnaren visade dosen 1,96 för andra kvartalet 2020, fast kapitalet stod stilla. Bara nämnaren hade rört sig. Källan använder årsdata, så nu används fyra kvartals BNP. Täckningen är annars nästan densamma (högst 5,98 före, 5,72 efter).
- Nollan: maskinkapitalet är inte större i förhållande till BNP än de tio åren före. Tioårssnittet är projektets befintliga normalläge för B och D.
- Tiden: kvartalsvärden från den dag Z.1 kom ut (75 dagar efter kvartalet före 2003, verkliga dagar därefter). Så vitt jag vet fanns serien inte i denna form på 1970-talet, därför RECONSTRUCTED_EXPOST och klockan "rekonstruerad".

**Effekten.** Caballero, Engel och Haltiwanger (Brookings 1995:2) följer cirka 7 000 amerikanska fabriker 1972-88 och mäter gapet mellan önskat och faktiskt maskinkapital. Ett gap slår igenom i investeringarna med 7-12 procent samma år (s. 4, figur 16 s. 33). Fabriker med för mycket kapital reagerar ännu mindre, ungefär 3-5 procent (avläst ur figur 8 s. 22). Ett överskott på 1 procent av BNP ger alltså ungefär 0,1 procent av BNP lägre investeringar på ett år. Att BNP faller lika mycket är mitt antagande: jag räknar varken med följdverkningar eller import.

**Spannet** är spridningen mellan tre studier: Desai och Goolsbee 2004 (0,02), huvudkällan (0,095), Tevlin och Whelan 2000 (0,25).

**Dubbelräkning.** Delar kanal med L, G och P+3. Överskottsregeln mot det största av L och G (i motorn: avdrag L;G, med VARD före GFIN).

**Fenomenprov.** `prov_GFIN.csv` är ledig kapacitet i tillverkningsindustrin: det snittliga utnyttjandet sedan 1948 som var känt då, minus kvartalets nivå (Fed G.17). French med flera använder det som sitt första överhängsmått. Högre värde ska betyda mer överkapacitet.

**Svagheter.**
1. Hur mycket kapital som är för mycket går inte att mäta säkert. Feds vice ordförande Ferguson sade 2004 att skattningarna av överhäng "are subject to considerable error". French med flera fick allt från inget överhäng till 284 miljarder dollar för samma uppgång, beroende på metod.
2. Ingen av de tre studierna mäter BNP, och de skiljer sig med en faktor tio.
3. BNP ligger i nämnaren: 2 procent lägre BNP ett helt år höjer dosen med ungefär 0,5. Dosen stiger också när maskiner blir dyrare. Den missar byggnader (även datahallarnas), programvara och forskning. Nollan i dag är knapp: kvoten är 24,42 mot normalt 24,47. Med allt kapital i stället för bara maskiner blir dosen 0,7 och effekten -0,06.

**Ett flödesmått som inte används.** Feds offentliga modell FRB/US har en skattad ekvation där investeringar över önskad nivå dras ned (koefficient 0,0736, t-värde 2,59, 1970-2017). I min uträkning försvinner 24 procent av överskottet på fyra kvartal. Feds egna serier säger att investeringarna låg 4,9 procent över önskad nivå andra kvartalet 2026, 0,7 procent av BNP. Det skulle ge ungefär -0,17 procentenheter. Jag använder det inte: det är ett flöde och inte en stock, och Feds önskade nivå räknas fram i efterhand med hela historiken.

## Studier om värdering och BNP
"Sf" betyder att bara sammanfattningen gick att läsa. Medelfel inom parentes.
| Studie | Vad den säger |
|---|---|
| López-Salido, Stein, Zakrajšek 2015, tabell 2, B-1, B-2 | Avkastning: -0,108 (0,031) sedan 1952, -0,128 (0,037) sedan 1929. BNP året efter: -0,066 (0,055) och 0,010 (0,046). Året därpå: 0,066 (0,036) och 0,145 (0,057), men 0,069 (0,050) när kreditmarknaden räknas med. "little predictive power for real activity" (s. 2) |
| Fed Greenbook, sex simuleringar 2000-2002 | Fem kursfall på 22-32 log-procent inom fyra kvartal: BNP-nivå -0,3 till -0,5. Den sjätte: 12 procent lägre kurser i slutet av 2003 ger -0,25 |
| Fed Bulletin jan 1999, tabell 4 s. 17 | Börsen -20 procent: BNP -0,4 efter ett år vid fast realränta, -0,2 med Taylorregel |
| Fed Tealbook 22 okt 2014 s. 6-7 | Samma kedja som min, mot övervärdering: cirka 1 procent lägre BNP-nivå på några år |
| Fed Tealbook juni och dec 2017 | Hög värdering ger "a fairly modest increase in the odds of substandard future returns". Kursfall 20 procent med högre kreditpremie: -0,75 |
| Fed Tealbook 9 mars 2018 s. 40-41 | 3 cent per dollar. Kursfall utan spridning: "unlikely to produce sizable adverse effects" |
| FCI-G, FEDS Note 2023, tabell 1 | Plötsligt kursfall 1 procent: BNP -0,021 på ett år |
| Chodorow-Reich, Nenov, Simsek (sf) | 3,2 cent per dollar och år. 20 procent högre kurser ger minst 0,75 procent fler arbetade timmar efter två år om räntan inte höjs |
| Ludvigson, Steindel, Lettau 2002 s. 117 | Penningpolitikens väg via förmögenheten: "little or no sign of a consumption-wealth channel" |
| Lettau, Ludvigson (sf) | Tillfälliga svängningar i förmögenheten påverkar konsumtionen lite |
| Jordà, Schularick, Taylor 2015, tabell 7 s. 27 | Aktiebubblor efter kriget, år 1: -0,55 (0,45) och -0,35 (0,69). Bubblan definieras av kraschen i efterhand |
| Campbell, Shiller; Stock, Watson (sf) | Värderingsmått förutsäger kurser, inte vinster. Tillgångspriser förutsäger BNP ostadigt |
| Cecchetti; Mishkin, White; Barro, Ursúa (sf) | Börsuppgångar påverkar knappt BNP i snitt men förvärrar de sämsta utfallen. Finansiell oro är problemet, inte kraschen i sig |
| Greenwood med flera (sf) | Tre års snabb ökning av både krediter och priser: cirka 40 procents krisrisk inom tre år, mot 7 normalt |
| Aikman med flera, FEDS 2016-055 | Motsatt tecken på kort sikt: hög riskaptit ger först expansion |
| Modugno, Roscoe, Zoi, FEDS 2026-065, tabell 2 s. 29 | Höga aktievärden mot sämre arbetslöshet i svansen, två år: t-värde 1,83 |
| Ma, Stebunovs, Temesvary, IFDP 1442 (2026), tabell 6 | Högt värderade marknader utomlands sänker den nedre svansen för USA:s tillväxt |
| Lansing, FRBSF 2026-33 | Rimlig CAPE är 35,8 eller 21,4 beroende på modell |

## Studier om kapitalöverhäng och investeringar
| Studie | Vad den säger |
|---|---|
| Caballero, Engel, Haltiwanger 1995 | 0,07-0,12 av gapet per år, mindre för fabriker med för mycket kapital |
| Tevlin, Whelan, FEDS 2000-11, tabell 1 s. 27 | 7 procent av gapet per kvartal (0,93; medelfel 0,02) = 25 procent på ett år. Hittar inget stabilt långsiktigt samband |
| Desai, Goolsbee 2004, tabell 1-4, s. 292-298 | Branscher -0,084 (0,069), kapitalslag -0,095 (0,097), företag -0,033 (0,023). "modest evidence of an overhang, at best" |
| McCarthy, NY Fed 2004, not 16-17 | Branscher år 2001: -0,266 (0,043). I uppgångsår inget mönster |
| French, Klier, Oppedahl 2002 | Halva överhänget borta på ett år |
| Fed-staben juni 2001; Ferguson juli 2001; Bernanke 2003 | Överhäng 20 procent i högteknik, 10 i annat: "only a moderately negative influence". "at least a modest amount of drag". Kapacitetsutnyttjande som förutsägare: "modest at best" |
| Fed Greenbook mars 2001, maj 2001, september 2002 | Antagna investeringsfall: -0,45 på fyra kvartal, -1 året efter, -1 per år. Ingen enhet för överhänget |
| BIS Bulletin 120 (2026), s. 5 | Slutet på tidigare investeringsuppgångar: mer än 1 procentenhet lägre tillväxt. Slutet känt först i efterhand |
| Beaudry, Galizia, Portier; Rognlie, Shleifer, Simsek (sf); Li, FEDS 2007-15 och FEDS Note 2026; BIS WP 1367 | Teori och modeller, inget tal per enhet överhäng |
| Albuquerque, BoE 935, s. 17 och bilagans figur D.2; ur projektets lista: Jordà med flera "Zombies at Large", Bridges med flera, Curcuru och Jahan-Parvar | Företagsskuld och BNP: runt noll i USA och i 17 länder (+0,25 (1,13) per 100 enheter), -0,14 per enhet i recessioner, +0,08 (0,10) |

## Varianter jag övervägde
- VARD: median i stället för snitt, start 1952, 30 års rullande snitt, utan börsvärde, percentil, avkastning minus realränta (bäst mot katalogtexten men utan publicerat ettårstal), Lansings modellvärde, Tobins q, pris mot försäljning.
- GFIN: ett kvartals BNP i nämnaren (se ovan), allt kapital (dagens dos 0,4-4,3 beroende på snitt; källan mäter bara maskiner), snitt av alla år eller 17 år (dagens dos 0), investeringar över trend, kapacitetsutnyttjande, företagsskuld, Feds investeringsgap.

## Det jag inte kunde kontrollera
- Om Beaudry, Galizia och Portier mäter hur djupa recessioner blir efter kapitaluppbyggnad. BIS-konferensens version är ren teori, och den tryckta kom jag inte åt.
- McCarthys uppsats 2003 och hela texten i studierna märkta sf. multpl.com gick inte att nå.
- CAPE-filen från GitHub går till december 2026 men saknar vinster efter september 2026. Konsumentpriset för november 2026 är en gissning i filen, så jag använder det officiella.
- Äldre årgångar av Z.1. Dagens reviderade siffror ligger på den dag de kom ut.

Allt byggs med `python3 -I`: `bygg_VARD.py`, `bygg_GFIN.py` (doser och prov) och `omrakning.py` (alla omräkningar).
