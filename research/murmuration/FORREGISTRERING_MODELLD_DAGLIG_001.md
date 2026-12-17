# Förregistrering MODELLD-DAGLIG-001: dagligt prislager ovanpå Modell D:s aktieexit

**Författare:** Claude, med reglerna valda av Patrik. **Datum:** 2026-12-17. Fryst före simuleringen.

**Det som setts i förväg** (redovisas eftersom det påverkar valen):
- Faserna från EXIT-001 och REENTRY-001.
- Rundresetabellen vid månadsslut: 11 av 29 rundresor var lönsamma.
- De största mellanrallyna före botten: vid månadsslut ≤ 19 % (1929–32) och ≤ 14 % efter 1956. På dagskurser 24 % (2000–02), 26 % (2007–09), 19 % (2022) och 43 % (1929–32).

**Hur gränserna valdes:** Patrik valde gränsen 25 % för rally efter att ha sett siffrorna ovan. Gränsen är alltså inte oberoende av datan, och testet kan inte bekräfta själva gränsvärdet. Det som kan prövas är regelpaketet som helhet: köpstopp, stop loss och återinträde.

## 1. Fråga
Blir aktiedelen bättre om Modell D:s månadsvisa aktieexit kompletteras med dagliga prisregler, jämfört med dagens regel där man står utanför tills fasen "Spricka" släpper?

## 2. Data
- **Faser:** `phases.csv` (Modell D, lib/model.js oförändrad). Fasen för datamånad k gäller i månad k+1, som i Modell D.
- **Marknad:** Ken French daglig Mkt-RF + RF (totalavkastning). **Alternativ när man är ute:** RF (statsskuldväxel, dagligen).
- **Period:** första handelsdagen 1956-02 till sista dagen i datan (2026-10-30).

## 3. Exekvering
En signal vid dagens stängning d verkställs vid stängningen dag d+1. Positionen är antingen 100 % aktier eller 100 % RF. Kostnaden är 0,1 % av kapitalet per byte.

## 4. Regler
**Bas B (dagens regel för aktiedelen):** ute när fasen för månaden är "Spricka", annars inne. Bytet signaleras den första handelsdagen i månaden. (Modell D:s rangordning av tillgångarna ingår inte, se begränsningar.)

**Variant V (dagligt lager).** Utanför Spricka gäller samma regel som B. Inne i en Spricka-period gäller:
1. **Exit** när perioden börjar, som i B. Exitnivån X är aktieindexet vid exitens stängning. Den lägsta nivån hittills, Lmin, startar på X.
2. **Medan man är ute** uppdateras Lmin dagligen. Signal om att gå in om något av följande gäller vid dagens stängning:
   - a) **Köpstopp vid falsklarm:** nivå ≥ X · 1,05.
   - b) **Björnmarknadsrally som bekräftar vändning:** nivå ≥ Lmin · 1,25.
   - c) **Under exit:** Lmin < X · 0,99 och nivån ≥ X · 0,99.
3. **Efter ett återinträde inne i perioden:** återinträdesnivån R noteras. Signal om att gå ut om nivån ≤ R · 0,95 (stop loss). Därefter blir den nya exitnivån X lika med nivån vid den nya exitens stängning, Lmin nollställs och punkt 2 gäller igen.
4. **När perioden tar slut** (fasen lämnar Spricka) är man inne och har inga stopp, som i B.

## 5. Mått, test och domregel
- **Per avslutad Spricka-period j:** Dⱼ = summan av dagliga log-avkastningar för V minus för B, från sista handelsdagen före periodens första verkställda månad till och med tredje handelsdagen i månaden efter att B gått in igen. Utanför perioderna är V och B identiska.
- **H7:** ΣDⱼ > 0.
- **Osäkerhet:** bootstrap över perioderna, 10 000 dragningar med återläggning, med seed 20261217. Ett 90 %-intervall för medelvärdet av Dⱼ.
- **Stöds:** ΣDⱼ > 0, 90 %-intervallets nedre gräns > 0, och V:s maximala fall för hela perioden är högst 3 procentenheter sämre än B:s.
- **Stöds ej:** ΣDⱼ ≤ 0.
- **Oavgjort:** övriga fall.

## 6. Beskrivande (påverkar inte domen)
- Årlig avkastning, maximalt fall och antal byten för V, B och köp-och-behåll.
- Samma regelpaket med rallygränsen 15 % och 20 %.
- Samma regelpaket, kontrollerat bara vid månadsslut.
- Tabell per period med Dⱼ och vilken regel (a, b, c eller stop loss) som utlöstes.
- Läget i den pågående perioden (sedan datamånad 2025-04): vad V hade gjort och hur positionen står nu.

## 7. Begränsningar
- Testet gäller bara aktiedelen. Med RF som alternativ blir B för pessimistisk jämfört med Modell D, som ofta ligger i obligationer, kredit eller guld med hävstång när den är ute ur aktier. Modell D går dessutom inte alltid in i aktier när fasen släpper, eftersom aktierna måste rankas bland de två bästa tillgångarna.
- Ungefär 29 perioder, med överlapp mot tidigare tester.
- Gränsen 25 % är vald efter att datan setts (se ovan).
- Ingen ändring av Modell D, och de låsta besluten i `data/decisions.json` påverkas inte.

## Tillägg A (2026-12-17, före körning på riktiga faser)
Röktestet med slumpade faser (vart sjätte månadsblock med sannolikheten 0,3) gav H7 = "STÖDS" (ΣD = +1,15, KI 90 % [+0,001; +0,080]). Prislagret lönar sig alltså även när exitsignalen är meningslös, eftersom det framför allt tar tillbaka kostnaden för onödiga exits. Ett stöd för H7 visar därför bara att lagret begränsar skadan av Modell D:s exits, inte att exit plus lager har ett värde.

Därför läggs en andra hypotes till. Den bedöms separat och utan justering för multipla test, eftersom de två hypoteserna besvarar olika frågor:
- **H8 (värde jämfört med att bara äga aktier):** V:s maximala fall är minst 5 procentenheter bättre än köp-och-behållas, **och** V:s årliga avkastning är högst 0,5 procentenheter lägre än köp-och-behållas. Stöds om båda villkoren gäller, stöds ej om V:s maximala fall inte är bättre än köp-och-behållas, och är oavgjort annars.
- Samma två jämförelser redovisas för slumpfaserna i röktestet som referens (se ovan).
