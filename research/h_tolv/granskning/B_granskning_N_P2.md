# Granskning av N (bedrägeri) och P+2 (institutioner, axlarna P2 och P2N)

Granskat 2026-12-24. Jag har läst huvudkällorna själv, byggt om doserna i en kopia och räknat om alla tal. Inget i källagentens mapp är ändrat. Inget samband med BNP, recessioner, kriser, kurser eller andra tillstånd är räknat.

## Domar

| Axel | Dom | Kort skäl |
|---|---|---|
| N | **FALLER** | Dosen räknar bolag som SEC bekräftade först år senare. På `fran`-dagen hade SEC avgjort 3–5 procent av målen. Talet per bolag bygger dessutom på en enda händelse. |
| P2 (förbättring) | **HÅLLER** som SAKNAS | Författarna säger själva att de inte kan uttala sig om små förbättringar. Jag hittade inget bättre tal. |
| P2N (försämring) | **FALLER**, bör bli SAKNAS | Studien stöder inget tal för första året, indexomräkningen håller inte, och 2025 års fall gäller en del av demokratin som studien inte mäter. |

Följd: N och P+2 förblir UNKNOWN. Doserna för P2 och P2N kan visas som beskrivning, utan effekt.

## P2N: vad studien visar och inte visar

Källa: Boese-Schlosser, Desbordes, Eberhardt och Larch, utkast 16 juni 2026, USA:s 50 delstater 2000–2023.

**Det visar den.** BNP per invånare i delstater med nedgång, tabell 1, s. 28:

| | Grundmodell | Pandemiåren borträknade |
|---|---|---|
| 7 år av nedgång | −0,14 till −0,66 %. 2 av 6 varianter säkerställda, bara på tioprocentsnivån | −0,33 till −0,91 %. 3 av 6 säkerställda, två av dem på femprocentsnivån |
| 11 år av nedgång | −0,59 till −1,20 %. Alla 6 säkerställda på minst femprocentsnivån | −0,62 till −1,15 %. Alla 6 säkerställda på minst femprocentsnivån |

- Alla dessa varianter klarar studiens eget giltighetstest (Alpha-testet).
- Gruppen är 33, 22 eller 18 delstater, beroende på hur nedgång definieras. Med den breda definitionen är effekten säkerställd bara "for a few states with the longest treatment length" (s. 30).
- Företagens forskning och patent faller tydligare än BNP vid 7 år. Fattigdomen ökar i alla varianter men är oftast inte säkerställd i grundmodellen.

**Det visar den inte:**
- Någon förlust under de första åren.
- Vad som händer när hela landet förändras. Metoden jämför delstater med varandra, så gemensamma effekter syns inte. Den verkliga effekten kan vara både större och mindre.
- En effekt per indexsteg. Behandlingen är ja eller nej.
- Något om yttrandefrihet eller oberoende medier.

## P2N: svar på frågorna
- **Är GROV försvarbart?** Nej. GROV kräver att storleksordningen går att försvara. Här är även tecknet öppet det första året.
- **Är 10,8 för långt utanför?** I storlek ligger det vid ytterkanten: tre standardavvikelser för världens länder, nästan sex för USA, störst sedan 1968. Delstaterna hade 15 av 1 150 år med lika stora fall räknat i standardavvikelser. Avgörande är att fallet gäller en annan del av demokratin, se fynd 2.

## P2N: fynd i allvarsordning

### Fällande
1. **Studiens egna punkter för 1–3 år går åt andra hållet.** Agenten antar att effekten växer jämnt från noll. Figur 3a, s. 31, visar:

   | År i nedgång | Linjer över noll | Spann, procent |
   |---|---|---|
   | 1 | 2 av 2 | +0,12 till +0,39 |
   | 2 | 2 av 2 | +0,08 till +0,50 |
   | 3 | 5 av 6 | −0,19 till +0,92 |
   | 7 | 0 av 6 | −0,89 till −0,28 |

   Inget av värdena för 1–3 år är säkerställt, och de gäller få delstater. De visar alltså inte att nedgång är bra. De visar att källan inte stöder något tal på fyra kvartal. Rapporten skriver bara "ingen säker effekt". Slutorden säger att skadan kommer "both immediately and in the long term" (s. 39), men figuren stöder inte det första ledet. *Kontroll:* avläst ur pdf-filens vektorgrafik (`figlasning_p2n.py`).
