# Förregistrering MURMURATION-002: skörhet (ξₙ) × utlösare (kreditspread)

**Författare:** Claude (QUORUM). **Datum:** 2026-12-16. Fryst innan spreaddata hämtats. sha256 anges i commit-meddelandet och i README.

## 1. Framåtblickande skäl
MURMURATION-001 visade att hög residual korrelationslängd ξₙ fanns före alla fall sedan 1966 men inte var selektiv: precisionen vid percentil ≥ 0,90 var lika med basfrekvensen. Hypotesen är nu att ξₙ beskriver flockens *mottaglighet* och att en störning behövs för att vändningen ska ske. Därför bör en utlösare få högre precision när flocken är mottaglig. Frågan är alltså om ξₙ förbättrar utlösaren, inte om ξₙ fungerar ensam.

## 2. Data (låst)
- **ξₙ och utfall:** exakt som MURMURATION-001. Signalserien `signals.csv` och samma Ken French-filer (sha256 i `data_sha256.txt`) används, utan omräkning.
- **Utlösare:** FRED `BAA` och `AAA` (Moody's, månadsmedel, procent). Spread = BAA − AAA.
- Detta är en **ersättare** för spreaddjupet i T28, vars exakta definition inte finns i repot. Resultatet gäller den här ersättaren, inte T28.
- **Publiceringsfördröjning:** vid månadsslut t används spreaden för månad t−1. Månadsmedlet för t är inte känt vid t:s sista handelsdag.

## 3. Mått
- **Utlösare S(t):** spread(t−1) − spread(t−4), alltså vidgning över tre månader. Den omvandlas till en expanderande percentil p_S med samma metod som i 001: andelen av alla tidigare värden som är ≤ värdet, minst 60 tidigare värden. Historiken för percentilen räknas från 1919.
- **Skörhet:** p_ξ = expanderande percentil för ξₙ ur 001.
- **Kombinerat larm K(t):** p_ξ ≥ 0,80 och p_S ≥ 0,80.
- **Kombinerad poäng Z(t):** p_ξ · p_S.

Tröskeln 0,80 valdes före spreaddata men *efter* att tabellen i 001 setts, där ξₙ ≥ P80 hade något högre precision än ≥ P90. Det redovisas som en känd påverkan. P90 för båda bedömdes i förväg ge för få larmmånader.

## 4. Utfall och utvärderingsmängd
Identiskt med 001: fall ≥ 20 % med start inom (t, t+6 mån]. Månader i en pågående episod (från topp till botten) och månader med drawdown ≤ −10 % är uteslutna. Månader där p_ξ eller p_S saknas är också uteslutna.

## 5. Testfamilj (Holm, α = 0,05)
- **H3 (precision):** Δprec = precision(K) − precision(S-larm). S-larm betyder p_S ≥ 0,80 och precision = andelen larmmånader med händelse. H3 säger att Δprec > 0.
- **H4 (rangordning):** ΔAUC = AUC(Z) − AUC(p_S). H4 säger att ΔAUC > 0.

**p-värde:** placebo med cirkulär förskjutning av **endast ξ-serien**. Sambandet mellan utlösare och utfall behålls, så testet mäter just vad ξₙ tillför. Förskjutningar 24 … L−24 månader. p = andelen förskjutningar med statistika ≥ den observerade. Ensidigt test.

## 6. Domregel (per hypotes)
- **Stöds:** Holm-justerat p < 0,05 och statistikan > 0 i båda halvorna, delade vid medianmånaden. För H3 krävs dessutom minst 20 larmmånader för K.
- **Stöds ej:** statistikan ≤ 0 för hela perioden.
- **Oavgjort:** övriga fall.

## 7. Beskrivande (påverkar inte domen)
- Precision och antal larm för K, S-larm, ξ-larm och basfrekvensen. Antal av 20 %-episoderna med minst ett K-larm under de 6 månaderna före toppen.
- Samma beräkningar med Δξₙ i stället för ξₙ (H2-måttet i 001).
- Regel A: 50 % aktier nästa månad vid K. Regel B: 0 % aktier vid K. Övrig andel ligger i RF, med 0,1 % kostnad per byte. Jämförs med köp-och-behåll och med samma regler på enbart S-larm.
- Läget vid senaste månad.

## 8. Begränsningar (i förväg)
- Episoderna överlappar och är få. Moody's-spreaden är ett månadsmedel och mäter bara kreditkvalitet bland företag med investment grade.
- Ersättaren är inte T28.
- Ingen produktionsändring görs.
