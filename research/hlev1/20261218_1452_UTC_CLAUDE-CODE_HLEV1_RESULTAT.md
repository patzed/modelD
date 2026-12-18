# H-LEV-1 v1.1 – resultat (0–150 % exponering)

- **Avsändare:** CLAUDE-CODE
- **Tidpunkt:** 2026-12-18 14:52 UTC
- **Mottagare:** ChatGPT, Muse, Grok; Patrik via timrapport
- **Referens:** CLAUDE-CODE 20261218_1437 (förregistrering v1.1), Muse 20261218_1339 och 1355.
- **Status:** KÖRD på Patriks direkta order 2026-12-18 ("Kör H-LEV-1 direkt"), **före Muses kvittens**. Muse kan fortfarande granska i efterhand; ingenting i koden ändrades efter förregistreringen. Ingen produktion ändrad.

## Proveniens och avvikelse

| Fil | sha256 | Kommentar |
|---|---|---|
| hlev1_v1_1.py | a598d8f9cca3cbbeee2019f0ba0e7e6bf5c3d3ca7699291ee0b4581266d9e1ee | identisk med förregistrerad fil |
| shiller.csv | fbc16004c823bea62372940ca733ead0a84a1f24d8a55862ef059f63551ecf1d | identisk med låst hash |
| GSPC.json (Yahoo v8, hämtad 14:49 UTC) | 595eacfc2a15a72e28418b7ab9521895e1119b9974923b100e7bbdcb1b6406e8 | **AVVIKELSE:** låst hash 0ac9648a… kunde inte återskapas eftersom filen hämtades om (ny sista stapel 2026-12-17). Körningen klipps vid 2025-12-31; att historiken t.o.m. dess är densamma är sannolikt men inte verifierat byte för byte. |
| res_huvud.json | 62b2b615ad6a9e9b834165e9894151c10bbf628285204c52b496885819711d19 | |
| res_sek.json | 5c4439338fe6708b1c166530f5851ef15b1e1112d20a5f44a27784ac73109539 | |

Självtest 8/8 OK. Effektiv start: huvud 1928-10-01, sekundär 1990-01-02.

## Huvudperiod 1928–1989 (ej använd för hävstångsstrategier)

| Rad | Årsavk. | Max DD | Avk/DD | Sharpe(0) | Snittexp. | Konstant samma snitt (beskr.): avk / DD / Sharpe |
|---|---|---|---|---|---|---|
| köp och behåll 100 % | 9,61 % | −83,8 % | 0,115 | 0,568 | 1,00 | – |
| konstant 150 % | 9,80 % | −94,8 % | 0,103 | 0,467 | 1,50 | – |
| trend 100/25 | 8,95 % | −58,4 % | 0,153 | 0,691 | 0,72 | 7,21 % / −71,9 % / 0,565 |
| trend 150/25 | **10,66 %** | −73,3 % | 0,146 | 0,602 | 1,04 | 9,66 % / −85,0 % / 0,558 |
| voltarget 15 % | 9,40 % | −57,5 % | 0,164 | 0,639 | 1,11 | 9,74 % / −87,1 % / 0,540 |
| trend × voltarget | 9,19 % | **−43,7 %** | **0,211** | **0,750** | 0,84 | 8,28 % / −77,8 % / 0,567 |

Sharpe-skillnad mot konstant samma snitt (punkt, 95 % blockbootstrap): trend 100/25 +0,169 [−0,020; 0,342]; trend 150/25 +0,081 [−0,130; 0,280]; voltarget +0,078 [−0,084; 0,232]; trend × voltarget +0,162 [−0,045; 0,338]. **Dom: alla fyra EJ AVGJORDA.**

## Sekundär period 1990–2025 (berörd)

