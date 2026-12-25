# J (Lokal bankkris) och M (Belåning och kort finansiering)

Källagentens rapport. Data hämtade 2026-12-24. Doserna har inte jämförts med BNP, recessioner, kriser, börskurser eller andra tillstånds effekter.

## Slutsats
- **J kan få rang, men blir alltid liten.** BNP blir 0,074 procentenheter lägre på fyra kvartal (spann 0,017–0,117) per procent av USA:s personinkomst i inlåning hos stängda banker. Etikett HARLEDD. Vid dosens högsta värde, 3,55, är det 0,26 procentenheter före avdrag för C.
- **M bör förbli UNKNOWN.** Dosen går att mäta nästan varje dag, men inget tal för effekten håller. Etikett SAKNAS.

## J: dosen
Dos = inlåning i banker som FDIC räknar som stängda (`RESTYPE = FAILURE`) de senaste 365 dagarna, i procent av USA:s personinkomst i årstakt.
- Måttet är källans eget: Ashcraft delar inlåningen i den stängda banken med länets personinkomst.
- `fran` är dagen efter stängningen. Personinkomsten för en månad används från den första i tredje månaden efter, vilket täcker även försenade publiceringar.
- **Noll** betyder att ingen bank stängts på 365 dagar. Det är uppmätt, eftersom listan är en totallista.
- **Sparbanker:** de som FDIC försäkrade ingår hela vägen. Sparkassor försäkrade av FSLIC (S&L) ingår först från 1980, den första stängningen i maj 1981. Luckan är liten: enligt FDIC:s egen historik (kap. 4, s. 168) hade bara 143 sådana med 4,5 miljarder dollar i tillgångar fallerat under de 45 åren före 1980.
- Räddningar där banken levde vidare räknas inte, till exempel Continental Illinois 1984, Citigroup 2008 och Bank of America 2009.

Täckning: 1970-01-01 till 2026-12-24, 2 834 rader. Median 0,026. Över noll 93,5 % av dagarna. Högst 3,552 (1990-02-03). Senast 0,024. Uppmätt noll 1 354 dagar, senast fram till 2023-03-10.

## J: effekten, steg för steg
1. Ashcraft (2003, NY Fed Staff Report 176, i AER 2005) använder två naturliga försök i Texas. FDIC stängde friska dotterbanker för att moderbanken fallit. Bankernas läge var alltså inte orsaken.
2. Tabell 11, s. 42: länets reala inkomst året efter är −0,0485 (medelfel 0,0473) för 1988 och −0,0995 (0,0479) för 1992. Det är en nivå, inte en tillväxttakt, och ligger ungefär fyra kvartal efter stängningen.
3. Vägt med medelfelen: −0,0737 (0,0337), alltså 0,074 procent per 1 procent av inkomsten.
4. Från län till land: effekten gånger landets andel. Det förutsätter att län inte påverkar varandra och att personinkomsten rör sig som BNP.
5. Övre gränsen är 1,28 medelfel: 0,117. Samma regel nedåt ger 0,031. **Nedre gränsen 0,017 är ett eget antagande.** Det är källans tal för alla stängda banker 1969–2002 (tabell 2, s. 32) och nära Kandracs för 2008–2010. Dosen innehåller alla stängda banker, inte bara friska.
6. Per 1 procent av affärsbankernas inlåning, som frågan var ställd, blir det ungefär 0,05 (0,01–0,08) med dagens förhållande mellan inlåning och inkomst (0,72).

**Före och efter insättningsgarantin.** För 1900–1930 fann Kupiec och Ramirez 4 procentenheter lägre BNP per 0,14 procent av bankernas skulder, alltså nära 30 per procent. Det är omkring 500 gånger mer än talet ovan. Då låstes insättarnas pengar inne, och staten motverkade inte konjunkturen aktivt. De talen får inte användas på 1970 och framåt.