2. **2025 års fall gäller något studien inte mäter.**
   - 87 procent av fallet kommer från delindexet för yttrandefrihet och alternativa informationskällor (0,904 till 0,729). Fria och rättvisa val stod stilla (0,900 till 0,902).
   - Delstatsindexet mäter valregler. Bilaga A säger att yttrandefrihet och oberoende medier är "absent in the SDI".
   - Samma författares länderstudie finner säker effekt bara av fallande valkvalitet, "unlike the effects of weakened freedom of expression, association, or constraints on the executive" (s. 28).
   - V-Dems egen rapport och utgivningsnot för version 16 säger samma sak: valdelen är i stort sett oförändrad i USA 2025 (sökutdrag).
   - *Kontroll:* V-Dem version 16, delat upp med kodbokens formel. Formeln avviker högst 0,013 från det utgivna indexet, 0,008 för 2025.
3. **Omräkningen mellan indexen håller inte.** Fotnot 8, s. 8: "magnitudes of an entry in the Grumbach index should not be compared to the V-Dem polyarchy index". Mina prov bekräftar varningen (`p2n_omrakning.py`):
   - Årsändringarna i delstatssnittet och V-Dems USA-värde samvarierar inte (−0,04, 2001–2023).
   - Från 2002 till 2023 föll delstatssnittet 0,057 medan V-Dem steg 0,028.
   - Agenten använder spridningen i alla världens länder (0,036). USA:s egen är 0,019. Då fördubblas talet till 0,068.
   - Kommer effekten genast i stället för jämnt blir talet 0,18, med USA:s spridning 0,34. Rimliga val ger alltså 0 till 0,34. Det är långt mer än faktor två och går inte att rätta.

### Viktigt
4. **Den övre gränsen 0,08 bygger på en sammanfattning som texten motsäger.** Länderstudiens sammanfattning talar om "an almost immediate decline" på cirka 1,5 procent. Texten säger "in the first few years after regime collapse there is no statistically significant effect" (s. 20, upprepat s. 27). De 1,6 procenten är ett snitt över många år och den starkaste av fem varianter. USA ligger i kontrollgruppen.
5. **BNP-resultatet klarar inte testet när man tar hänsyn till partimakt.** Med kontroll för långvarigt republikanskt styre skriver författarna att BNP per invånare "never pass the Alpha test" (s. 39). Punkttalen blir då positiva i 35 av 36 fall, −0,04 till +1,07 (tabell E-1, s. xxiv). Övriga resultat upprepas enligt författarna, utom nyttopatent. Sammanfattningen säger ändå att resultaten är "robust". Rapporten nämner inte detta.
6. **Samma förbehåll behandlas olika.** P2 får SAKNAS för att studierna bygger på ja eller nej och inte säger något om små steg. Det gäller lika mycket P2N.
7. **Slutsatsen om BNP är ny.** Samma författares version från november 2025 fann ingen genomgående inkomsteffekt och kallade sambandet känsligt för modellval (sökutdrag). Agenten redovisar det, men det påverkar inte etiketten.
8. **Provet går inte att använda.** Freedom Houses serie är en nivå, dosen är en förändring. Gör man om serien till förändring blir det 19 år, alltså EJ PRÖVBAR. 2025 saknas.

### Mindre
9. **De små doserna är inte stabila.** Version 15, avläst ur studiens figur 1a, ger dos 2019 (1,1) men inte 2018. Version 16 ger tvärtom. Största skillnad i en årsändring är 1,1 hundradelar. Osäkerhetsbanden före och efter skiljer sig åt bara 2025.
10. **Expertindex är omdiskuterade.** Little och Meng (2024) finner lite stöd för global nedgång i objektiva mått och pekar på möjlig bias. Knutsen m.fl. svarar att bias knappast förklarar nedgången. Pew redovisar 2026 att flera mått på USA:s demokrati föll 2025. Allt är sökutdrag.

### Kontrollerat och rätt
Hashvärden (56), ombyggd dosfil byte för byte lika, tabell 1, räkningen till 0,035, standardavvikelserna 0,049 och 0,036, utgivning av version 16 i mars 2026, avdragets kanal.

