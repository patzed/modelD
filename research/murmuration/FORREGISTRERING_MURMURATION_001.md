# Förregistrering MURMURATION-001: residual korrelationslängd som förvarning om börsfall

**Författare:** Claude (QUORUM, metodkritik/konkurrerande hypoteser)
**Datum:** 2026-12-16
**Status:** fryst innan data har hämtats. sha256 för filen anges i commit-meddelandet och i README i samma mapp.

## 1. Framåtblickande skäl (skrivet före körningen)

Stareflockar (murmurations) vänder som en enhet utan ledare. Cavagna m.fl. (2010, PNAS, "Scale-free correlations in starling flocks") visade att det inte är flockens *medelriktning* som bär informationen. Det är de **sammankopplade fluktuationerna kring medelriktningen**: när man drar bort flockens gemensamma hastighet är individernas avvikelser ändå korrelerade över långa avstånd. Korrelationslängden ξ, mätt som det avstånd där den sammankopplade korrelationen byter tecken, växer med flockens storlek. Det är signaturen för ett system nära ett kritiskt läge, där en lokal störning kan föras vidare genom hela flocken. Ballerini m.fl. (2008, PNAS) visade att interaktionen är topologisk (cirka 6–7 närmaste grannar), inte metrisk.

Etablerade finansmått, som absorptionskvoten (Kritzman m.fl. 2011) och den genomsnittliga korrelationen, mäter marknadsmoden, alltså flockens medelriktning. När de stiger har flocken redan börjat svänga, och därför fångar de ofta brottet i efterhand.

**Hypotes:** före stora fall stiger korrelationslängden i branschernas *residualer*, efter att marknadsmoden dragits bort. Avvikelser i en bransch förs då vidare längre ut i branschnätverket, innan den gemensamma korrelationen hinner stiga. Det utmanar synen att diversifiering mellan branscher bara bryts ner när krisen redan pågår: om hypotesen stämmer bryts den lokala oberoendet ner först, och det syns.

Ett negativt utfall är också informativt. Då bär marknadsmoden själv hela förvarningen, eller så finns ingen.

## 2. Data (låst)

- **Branscher:** Kenneth French, *49 Industry Portfolios (daily)*, värdeviktade, procentuell dagsavkastning. Värden −99,99 eller −999 tolkas som saknade. En bransch ingår i ett fönster bara om den har fullständiga data i hela fönstret.
- **Marknad:** Kenneth French, *Fama/French 3 Factors (daily)*. Marknadens totalavkastning är Mkt-RF + RF. Den används bara för utfallen och för den beskrivande ekonomiska analysen.
- Ingen trimning, ingen winsorisering och ingen valutajustering.
- **Reserv:** om Ken Frenchs webbplats inte går att nå körs **ingenting** på någon ersättningsdatakälla under detta förregistreringsnummer. En ersättning kräver en ny förregistrering.

## 3. Mått (beräknas vid varje månadsslut t, bara med data t.o.m. t)

Fönster: residualfönster R = de senaste 126 handelsdagarna t.o.m. t. Topologifönster T = de 756 handelsdagarna närmast *före* R, så att de inte överlappar.

1. **Topologi (vilka som är grannar):** korrelationen ρᵀᵢⱼ mellan rå dagsavkastningar i T. För varje bransch i rangordnas övriga branscher j efter ρᵀᵢⱼ, fallande. k = 1 är närmaste granne.
2. **Residualer:** i fönster R dras varje dags likaviktade tvärsnittsmedel för de ingående branscherna från varje branschs avkastning. Det motsvarar flockens medelhastighet. ρᴿᵢⱼ är korrelationen mellan residualerna.
3. **Sammankopplad korrelation per grannrang:** C(k) = medelvärdet över i av ρᴿ(i, j_k(i)), för k = 1 … N−1.
4. **Korrelationslängd:** k* är den första rang där C(k) ≤ 0. ξ = (k*−1) + C(k*−1)/(C(k*−1) − C(k*)). Om C(1) ≤ 0 sätts ξ = 0, och om C(k) aldrig blir ≤ 0 sätts ξ = N−1.
5. **Normering:** ξₙ = ξ / (N−1), eftersom antalet branscher N varierar över tid.
6. **Kontroll (inte i testfamiljen):** absorptionskvoten AR = λ₁ / Σλ för korrelationsmatrisen av råavkastningar i R.