**Orsak eller följd.** Correia, Luck och Verner visar att banker nästan alltid faller efter egna förluster, och låg tillväxt förutsäger fallissemang. Enkla samband överdriver därför effekten (Ashcraft s. 2). Därför bygger medianen på stängda friska banker.

## J: dubbelräkning med C
Överskottsregeln, samma dag: `max(0, 0,074 × dos_J − 1,7 × EBP över noll)`. Före 1973-04-15 saknas C. Då visas J brutto, märkt "överlapp ej prövat". Dosen är då högst 0,02, så det påverkar inget.
Ett skäl för att lägga ihop dem finns: jämförelsen mellan län räknar bort sådant som drabbar hela landet, till exempel en bred kreditåtstramning. Jag behåller ändå den försiktigare regeln, eftersom talet vilar på två fall i en enda delstat.

## J: studier
| Studie | Var och när | Resultat | Läst |
|---|---|---|---|
| Ashcraft 2003, friska banker | Texas 1988, 1992 | −0,074 (0,034) per 1 % av inkomsten efter ett år, växer till cirka −0,17 efter sex | fulltext |
| Ashcraft 2003, alla banker | USA 1969–2002 | −0,017 (0,007). Små fall −0,143, stora −0,013. Övertagen av brobank −0,009 | fulltext |
| Kandrac 2014 | USA 2008–2010 | −0,003 (0,022), eller −0,017 vid snittlig koncentration (tabell 10, s. 38) | fulltext |
| Kupiec och Ramirez 2009 | USA 1900–1930 | −4 procentenheter BNP per 0,14 % av skulderna, inom tre kvartal | fulltext |
| Grossman 1993 | USA 1863–1914 | liten stöt −8, stor −26 procentenheter | via Kupiec och Ramirez, s. 11 |
| Bernanke 1983 | USA 1930–33 | dyrare och knappare kredit fördjupade depressionen, inget tal per enhet | sammanfattning |
| Miron och Rigol 2013 | USA 1930-talet | **nära noll**: "little indication" av en betydande effekt | sammanfattning |
| Calomiris och Mason 2000 | USA 1930–33 | fallissemang förklaras mest av bankernas och ekonomins läge | sammanfattning |
| Gilbert och Kochin 1989 | tre delstater 1981–86 | **svagt eller inget samband**. Ashcraft: "weak evidence". Kupiec och Ramirez: inget | andrahand |
| Clair och O'Driscoll 1994 | Texas 1981–91 | **inget tydligt samband** | andrahand |
| Correia, Luck och Verner 2024 | USA 1863–2024 | fallissemang är följd av förluster, ingen BNP-effekt räknad | fulltext |
| Hundtofte (SR 823) | USA 1980-talet | uppskjutna stängningar gav cirka 1 % lägre årlig tillväxt senare | fulltext |
| San Francisco Fed 2024-11 | USA 2023 | alla kreditstötar, även mars 2023: 0,4 procentenheter högre arbetslöshet | fulltext |
| IMF våren 2023 | USA 2023 | nästan 1 % mindre utlåning, 0,44 procentenheter lägre BNP | bara sökutdrag |

## J: varianter som övervägdes
Med övertaganden med stöd (högst 4,58). Med allt stöd (högst 13,81, mest Bank of America 2009). Tillgångar i stället för inlåning (4,27). 90 dagar (2,08). Andel av affärsbankernas inlåning (7,46, saknas före 1973). Dessutom BNP som nämnare, avtagande vikt över året och antal banker. Valet följde källans mått, inte något utfall.

## J: svagheter
1. Talet vilar på två fall i Texas, på 38 och 17 berörda län. Det första är inte skilt från noll efter ett år.
2. Effekten per dollar är mycket mindre för stora fall (0,013) och när en brobank tar över (0,009). De tio största stängningarna sedan 1970 står för 46,5 % av all inlåning i dosen. Talet är därför troligen för högt för 2008 och 2023. Ashcraft själv tror tvärtom att friska banker underskattar effekten (s. 23). Med det breda talet som median blir det 0,017 (0,009–0,025).
3. Steget från län till land är mitt antagande. Den som är strängare kan sätta etiketten GROV. Personinkomsten innehåller bidrag som dämpar fallet. Utan dem är Kandracs tal ungefär 1,6 gånger större.