## P2: SAKNAS är rätt
- Citatet stämmer: "we cannot speak to the effect of marginal improvements in political institutions" (Drilling Down, s. 32).
- Samma studie, s. 23, skriver att skattningar för 0–5 år i regim "are likely biased". Effekten blir säker först efter omkring 17 år där, och tidigast år 8 i systerstudien (figur F-1, kontrollerad).
- Barro (NBER 5698) finner att mer demokrati i redan fria länder ger något lägre tillväxt. Även tecknet är alltså oklart.
- Acemoglu m.fl. har enligt agentens minne ett tal för första året. Det gäller i så fall full demokratisering. Jag hittade inte heller talet i någon läsbar källa.

## N: svar på frågorna

**Är 0,34 procent källans tal för första året?** Ja. Tabell 2, s. 6: "First-year drop in GDP", −0,34 procent, spann 0,20–0,48.

**Hur mycket är antagande?** Nästan allt utom modellens omräkning:
- Skandalerna antas stå för 50 procent av börsfallet 19 mars–24 juni 2002 och 75 procent därefter.
- Börsen antas ligga kvar på nivån 19 juli, utan motåtgärder från Fed eller staten.
- Med kursen elva dagar senare får författarna själva 0,27 (tabell 4).
- De kallar det "a ballpark estimate" och skriver att effekten vänder om börsen vänder.
- Själva räkningen är rätt: 16,9 procent × 0,02 enligt Feds modell.

**Är 20,15 bolag rimligt?** Nej, se fynd 2.

**Är nollan och slutåret valda utan att se på utfallet?** Inget tyder på annat. Gränsen är en standardformel med samma värden alla år. Slutåret följer av listans fullständighet, och 2012 och 2013 hade ändå gett noll. Men nollan är delvis mekanisk, se fynd 5.

**Ska N ha rang 1987–2012?** Nej.

## N: fynd i allvarsordning

### Fällande
1. **Dosen använder uppgifter som inte fanns.** Den räknar bolag vars felredovisning SEC senare bekräftade. För avslöjandeåren 2000, 2001, 2002 och 2004 finns datum för 168 mål:

   | | Avgjorda på `fran`-dagen | Avgjorda när perioden tog slut |
   |---|---|---|
   | Huvudmålets datum | 5 (3 %) | 23 (14 %) |
   | Tidigaste beslut med samma namn | 9 (5 %) | 30 (18 %) |

   - Flyttas datumet till SEC:s beslut kommer dosen för sent, i mitten 2,4 år efter `fran`.
   - **Min tolkning:** kontraktet tillåter serier som räknats i efterhand. Kreditpremien och CMDI är sådana, men de bygger på priser som fanns då. Här fanns inte själva uppgiften. Det är vad regel A2 kallar fällande.
   - **Åt andra hållet:** agenten kunde pröva 93 av 157 fall där felredovisningen slutade 2004–2010. Ungefär 80 procent av dem hade rättat sina bokslut offentligt före `fran`. Misstanken fanns alltså ofta. Men vilka rättelser SEC skulle bekräfta gick inte att veta, och därför inte heller dosen.
   - *Kontroll:* `n_kontroll.py`, `n_kand.py` och agentens `kontroll_N.py`.

### Viktigt
2. **Talet per bolag har inget stöd.** Det räcker enligt mig för SAKNAS även om fynd 1 tolkas mildare.
   - Det vilar på en enda händelse. Källan mäter ett börsfall, inte antal bolag.
   - Valet av nämnare avgör: 0,020 med bara 2002, 0,008 med summan av båda åren, 0,022 med händelselistans månader.
   - Källan säger att Enron ensamt "had a limited effect on the stock market". Ändå ger dosen sin största effekt (−0,39) från 1 januari 2002, före börsfallet som källan räknar på.
   - Av källans egna skandalbolag finns Enron, WorldCom, Xerox, Adelphia, Qwest och Bristol-Myers i listan. Tyco, Global Crossing och Kmart hittade jag inte.
   - 1994 ger 0,27 procentenheter utan stöd i någon studie, vilket agenten själv skriver.
3. **Dosen följer börsen.** Kedia och Philippon (NBER 11573): "periods of high stock market valuations are systematically followed by large increases in reported frauds". Avslöjanden och nedgångar kan alltså ha samma orsak.
4. **Provet går inte att använda.** Tio årsvärden ger EJ PRÖVBAR. Det bygger delvis på samma SEC-mål, och agenten hade sett det i förväg, vilket rapporten redovisar.
5. **Nollan efter 2004 är delvis mekanisk.** Det normala antalet steg från 15 till 33 efter vågen. År 2006 hade 34 fall och får noll, 1994 hade 31 och får 15,6.

