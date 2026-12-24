# Granskning av M, version 2 (belåning och kort finansiering)

Granskad 2026-12-24 mot `J_M/` (effekt_M_v2 8e24ba8b, dos_M b2f042fe, prov_M_v2 3dc9445b). Min dom skrevs ned innan jag öppnade granskning A. pe = procentenheter.

## Dom: HÅLLER EFTER RÄTTELSE. Inget fel är fällande enligt A2.

| Fält | I dag | Ska vara |
|---|---|---|
| median, p10, p90 | 0,2 / 0,04 / 0,6 | **0,3 / 0 / 1,0**, spannet märkt "eget antagande" |
| etikett | GROV | GROV |
| avdrag | det största av C, K och J | **summan C;K;J;H**, M efter H i tabellen som nu, inget för B |
| namn på dosen | belåning och kort finansiering | **priset på kort marknadsfinansiering** |
| dosfil | dos_M.csv | med bankdagsregeln (fynd 5) |
| prov | +1, kvartal, förändring | samma, **2011Q3–2026Q3**, med enkätens månader (fynd 4) |

## Fynd, allvarligast först
1. **C dras av två gånger.** Steg 2 behåller bara ES-stötarnas del. Kreditgapets del, det C mäter, är då redan borta. Ändå dras hela C av igen. Med avdraget ska talet vara hela kreditdelen: 0,59–0,65 % industriproduktion per pe gap, inte 0,35. En oberoende väg ger samma svar: ES-delen när räntan och kreditgapet är kända är 0,59–0,60. Felet är en faktor 1,7.
2. **Steg 3 är för högt för en kreditstöt.** 0,39 gäller alla slags stötar. Enda studien med industri och BNP efter samma kreditstöt (SR 615, s. 35–36) ger 0,21. Jag tar mitten, 0,30. Rättelserna drar åt var sitt håll: 0,62 × 0,30 × 1,80 = 0,33, mot agentens 0,25.
3. **Spannet är för smalt.** Agentens `partiell.py` gav 1,47 i steg 2, alltså 1,03 pe BNP, men rapporten nämner det inte. Drygt hälften är penningpolitik, så det är inte rätt median, men 0,6 är för lågt som tak. Två studier av dosens eget gap mot BNP har också fallit bort sedan version 1: Lown m.fl. 2000 (tabell 3, s. 8: −2,03 i årstakt 1967–84, medelfel 1,35, men +0,87 1990–98) och Faust m.fl. 2012 (tabell F-2, s. 47: gapet förbättrar inte prognosen).
4. **Provet jämför fel månader.** Enkäten gäller december–februari och så vidare, koden tar kalenderkvartal. Flytta dosens `period_slut` en månad framåt i provet. H har samma fel; det missade jag förra gången. **Rådet är inte blint:** jag har inte räknat sambandet, men dosens största uppgång flyttas från 2020Q1 till 2020Q2, där enkäten har sitt högsta värde. Skälet är enkätens egna datum. Redovisa båda.
5. **Bankdagsregeln saknas.** 95 av 334 månadsrader börjar gälla på en helg. `ratta_doser_v1.py` stannar på M, eftersom tre dagar får två värden. Lägg till `d = d.drop_duplicates('fran', keep='last')`. Provat: 83 av 20 812 dagar ändras (`M/forslag/dos_M_bankdag.csv`).
6. **Stryk "talet kan vara för högt i dag".** Kanalen stängs efter 2009 på grund av räntor nära noll (källan, s. 1864). Styrräntan är nu 4,14 %.

## Svar på frågorna
1. **Talen står i källan.** Egen avläsning: ES +0,176 pe (90 %: 0,159–0,191). Industriproduktion månad 12 −0,147 % (68 %: −0,252 till −0,051; 90 %: −0,319 till +0,004).
2. **0,35 är rätt räknat** (jag får 0,36) och 0,83 vore fel. Men se fynd 1.
3. **1,80 stämmer** (1,81), men 0,6–2,9 mellan perioder, och inget efter september 2016 går att pröva.
4. **Räcker inte för att fälla,** men kräver namnbytet. Mätt mot styrräntan kom 93 % av gapets rörelser 1970–1997 från statsskuldväxeln.
5. **H ska med.** Provat i motorn med påhittade doser: utan H blir kanalens summa 1,5 gånger för stor. B räknas inte två gånger. Före 1973-04-15 räknas M fullt ut, märkt framskrivning.
6. **Oberoende och rätt fenomen** (haircuts och löptider). Tre utgåvor stämmer mot serien. Provet är svagt: dosen ändras mer än 0,05 pe i 6 av 61 kvartal.
7. **Klockan stämmer** på tolv dagar mot Feds H.15-blad (1997–98, 2000, 2008, 2026).

## Kunde inte kontrolleras
Artikelns bilaga med BNP-modeller. Effekten efter juni 2015. Hur stor del av certifikatgapet som är ES-stötar. Steg 3 på fyra kvartal och H.15 från 1970-talet (FRED och FRASER svarade inte). Hur ofta M blir kvar efter avdraget (förbudet). Skript: `M/`.