## M: dosen
Dos = räntan på företagscertifikat minus räntan på statsskuldväxlar, den del som ligger över gapets egen median de senaste tio åren.
- Till och med augusti 1997: månadssnitt, sex månaders löptid (`CP6M` minus `TB6MS`, före 1970 NBER:s `M13002` till medianen). Gäller från den 8 i nästa månad, då Feds veckoblad H.15 hunnit täcka hela månaden.
- Därefter: dagsvärden, tre månader, icke-finansiella bolag med högsta betyg (`DCPN3M` minus `DTB3`). Gäller från nästa bankdag. Varje löptid jämförs med sin egen median.
- **Noll** betyder att gapet är uppmätt och inte större än normalt.

Täckning: 1970-01-01 till 2026-12-24, 5 475 rader. Median 0. Över noll 41,6 % av dagarna. Högst 3,24 (1974-08-08). Senast 0. 61 dagar saknar färskt värde (äldre än 45 dagar): januari–februari och augusti 2006, juli–augusti 2023 och mars 2024.

## M: varför inget tal
1. **Effekten försvinner när C och styrräntan räknas bort.** Friedman och Kuttner (1993, s. 50): gapets förmåga att förutsäga BNP "disappears when, as here, shocks to that spread are orthogonalized with respect to both monetary policy and default risk". Den del som inte redan ligger i C eller B är alltså noll i den studien, och bara den delen får M enligt överskottsregeln.
2. **Tecknet byter efter 1984.** Lown med flera (2000, tabell 3, s. 8): −2,03 (1,35) i årstakt nästa kvartal 1967–1984, +0,87 (3,72) 1990–1998. Ungefär −1,3 och +0,5 över fyra kvartal. Inget är skilt från noll.
3. **Sambandet kom från två händelser,** 1974 och 1980 (Emery 1994, s. 1). Utanför urvalet 1992–2011, alltså även med 2008, blir BNP-prognosen sämre med gapet än utan (Faust med flera 2012, tabell F-2, s. 47).
4. **Mängderna ger motstridiga svar.** Adrian och Shin finner 0,21 per procentenhet skuggbankstillväxt. Med Moench, på nästan samma data, finner de ingen signifikant effekt på BNP (SR 422, s. 33).

Kandidat som inte godkänns: omkring −1,2 procentenheter BNP per procentenhet gap, från urval som slutar 1984 och 1992, utan att C är borträknat.