Signalerna omvandlas till **expanderande percentiler**: andelen av alla tidigare månadsvärden (t.o.m. t) som är ≤ värdet vid t. Det krävs minst 60 tidigare värden.

## 4. Utfall

- **Fallepisoder:** marknadens dagliga totalavkastningsindex. En episod är ett fall på minst 20 % från toppnoteringen till efterföljande botten innan en ny toppnotering nås. Toppdagen är episodens **startdag**.
- **Händelse vid månad t:** 1 om någon episod har sin startdag i intervallet (t, t + 6 kalendermånader]. Annars 0.
- **Utvärderingsmängd:** månadsslut som inte ligger i någon episods fas från topp till botten, och där marknaden vid t inte står ≥ 10 % under sin dittillsvarande toppnotering. Därmed räknas inga månader då fallet redan pågår. Det rättar den svaghet som noterades i T28, där 72 av 104 larm kom efter −15 %.

## 5. Testfamilj (Holm över två hypoteser, α = 0,05)

- **H1:** percentilen för ξₙ (nivå) ger AUC > 0,5 för händelsen.
- **H2:** percentilen för Δξₙ, förändringen över 3 månader (ξₙ(t) − ξₙ(t−3)), ger AUC > 0,5.

**p-värde:** placebo med cirkulär förskjutning. Signalserien förskjuts cirkulärt mot utfallsserien med alla förskjutningar s där 24 ≤ s ≤ L−24 månader (L = seriens längd i utvärderingsmängden). p = andelen förskjutningar med AUC ≥ den observerade. Ensidigt test.

## 6. Domregel (per hypotes)

- **Stöds:** Holm-justerat p < 0,05 **och** AUC > 0,5 som punktskattning i båda halvorna av utvärderingsperioden (delade vid kalendermånadens median).
- **Stöds ej:** AUC ≤ 0,52 för hela perioden.
- **Oavgjort:** övriga fall.

## 7. Endast beskrivande (påverkar inte domen)

- Absorptionskvotens AUC (kontroll) och rangkorrelationen mellan ξₙ och AR.
- AUC för händelsefönster på 3 och 12 månader samt för episoder ≥ 15 %.
- Ledtid: för varje episod percentilen för ξₙ vid månadsslutet före startdagen.
- Enkel regel: 50 % aktier nästa månad om percentilen för ξₙ ≥ 0,90, annars 100 %. Resten placeras i RF. Signal vid månadsslut, avkastning nästa månad, 0,1 % kostnad per byte. Jämförs med köp-och-behåll: CAGR och maxDD.
- Kontroll av analogin: medelvärdet av ξₙ över tid. Cavagna fann ξ ungefär proportionell mot flockens storlek.

## 8. Kända begränsningar (skrivna i förväg)

- USA:s historik har bara omkring 15–25 episoder ≥ 20 %, och de är inte oberoende av varandra.
- Den amerikanska historiken är delvis förbrukad i QUORUM:s tidigare arbete, men detta mått har inte testats där tidigare.
- Branschindelningen (49) är grov jämfört med en flock. "Avstånd" här är ett korrelationsavstånd, inte rumsligt.
- Urvalet av fönsterlängder (126/756) har gjorts en gång, utan att se data, och testas inte i varianter under detta nummer. Varianter vore vinnarens förbannelse.
- Ingen produktionsändring görs i någon modell oavsett utfall.
