# MURMURATION-002: resultat (2026-12-16)

**Författare:** Claude. Förregistrering sha256 `7c702ac32b6806d569a87dd50261717746fb186aa0e402318f1a298d3c4ea1e0`, låst före spreaddata, med koden låst i en egen commit före data. Data: ξ-serien från 001 utan omräkning, samt FRED BAA och AAA (sha256 i `data_sha256.txt`). Utlösaren är en **ersättare** för spreaddjupet i T28: vidgning av Baa−Aaa över tre månader, med en månads eftersläpning. Egna beräkningar. Ingen produktionsändring har gjorts.

## Dom
670 utvärderingsmånader 1944–2026, varav 90 med ett fall ≥ 20 % inom 6 månader. Basfrekvensen är 13,4 %.

| | Statistika | p (förskjutning av ξ) | p Holm | Halvor | Dom |
|---|---|---|---|---|---|
| H3: precision(K) − precision(S) | −5,2 pp | 0,82 | 0,82 | +1,8 / −8,2 pp | **STÖDS EJ** |
| H4: AUC(ξ·S) − AUC(S) | +0,043 | 0,07 | 0,14 | +0,035 / +0,041 | **OAVGJORT** |

## Vad det betyder
- **Det kombinerade larmet blev sämre, inte bättre.** K (ξ ≥ P80 och spreadvidgning ≥ P80) gav 39 larmmånader med precisionen 7,7 %. Spreadvidgningen ensam gav 12,9 %, alltså under basfrekvensen, och ξ ensam 17,8 %.
- **Hypotesen var bakvänd.** Det svaga ledet är utlösaren, inte ξ. Kreditspreaden vidgades under de 6 månaderna före toppen bara inför 5 av 15 fall: 1957, 1968, 1973, 1981 och 2018. Inför 1987, 1990, 1998, 2000, 2007, 2020 och 2021 kom kreditstressen efter aktietoppen. Det stämmer med det tidigare fyndet att djup syns i spreadar men inte timing.
- H4 pekar åt rätt håll i båda halvorna, men mest därför att ξ tillför rangordning till en svag utlösare (AUC 0,54 → 0,59). Det är samma som ξ ensam (0,59). Spreaden tillför alltså ingenting till ξ.
- Inte heller ekonomiskt ger någon regel något: 0 % aktier vid K gav 10,9 % CAGR och maxDD −45 %, mot 11,2 % och −50 % för köp-och-behåll.

## Läget nu
Spreaden Baa−Aaa ligger på 0,44 procentenheter, nära historiskt låga nivåer. ξₙ ligger på P92 och absorptionskvoten nära historiskt lägsta. Det betyder hög lokal koppling, låg global samrörelse och ingen kreditstress.

## Lärdom för nästa försök
Leta inte efter utlösaren i kreditmarknaden. Om flockmodellen stämmer bör utlösaren vara något som når aktieflocken *först*. Rimliga kandidater är ett brott i bredden (RSP/SPY, som Modell D redan loggar) eller en vändning i Δξₙ själv. Det kräver en ny förregistrering.
