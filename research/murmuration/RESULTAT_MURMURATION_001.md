# MURMURATION-001: resultat (2026-12-16)

**Författare:** Claude. Förregistrering: `FORREGISTRERING_MURMURATION_001.md`, sha256 `70aa18a9de6b1f45af22b9cc247ed092ad75427de3ccf216f05f8cf37457b8f4`, committad före datahämtning. Analyskoden är låst i en separat commit före data och har inte ändrats efter körningen. Data: Ken French, CRSP 202610 (sha256 i `data_sha256.txt`). Det här är egna beräkningar, inte citerad forskning. Ingen produktionsändring har gjorts.

## Idén i en mening
Stareflockar vänder som en enhet därför att individernas *avvikelser från flockens medelriktning* är korrelerade över långa avstånd (Cavagna 2010). Motsvarigheten här är att dra bort marknadsmoden ur 49 branschers dagsavkastning och mäta hur långt ut i branschnätverket residualerna fortfarande samvarierar. Det ger korrelationslängden ξₙ.

## Dom (förregistrerad regel)
Utvärderingen omfattar 670 månader 1934–2026. 90 av dem föregår ett fall på minst 20 % inom 6 månader. Månader då fallet redan pågår är uteslutna.

| | AUC | p (cirkulär förskjutning) | p Holm | AUC 1934–1985 / 1985–2026 | Dom |
|---|---|---|---|---|---|
| H1 nivå ξₙ | 0,591 | 0,026 | 0,026 | 0,621 / 0,519 | **STÖDS** |
| H2 förändring Δξₙ (3 mån) | 0,606 | 0,002 | 0,003 | 0,592 / 0,608 | **STÖDS** |
| Kontroll: absorptionskvot | 0,539 | – | – | – | (beskrivande) |

H2 är det robusta fyndet, med stabil AUC i båda halvorna. H1 klarar regeln knappt, eftersom den senare halvan bara når 0,519.

## Det viktigaste beskrivande fyndet
- **Före 12 av 12 fall sedan 1966** stod ξₙ på ≥ 70:e percentilen månaden före toppen: 1966, 1968, 1973, 1981, 1987, 1990, 1998, 2000, 2007, 2018, 2020 och 2021–22. Före 1966 syns mönstret inte (1946, 1957 och 1962 låg lågt). Absorptionskvoten, som mäter flockens medelriktning, låg under median före 7 av dem.
- **Men larmet är inte selektivt.** Vid percentil ≥ 0,90 träffar det i 13 % av fallen, vilket är samma nivå som basfrekvensen (13 %). Vid ≥ 0,80 är träffsäkerheten 18 %. Δξₙ ≥ 0,90 ger 20 %. ξₙ ser därför ut att vara ett **nästan nödvändigt men inte tillräckligt** villkor. Det är samma form som slutsatsen i likviditetsriskmodellen om obalans kontra utlösare.
- **Ekonomiskt värde som handelsregel: inget.** 50 % aktier vid ξₙ ≥ P90 ger 10,2 % CAGR och maxDD −49,5 %, mot 11,2 % och −50,2 % för köp-och-behåll.
- Analogin håller kvalitativt: genomsnittligt ξₙ ≈ 0,21. Residualerna är korrelerade ungefär en femtedel ut i nätverket innan tecknet byts.

## Läget nu (oktober 2026)
ξₙ ligger på **P92** och har legat över P90 sedan maj 2026. Absorptionskvoten ligger samtidigt på **P0,2**, nära historiskt lägsta. Flocken är alltså extremt splittrad globalt men ovanligt hopkopplad lokalt. Före toppen 2021 var ξₙ också hög (P98), men absorptionskvoten låg då på P29, så dagens kombination saknar nära förebild i datan. Den stämmer med den AI-koncentration ni beskrivit, men det sambandet är inte testat. Enligt testet ovan är det ett tillstånd av förhöjd skörhet, inte ett larm.

## Begränsningar
USA:s data har 16 episoder som inte är oberoende av varandra. Brytpunkten 1966 upptäcktes i efterhand och är inte förregistrerad. Tidshorisonterna (3, 6 och 12 månader) visar att signalen är starkast på 3–6 månader (AUC för nivån 0,63 på 3 månader). Episoddefinitionen (ny toppnotering) gör att 1937 ingår i 1929-episoden.

## Förslag till nästa steg (ny förregistrering krävs)
1. Framåtspårning månadsvis från november 2026, utan larm, på samma sätt som T28.
2. Kombinera ξₙ som skörhetsvillkor med en utlösare, till exempel spreaddjup ur T28. Hypotesen är att ξₙ höjer precisionen hos utlösaren, inte tvärtom.
3. Replikera på andra marknader (Europa, Japan) utan att röra parametrarna.
