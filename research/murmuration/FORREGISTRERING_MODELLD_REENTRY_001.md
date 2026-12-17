# Förregistrering MODELLD-REENTRY-001: kommer Modell D tillbaka in i aktier för sent, och hjälper "flocken lugnar sig"?

**Författare:** Claude (QUORUM). **Datum:** 2026-12-17. Fryst före analysen. Jag har tidigare sett: fasserien `phases.csv` (bara starten av "Spricka" per episod i EXIT-001, inte när faserna tar slut), signalserien från 001 och resultaten från 001, 002 och EXIT-001. Absorptionskvoten (AR) under Spricka-perioderna har jag inte tittat på.

## 1. Skäl
Modell D:s aktieflagga är aktiv i fasen "Spricka". Fasen slutar först när Baa−10y faller 0,2 pp från toppen *och* T-bill-räntan har sänkts ≥ 1 pp ("Läkning börjar"), eller när spreaden faller 0,5 pp ("Läkning bekräftad"). Kreditspreadar normaliseras ofta långt efter aktiebotten. Då kan återinträdet missa en stor del av återhämtningen.

Murmuration-tanken säger att panik syns som att hela flocken rör sig som en enhet (hög absorptionskvot). När den gemensamma rörelsen avtar och individerna börjar röra sig var för sig igen har trycket släppt, oftast innan spreadarna har läkt. Hypotesen är att AR:s fall från sin topp under perioden ger ett tidigare och lönsamt återinträde.

## 2. Data (låst)
- **Modell D:s faser:** `phases.csv` från EXIT-001 (lib/model.js oförändrad, FRED-data med sha256 i `data_sha256.txt`).
- **AR:** `p_AR` i `signals.csv` från 001 (expanderande percentil för absorptionskvoten, fönster på 126 dagar).
- **Marknad:** Ken French daglig Mkt-RF. Ett index för överavkastning, XL, byggs som produkten av (1 + Mkt-RF), med värdet vid månadsslut. Jämförelsen gäller alltså aktier mot T-bills.

## 3. Definitioner
- **Spricka-period:** en sammanhängande följd av månader med fas = "Spricka", med första månad s och sista månad f, från 1956 och framåt. Basåterinträdet är e₀ = f + 1, den första månaden då flaggan släpper. En period som fortfarande pågår vid seriens slut är utesluten.
- **Alternativ signal R₁(k), för k i perioden och k > s:** båda villkoren nedan ska gälla.
  1. Marknaden (totalavkastningsindex, vid månadsslut) har vid någon tidpunkt under perioden fram till k stått ≥ 10 % under sin dittillsvarande toppnotering. Kravet finns för att det ska ha funnits en panik att lugna sig från.
  2. p_AR(k) ≤ max(p_AR(s … k)) − 0,30.
- **Alternativt återinträde:** e₁ = den första månaden k där R₁(k) gäller, plus 1. Om R₁ aldrig gäller sätts e₁ = e₀. Annars gäller e₁ = min(e₁, e₀). Alternativet kan alltså bara göra återinträdet tidigare.
- Signaler vid månadsslut k verkställs från månad k+1, på samma sätt som Modell D:s egen fördröjning med en datamånad.

## 4. Hypotes, mått och domregel
- **Mått per period:** g = ln XL(e₀ − 1, månadsslut) − ln XL(e₁ − 1, månadsslut). Det är överavkastningen som det tidigare återinträdet fångar (eller förlorar) mellan e₁ och e₀. g = 0 om e₁ = e₀.
- **H6:** G = summan av g över alla perioder > 0. Summan används i stället för medelvärdet eftersom perioder utan skillnad bidrar med 0.
- **p-värde:** placebo med cirkulär förskjutning av p_AR-serien (månadsserien 1934–2026), förskjutningar 24 … L−24, där R₁ räknas om. p = andelen förskjutningar med G ≥ observerat G. Ensidigt test.
- **Stöds:** p < 0,05 **och** g > 0 i minst hälften av de perioder där e₁ ≠ e₀.
- **Stöds ej:** G ≤ 0.
- **Oavgjort:** övriga fall.

## 5. Beskrivande (påverkar inte domen)
- Per period: s, f, e₀, e₁, marknadens drawdown under perioden, och för de perioder som innehåller en episodbotten ≥ 20 %: antal månader från botten till e₀ och e₁ samt den uppgång från botten som missades fram till återinträdet.
- Hur många perioder som är falsklarm, alltså utan något fall ≥ 20 %.
- Läget nu: den pågående perioden, p_AR och dess max under perioden.

## 6. Begränsningar (i förväg)
- Testet gäller bara aktiedelen. Modell D återinträder i aktier bara om aktier rankas bland de två bästa. Det och tillgångarna som ersätter aktierna ingår inte.
- Antalet perioder är litet, troligen 10–20, och de överlappar med episoderna i tidigare test.
- AR och ξ kommer ur samma data som i 001. Tröskeln 0,30 och villkoret −10 % är satta utan test av varianter.
- Ingen produktionsändring görs.