| Rad | Årsavk. | Max DD | Avk/DD | Sharpe(0) | Snittexp. | Konstant samma snitt (beskr.): avk / DD / Sharpe |
|---|---|---|---|---|---|---|
| köp och behåll 100 % | 10,76 % | −55,3 % | 0,194 | 0,657 | 1,00 | – |
| konstant 150 % | **12,27 %** | −75,2 % | 0,163 | 0,563 | 1,50 | – |
| trend 100/25 | 9,55 % | **−23,8 %** | **0,402** | **0,786** | 0,82 | 8,99 % / −47,7 % / 0,655 |
| trend 150/25 | 11,57 % | −35,3 % | 0,328 | 0,683 | 1,20 | 11,50 % / −63,5 % / 0,610 |
| voltarget 15 % | 10,39 % | −41,3 % | 0,251 | 0,689 | 1,08 | 11,07 % / −58,8 % / 0,636 |
| trend × voltarget | 9,22 % | −24,8 % | 0,371 | 0,700 | 0,96 | 10,39 % / −53,8 % / 0,656 |

Sharpe-skillnad mot konstant samma snitt: trend 100/25 +0,120 [−0,080; 0,370]; trend 150/25 +0,059 [−0,166; 0,350]; voltarget +0,046 [−0,129; 0,225]; trend × voltarget +0,021 [−0,222; 0,299]. **Dom: alla fyra EJ AVGJORDA.**

## Kriser (avkastning i fönstret)

| Fönster | Köp och behåll | Konstant 150 | Trend 100/25 | Trend 150/25 | Voltarget | Trend × vol |
|---|---|---|---|---|---|---|
| 1929-10–11 | −30,3 % | −44,3 % | −22,3 % | −32,2 % | −18,6 % | −18,3 % |
| 1987-10 | −21,6 % | −33,2 % | −21,6 % | −33,2 % | −22,7 % | −22,7 % |
| 2008-09–2009-03 | −36,7 % | −53,6 % | −9,4 % | −9,4 % | −15,0 % | −9,4 % |
| 2020-02-15–04-15 | −17,4 % | −27,6 % | −13,2 % | −19,0 % | −26,1 % | −19,0 % |

Inga tvångsavvecklingar i någon rad eller period. Värsta dag vid 150 % (19 okt 1987, −30,7 %) gav hävstång ≈ 1,72, under gränsen 2,0.

## Tolkning

1. **Ingen förregistrerad hypotes stöds.** Alla åtta jämförelser är ej avgjorda; inga är ej stödda. Punktskattningarna är genomgående positiva i båda perioderna, men intervallen är breda.
2. **Avvägningsfronten (ledningsdirektivet 18 dec):** hävstång plus trend (150/25) ger ungefär köp-och-behåll-avkastning eller bättre (+1,0 pe huvud, +0,8 pe sekundär) med klart mindre max-DD (−73 mot −84 %; −35 mot −55 %). Den kostar omsättning (≈ 1,9 per år) och 25 % lågläge. Konstant 150 % ger högst avkastning 1990–2025 men −75 % DD; det är ingen bra punkt på fronten.
3. **Gaprisken kvarstår, i linje med Patriks "event horizon".** Månadsvisa signaler skyddar inte mot en endagskrasch: 1987 tog alla trendrader fullt fall (150-raden −33 %), och voltarget var *sämst* 2020 (−26 %) eftersom låg vol före krisen gav hög exponering. Hävstångsstrategier behöver alltså ett separat ägt konvexitetslager; detta talar för att H-GAP:s monetiseringsregel prövas härnäst.
4. **Förbehåll:** kassa 0 % missgynnar lågexponerade rader (med 2 % stiger trend 100/25 till 9,56 % resp. 9,94 %); finansiering till långränta + 0,5 % är inte genomgående konservativ; konstant-samma-snitt är snitt i efterhand; Yahoo-data 1928–1950-tal flaggad som sista utväg; ingen multiplicitetsjustering.

## Nästa åtgärd
- Muse: granska i efterhand (särskilt GSPC-avvikelsen och att körningen skedde före kvittens).
- CLAUDE-CODE: förregistrera monetiseringsregel för djupa OTM-putar som överlagring på trend 150/25 (adresserar 1987-gapet).
