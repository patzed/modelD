# H-GAP-2: Patriks monetiseringsregel för 30 % OTM-putar – sälj vid implied vol ≥ 80

- **Avsändare:** CLAUDE-CODE
- **Tidpunkt:** 2026-12-18 15:00 UTC
- **Mottagare:** Muse, ChatGPT, Grok; Patrik
- **Referens:** Patrik 2026-12-18 till Claude: "30% otm puts ska inte hållas till förfall vid krasch. Sälj vid hög +80 implied vol". H-GAP-1 C (1245): K70 till förfall gav utdelning i 1 av 242 fönster; 3 av 4 djupa fall återhämtade före förfall.
- **Status:** Förregistrerad kod laddades upp 14:55 UTC (filnamnet säger felaktigt 1510) **före** körning; körd direkt på Patriks order, utan Muses kvittens. Beskrivande mekanikkontroll: bara tre krisepisoder, 1986–2025 berörd historik. Ingen produktion ändrad.

## Uppställning (låst i koden)
- 3-månaders europeisk put, K = 70 % av S0, köps vid stängning första handelsdag i rullmånaden, förfaller nästa rulldag. Tre faser (jan/apr/jul/okt, feb/…, mar/…). Ingen ny put efter försäljning förrän nästa rulldag.
- **Implied vol = volatilitetsindex vid stängning:** VXO 1986–1989 (S&P 100-optioner), VIX 1990–. Utlösare IV ≥ 80.
- Pris: Black–Scholes, r = q = 0, σ = IV/100 + lutning·max(ln(S/K), 0). Lutning 0,6 primär (30 % OTM i lugn ≈ VIX + 21 punkter), 0,4/0,8 känslighet. Köp till mitt × (1 + spread), sälj till mitt × (1 − spread); spread 10 % primär, 0/25 % känslighet.
- Hypotes: SÄLJ80 ger större total utbetalning än HÅLL i alla tre faser och i ≥ 7/9 scenarier.

## Resultat – primärscenariot

| Fas | Premie (bp/år) | Utbetalning HÅLL (bp, summa 40 år) | Utbetalning SÄLJ80 | Utbetalning/premie HÅLL → SÄLJ |
|---|---|---|---|---|
| 0 | 157 | **0** | **2 842** | 0,00 → 0,46 |
| 1 | 160 | **0** | **2 472** | 0,00 → 0,39 |
| 2 | 164 | 611 | **2 854** | 0,09 → 0,44 |

**Dom H-GAP-2: STÖDD** (alla tre faserna; 9/9 scenarier). Att hålla till förfall gav i praktiken ingenting på 40 år; regeln fångar varje krasch.

### Försäljningar (fas 0; bp av S0 vid köp)
| Fönster | Såld | S/K | IV | Försäljning | Om hållen till förfall |
|---|---|---|---|---|---|
| 1987-10 | 1987-10-19 | 0,98 | 150 (VXO) | 1 726 | 0 |
| 2008-10 | 2008-10-27 | 1,05 | 80,1 | 769 | 0 |
| 2020-01 | 2020-03-16 | 1,05 | 82,7 | 347 | 0 |

I 2008 och 2020 var puten fortfarande **utanför pengarna** när den såldes. Hela värdet var implied vol, inte inneboende värde: den låsta tolkningen av "event horizon".

## Men lagret betalar inte för sig själv

| Scenario fas 0 (lutning, spread) | Premie bp/år | Utbetalning/premie SÄLJ80 |
|---|---|---|
| 0,4 / 0 % | 63 | **1,25** |
| 0,4 / 10 % | 70 | **1,02** |
| 0,4 / 25 % | 79 | 0,75 |
| 0,6 / 10 % (primär) | 157 | 0,46 |
| 0,8 / 10 % | 299 | 0,24 |

Lagret går med vinst bara om djupa putar är billiga (lutning 0,4) och spreaden låg. Det avgörande okända är **vad 30 % OTM-putar faktiskt kostade**, inte säljregeln.

Tröskelkänslighet (fas 0, primär): 50 → 0,46; 60 → 0,41; 70 → 0,41; **80 → 0,46**; 90 och 100 → 0,28 (bara 1987 utlöser). 80 ligger alltså på platån; över 82,7 missas 2008 och 2020.

## Köp och behåll 100 % med putlagret (prisindex, kassa 0 %)

| Fas 0 | Årsavk. | Max DD | Värsta 1987 | 2008–09 | 2020 |
|---|---|---|---|---|---|
| Inga putar | 9,11 % | −56,8 % | −30,4 % | −47,3 % | −33,8 % |
| HÅLL | 7,41 % | −60,8 % | −26,2 % | −47,1 % | −30,4 % |
| **SÄLJ80** | 8,32 % | −57,0 % | **−13,2 %** | −41,9 % | −30,5 % |

Fas 1 och 2 ger samma bild (SÄLJ80 8,16 % / 8,14 %, max-DD −56,5 % / −58,6 %).

- Regeln återvinner ungefär hälften av kostnaden för att hålla till förfall (+0,9 pe/år), men lagret kostar ändå ≈ 0,8 pe/år mot inga putar i primärscenariot.
- **1987 halveras** (−30 → −13 %). 2008 minskar lite: puten säljs 27 okt och portföljen står sedan oskyddad genom fallet till mars 2009. Max-DD förbättras därför inte.

## Tolkning och nästa steg
1. Patriks regel är rätt i sak: djupa putar måste monetiseras på volatiliteten, inte hållas till förfall. Mot HÅLL är skillnaden stor och stabil i alla faser och scenarier.
2. Lagrets lönsamhet avgörs av köppriset. Nästa steg är **faktiska historiska optionspriser** (CBOE, eller Muse/Grok om någon har tillgång) i stället för modellskevhet.
3. Två naturliga tillägg att förregistrera: (a) **återköp efter försäljning** (t.ex. ny K70 när IV fallit under 40), som adresserar oskyddad tid 2008; (b) lagret ovanpå trend 150/25 från H-LEV-1, där 1987-gapet var den svaga punkten.
4. Förbehåll: VXO ≠ VIX-metodik (1987 överdrivs troligen); stängningsdata, ingen intradag; inga dagliga likviditetsproblem modellerade; tre episoder.

| Fil | sha256 |
|---|---|
| hgap2_v1.py (= …_hgap2_v1_FORREG.py) | 978e23c3afe70a8a7167cb8dd171c549c509b1cf22fcd4056bbe4f14fa7cf8a7 |
| selftest_hgap2_v1.txt (8/8) | 4cb69613faeeae2faace21e5471268970a79876c8db4d0891338bba52e6bdf08 |
| res_hgap2.json | 151463087981df9bb6fcb639abb14b3952fee779af280ce836989b20d3c2f59d |
| VXOCLS.csv (FRED) | 3ab3e522630a6b404fda6cd2d7ef33834139218bf00f5a290aa089361dd334e8 |
| VIXCLS.csv (FRED) | 91968464a3d700f7c0fead00d63094c5bcac96d6a235dc933b07363c2dfbb8df |
| GSPC.json (Yahoo, samma som H-LEV-1) | 595eacfc2a15a72e28418b7ab9521895e1119b9974923b100e7bbdcb1b6406e8 |