### Mindre
6. Ett tal saknas i tabellen: bolag som rättade sina bokslut 2000 och 2001 förlorade 250 000–600 000 jobb 2000–2002 (Kedia och Philippon, sökutdrag). Det är grovt räknat 0,2–0,5 procent av alla jobb (jag räknade med 132 miljoner jobb, ett tal ur minnet). Allt berodde inte på bedrägerierna, och det ger inget tal per bolag.
7. Antalet är inte ställt mot antalet börsbolag. Jag har inte prövat hur mycket det betyder.

## Dubbelräkning: tre saker att rätta i motorn eller tabellen
- **Summa eller störst.** Agenten föreslår `max(|D|, |E|, |F|)` för P2N. Motorn summerar: med påhittade doser blir avdraget 0,48 i stället för 0,20. Summan är rätt enligt regel D, eftersom alla tre redan räknas fullt.
- **`avdrag = C;G` kraschar** så länge G saknar tal (ValueError). Skriv bara `C`.
- **N mot C och G är rätt valt.** Får G-FIN rang ska även den dras av, eftersom källans effekt delvis går genom investeringar.

## En sak i beslutsreglerna
Regel A3 ger rang åt axlar som är EJ PRÖVBAR. N och P2N skulle alltså få rang just för att de inte går att pröva. Förslag: GROV tillsammans med EJ PRÖVBAR ger ingen rang. Det är en regeländring efter att underlaget är läst och ska i så fall stå i förregistreringen med skäl.

## Mina egna förslag

| Axel | Median och spann | Skäl |
|---|---|---|
| N | Tomt, UNKNOWN. Krävs ett tal: 0,34 (0,10–0,71) för vågen 2002 som helhet, fyra kvartal från studiens publicering i juli 2002, aldrig per bolag | En händelse, inte ett löpande mått. Spannet är agentens egna gränser före divisionen med 20,15 |
| P2 | Tomt, UNKNOWN | Inget försvarbart tal, tecknet oklart |
| P2N | Tomt, UNKNOWN. Krävs ett tal: 0 (0–0,08) per hundradel | Källan stöder inget tal på fyra kvartal |

## Vad jag inte kunde kontrollera
- Novemberversionen (CEPR DP 20874), V-Dems rapport 2026, Little och Meng, Knutsen m.fl. och Pew i original. Bara sökutdrag.
- V-Dems exakta utgivningsdagar före 2020, och äldre versioner än 15.
- SEC-datum före oktober 1999. Därför går 1993 och 1994 inte att pröva mot då kända uppgifter.
- Källans skandalbolag söktes på bolagsnummer ur minnet och på namn. De som saknas kan ligga under andra nummer.
- Studiens första publiceringsdag. Filnamnet säger 22 juli 2002, texten är uppdaterad 30 augusti.

## Avvikelse
En av mina utskrifter visade vilka år Freedom Houses serie ändras (2015, 2016, 2018) bredvid åren då P2N är över noll. Inget samband räknades, men det var en titt på provet som jag inte skulle ha gjort. Provet är inte längre blint från min sida.

## Källor
- Delstatsstudien: https://raw.githubusercontent.com/lezme/markuseberhardt/gh-pages/backsliding.pdf
- Drilling Down: https://raw.githubusercontent.com/lezme/markuseberhardt/gh-pages/drilling_down.pdf
- Länderstudien och systerstudien: `N_P2/raw/eberhardt_democracy_in_decline.pdf`, `N_P2/raw/eberhardt_democracy_over_night.pdf`
- Novemberversionen: https://cepr.org/publications/dp20874
- V-Dem 2026: https://www.v-dem.net/documents/75/V-Dem_Institute_Democracy_Report_2026_lowres.pdf och https://www.v-dem.net/release-statement-for-v16-of-the-v-dem-dataset/
- Pew 2026: https://www.pewresearch.org/short-reads/2026/04/15/multiple-indicators-show-a-decline-in-the-health-of-americas-democracy-in-2025/
- Brookings 2002: https://www.brookings.edu/wp-content/uploads/2016/06/20020722Graham.pdf
- Kedia och Philippon: https://www.nber.org/papers/w11573
- Barro: https://www.nber.org/papers/w5698
