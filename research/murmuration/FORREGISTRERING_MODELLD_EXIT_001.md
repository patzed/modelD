# Förregistrering MODELLD-EXIT-001: kommer Modell D:s aktieexit för sent, och hjälper en utlösare från aktiemarknaden?

**Författare:** Claude (QUORUM). **Datum:** 2026-12-16. Fryst innan Modell D:s fas- och villkorsserier har räknats fram för 1955–2026. Jag har sett Modell D:s nuvarande läge (fas "Spricka" sedan hösten 2026), signalserien för ξ från MURMURATION-001 och resultatet från 002.

## 1. Skäl
Modell D flaggar aktier när övervärderingsstacken är ≥ 3 *och* kreditsprickan slår till (Baa−10y ≥ 0,4 pp över 24-månadersminimum). MURMURATION-002 fann att kreditspreadar vidgades före toppen inför bara 5 av 15 fall ≥ 20 %. Om det gäller även Baa−10y kommer aktieexiten oftast efter toppen. ξₙ visade sig vara mer selektiv mot aktiefall än spreaden, och dess förändring Δξₙ var det robusta fyndet (H2 i 001). Hypotesen är att en utlösare från aktieflocken själv larmar tidigare än kreditsprickan, utan att ge sämre precision.

## 2. Data (låst)
- **Modell D:s villkor:** `lib/model.js` i befintligt skick, med indata från FRED månadsserier GS10, TB3MS, BAA10YM och CPIAUCNS samt `data/cape.json`. Villkorsstacken s(k) tas ur `signal(add(k,1)).stack`. Faserna tas ur `phase`. Kreditsprickan c(k) beräknas med samma formel som `crack` i model.js.
- **ξ:** `signals.csv` från MURMURATION-001, utan omräkning.
- **Marknad och episoder:** Ken French daglig marknad (Mkt-RF + RF), med samma episoddefinition (≥ 20 %, topp till botten) som i 001.

## 3. Signaler (vid månadsslut k)
- **Bas X(k):** s(k) ≥ 3 och c(k).
- **Variant Xᴱ(k):** s(k) ≥ 3 och (c(k) eller E(k)), där E(k) betyder att percentilen för Δξₙ vid k är ≥ 0,80.
- **Beskrivande:** Modell D:s faktiska aktieflagga, fas(k) = "Spricka". Den inkluderar fasmaskinens tröghet.

## 4. Mått per episod
Episoder ≥ 20 % med topp från 1956-01 till 2026. För varje episod med topp P och botten T: larmmånaden a är den första månaden k i [P − 12 mån, T] där signalen gäller. Saknas larm sätts a = T.
**Undviket fall** U = 1 − nivå(T)/nivå(a), där nivå(a) är marknadsnivån vid månadsslut a. Ett tidigt larm före toppen betalar alltså den uteblivna uppgången, eftersom nivå(a) < nivå(P).

## 5. Hypotes, test och domregel
- **H5:** G = medelvärdet över episoderna av U(Xᴱ) − U(X) > 0.
- **Precisionsvillkor:** precision = andelen larmmånader 1956–2026 (utanför episodernas fas från topp till botten) som följs av en episodstart inom 12 månader. Kravet är precision(Xᴱ) ≥ precision(X).
- **p-värde:** placebo med cirkulär förskjutning av endast E-serien (månadsserien 1956–2026), förskjutningar 24 … L−24. p = andelen förskjutningar med G ≥ observerat G. Ensidigt test.
- **Stöds:** p < 0,05 och precisionsvillkoret uppfyllt.
- **Stöds ej:** G ≤ 0.
- **Oavgjort:** övriga fall.

## 6. Beskrivande (påverkar inte domen)
- Per episod: larmmånad och avstånd till toppen i månader för X, Xᴱ och den faktiska fasen "Spricka", samt U för var och en.
- Andel episoder där X inte larmar alls inom fönstret.
- Antal larmmånader för respektive signal.
- För 1973–2026: Modell D:s faktiska aktieexponering (w_EQ · lev ur backtest.json) vid toppen och vid botten.
- Läget nu: s, c, E och fas.

## 7. Begränsningar (i förväg)
Testet gäller signalens tidpunkt, inte Modell D:s portföljavkastning. Vad som ersätter aktierna avgör den egentliga nyttan, och det kräver en fullständig simulering. Det finns ungefär 14 episoder, och de överlappar. ξ är utvärderat på samma historik i 001, och den historiken är delvis förbrukad. Ingen produktionsändring görs.
