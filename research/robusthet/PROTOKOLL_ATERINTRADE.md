# Förregistrerat test: strängare återinträde i aktier (låst 2026-11-29, före körning)

**Ärlighetsnotis:** Testet är retrospektivt. Problemet (återinträde 2002 och 2008) har setts i 1973–2026, och åren 1957–1972 har setts på årsnivå i det förra robusthetstestet. Inga gränser väljs efter resultatet. Produktionen (lib/model.js) ändras inte.

## Varianter (frysta)
- **Bas:** Modell D oförändrad.
- **V1 – huvud, prisbekräftat återinträde:** När en spricka har läkt (fas lämnar Spricka) förblir aktier flaggade tills S&P har stängt en månad på eller över sitt 10-månaders medelvärde. Därefter gäller vanliga regler. 10 månader är den vedertagna standardlängden (Faber 2007) och har inte valts genom optimering.
- **V2 – kontroll, strängare läkning:** Läkning kräver att Baa−10y faller 0,75 från toppen i stället för 0,5.
- **V3 – kontroll, värderingskanal (Riskwatch-lik):** Aktier flaggas också när CAPE ligger på modellens egen gräns (≥ 80:e percentilen av 30 år) samtidigt som S&P är minst 5 % under sin 12-månaders topp och under sitt 10-månaders medelvärde. Detta gäller alltid, inte bara efter läkning.

Prisserien är ett totalavkastningsindex byggt av månadsavkastningarna (före 1973: Shillers månadsmedel). Signalen för månad m använder data till och med slutet av månad m−1.

## Mätningar
1. 1973-02–2026-10: årsavkastning, maxnedgång, maxnedgång 2000–2003 och 2007–2009, tid i aktier.
2. 1957-07–1972-12: samma mått.
3. Knivseggen: V1 och bas med läkning 0,375 och med stack 4.
4. Parametertålighet för V1: medelvärde över 8 och 12 månader.
5. 300 slumpade kombinationer av basens gränser (±25 %, seed 7), med och utan V1 på samma dragningar.

## Beslutskriterier för V1 (alla måste uppfyllas för att föreslå V1 till produktion)
a. Maxnedgång 1973–2026 är inte sämre än basens.
b. Årsavkastningen 1973–2026 sjunker högst 0,5 procentenheter.
c. 1957–1972: årsavkastningen sjunker högst 0,5 procentenheter och maxnedgången blir högst 2 procentenheter sämre.
d. Knivseggen: med läkning 0,375 och stack 4 blir maxnedgången bättre än basens med samma inställning.
e. Bland de 300 dragningarna förbättras eller bevaras maxnedgången i minst 75 %, och 5 %-percentilen av maxnedgången blir bättre.
f. Med 8 och 12 månader uppfylls a och b också.

V2 och V3 är kontroller och kan inte föreslås till produktion utifrån detta test.

## Tillägg 2026-11-29: kortare medelvärden (utforskande, efter huvudresultatet)
Längderna 2–9 månader testas efter att V1 (10 månader) och 8/12 har setts. Testet är därför utforskande: det visar hur känslig regeln är för längden, och resultatet får inte användas för att välja den längd som gav bäst historiskt utfall. Samma mått som ovan, plus antal byten in i/ut ur aktier; 100 slumpade kombinationer per längd (seed 7).