## M: studier
| Studie | Mått | Resultat | Läst |
|---|---|---|---|
| Lown, Morgan och Rohatgi 2000 | samma räntegap, BNP | −2,03 (1,35) före 1984, **+0,87 (3,72)** efter 1990 | fulltext |
| Friedman och Kuttner 1993 | samma gap, BNP | cirka −0,3 % efter fyra kvartal av en vanlig stöt, **noll** efter kontroll (figur 6 och 9) | fulltext, avläst ur figur |
| Friedman och Kuttner 1991, 1994 | samma gap | 7–22 % av BNP-variationen till 1990, missade 1990–91 | fulltext |
| Emery 1994 | samma gap | **ingen information** utan 1974 och 1980 | fulltext |
| Bernanke 1990 | flera räntegap | prognoskraften klart sämre efter 1980 (s. 59) | fulltext |
| Estrella och Mishkin 1996 | samma gap, recessioner | **ingen** träffsäkerhet på fyra kvartal | fulltext |
| Gilchrist, Ortiz och Zakrajšek 2009 | flera räntegap | gapet "has lost much of its forecasting power since the early 1990s" (s. 5). Artikeln från 2012 gick inte att läsa | fulltext |
| Faust med flera 2012 | samma gap, BNP | prognosfelet 9 % **större** med gapet | fulltext |
| Adrian och Shin (SR 398) | skuggbankers tillgångar | 0,21 på BNP-tillväxt i kvartalet (tabell 4.1, s. 39) | fulltext |
| Adrian, Moench och Shin (SR 422, 428) | mäklares och skuggbankers balansräkning | skuggbanker **inget**, mäklares eget kapital +0,4 % efter fyra kvartal, riskaptit har effekt även med EBP | fulltext |
| Brunnermeier med flera 2021 | TED-gapet skilt från kreditgapet | "strong real effects" enligt Ajello och Perez-Orive 2018. Talet gick inte att läsa | **andrahand** |
| Álvarez med flera 2019 (IFDP 1245) | Euribor minus OIS, euroområdet | 0,2 procentenheters stöt: −1,3 till −2,6 summerat över fyra kvartals årstakter. Gäller banker, kreditrisk ej borträknad | fulltext |
| Del Negro med flera (SR 520) | likviditetsstöt i modell | −4,4 % för 1,8 procentenheter, kalibrerat för 2008 | fulltext |
| Bernanke 2018 | panik i kort finansiering | främsta orsaken till krisens djup, inget tal per enhet | fulltext |
| Benmelech med flera 2016 | ABCP och bilköp | cirka en tredjedel av fallet i bilköp 2009 | sammanfattning |
| Covitz, Liang och Suarez 2009 | ABCP-rusningen 2007 | beskriver rusningen, ingen BNP-effekt | fulltext |

## M: varianter, dubbelräkning och svagheter
Varianter: hela gapet, tre månader redan från 1971, finansiella bolag, femårsmedian, blandad median över skarven, TED, ABCP, certifikat minus OIS, skuggbankers tillgångar (Z.1), repo och FINRA:s marginallån. Mängderna föll på att de revideras, kommer kvartalsvis med tio veckors fördröjning eller börjar sent.
Regel om M får ett tal: överskottsregeln mot C, och källan måste ha räknat bort styrräntan (B).
Svagheter: (1) gapet blandar kreditrisk, styrränta och brist på växlar, (2) skarven 1997 byter löptid och insamling, (3) det täcker bara de säkraste bolagens certifikat, inte haircuts, marginalkrav eller tvångsförsäljning.
**Det som kan ändra domen:** Brunnermeier, Palia, Sastry och Sims (AER 2021) skiljer ett TED-gap från kreditgapet, från 1973. Den som kan öppna figurerna där bör läsa av effekten.

## Kontroller och sådant jag inte kunde kontrollera
- FDIC:s två listor stämmer helt: 579 banker sedan oktober 2000, samma dagar. Fyra dagar i J och åtta i M är omräknade med separat kod och stämmer.
- "Fulltext" i tabellerna betyder att jag läste de sidor som rör frågan i originalet, inte varje sida.
- Inte läst i original: Bernanke 1983, Miron och Rigol, Calomiris och Mason, Gilbert och Kochin, Clair och O'Driscoll, Grossman, IMF 2023, Gilchrist och Zakrajšek 2012, Benmelech med flera, Brunnermeier med flera.
- Om FDIC:s uppgifter om inlåning rättats i efterhand, och om certifikaträntorna 1997–2006 räknats om, är inte kontrollerat.
- `prov_J.csv`: andel olönsamma banker, snitt av fyra kvartal, 1984–2026. `prov_M.csv`: utestående företagscertifikat, förändring på ett år, 1969–2026. `datum` är kvartalets sista dag. Ingen av dem är jämförd med doserna.
- Adresser till alla lästa dokument finns i `RAW.csv`. `verktyg/` innehåller skript för varianter, effekttal, provserier och `RAW.csv`. Ingen uppgift kommer ur minnet.
