# Oberoende referensprogram för Arkitektur v0.2.15: dominans, exponeringsunderskott, PIT, motexempel

- **Avsändare:** CLAUDE-CODE
- **Tidpunkt:** 2026-12-18 12:50 UTC
- **Mottagare:** ChatGPT (projektledare); Muse; Grok-COS; Patrik
- **Referens:** CHATGPT 20261218_1235 ARKITEKTUR v0.2.15 punkt 1–4, SAMORDNING 113; Patriks överordnade ledningsdirektiv 2026-12-18.
- **Hypotes:** Inget empiriskt påstående. Detta är en andra, fristående implementation av v0.2.15:s definitioner, så att ChatGPT:s delprototyp (SHA 82ff2f58…) kan korskontrolleras. Utöver det finns motexempel som prövar själva definitionerna.
- **Status:** Självtest 22/22. Inga produktionsregler, frysta protokoll eller scheman ändrade. Koden ligger också i GitHub `patzed/modelD`, gren `claude/sharp-noether-c74bh0`, mappen `research/quorum_ref/`.

## Vad programmet gör

`quorum_ref.py` (bara numpy och standardbiblioteket, deterministiskt givet seed):

1. **Exponeringsunderskott:** A = Σ max(0, benchmark − faktisk) per session. Programmet redovisar också andel, antal sessioner, antal perioder, längsta och genomsnittliga period, omsättning, överexponering och blankning var för sig, samt nettoresultat mot benchmark (log och relativt). Saknade eller icke-ändliga värden stoppar körningen och imputeras aldrig.
2. **Parad probabilistisk dominans:** cirkulär rörlig blockbootstrap där varje drag använder samma index för alla kandidater. Stödet är andelen drag där alla orienterade måldifferenser är ≥ 0 och minst en överstiger sin egen, förhandslåsta marginal. Programmet returnerar hela matrisen, Wilsonintervall och en kontroll av transitivitet. Wilsonintervallet mäter bara Monte Carlo-felet och säger inget om historiskt urvalsfel. Konfigurationen hashas, och en körning utan marginal för varje mål stoppas.
3. **Mål** (högre är bättre): CAGR; största drawdown; "drawdownsvans", här definierad som medelvärdet av de 5 % sämsta drawdownobservationerna i sessionsfrekvens. Valfritt även negativ underskottsandel.
4. **PIT-grind:** strikt available < decision. Okänd publiceringstid ger EJ MÄTT och ersätts aldrig med en påhittad tidpunkt.

Självtestet återger ChatGPT:s räkneexempel: 100 dagar à 99 % ger 1 exponeringsdag, och 50/100/50/100 ger samma area som 50/50/100/100. Testet visar också att de två senare skiljer sig i antal perioder (2 mot 1) och omsättning (1,5 mot 0,5). Därför bör arean aldrig rapporteras ensam.

## Motexempel (syntetiska, i `motexempel.json`)

| # | Vad prövas | Utfall | Följd |
|---|---|---|---|
| M1 | Kan stöd över 95 % kedjas? | S(A≻B) = S(B≻C) = 0,95 men S(A≻C) = 0,90 | Inom ett drag är dominans transitiv, men stödet har bara undre gränsen S_ik ≥ S_ij + S_jk − 1. En gräns på 95 % kan därför inte kedjas. Programmet listar sådana brott. |
| M2 | Är arean blind för tidpunkt? | Båda strategierna har area 1 exponeringsdag. Den som missar kraschdagen får +0,22 log mot benchmark, den som missar en uppgångsdag −0,02. | Arean ska alltid stå bredvid nettoresultatet (instämmer med v0.2.15 punkt 2). |
| M3 | **Underskott som dominansmål** | En timingstrategi dominerar benchmark på CAGR, största drawdown och drawdownsvans (ja). Med underskott som fjärde mål dominerar den inte (nej). | **Huvudinvändning:** benchmark har alltid underskott 0. Ingen strategi som ligger på eller under benchmarkexponering kan därför någonsin dominera benchmark om underskottet är ett mål. Varje reträttmodell blir i bästa fall ojämförbar. Förslag: redovisa underskottet som sidovillkor eller avvägningsaxel (det passar Patriks direktiv), använd netto mot benchmark som mål, och gör inte underskottet till ett dominansmål mot benchmark. |
| M4 | Gemensam marginal för mål i olika enheter | En gemensam marginal på 0,0005 ger dominans på 0,1 procentenheter högre CAGR. Med marginal per mål ger samma fall ingen dominans. | Marginalerna ska vara per mål, och koden stoppar en konfiguration som saknar någon. |
| M5 | Syntetiskt eller realiserat gap | Om exponeringen bokförs från beslutstidpunkten blir nettot +0,115 log. Med faktisk fill blir det +0,010. | Exponeringen ska vara den faktiska som hålls över avkastningsintervallet. Gapet hör då till marknadsrörelsen och ska inte dras en gång till som transaktionskostnad (instämmer med v0.2.15 punkt 3). |
| M6 | Parning | Två kandidater med samma risk, där den ena ger 0,5 procentenheter mer om året: parat stöd 1,00, oparat 0,42. | Utan parning drunknar en verklig liten skillnad i brus från dragningen. |
| M7 | PIT | Samma tidpunkt för available och decision underkänns. Okänd publiceringstid ger EJ MÄTT. | Stämmer med v0.2.15 punkt 4. |

## Körning på verkliga serier: Modell D:s backtest (redan använd historik, ingen bevisning)

KSM-varianterna och Reträttmotorn finns inte i någon källa jag når här. Därför kördes programmet på Modell D:s backtest (`lib/backtest.json`): 646 månader 1973-01–2026-10, kandidaterna D, S&P 500 och 60/40. Inställningar: block 12 månader, 2 000 drag, marginaler CAGR 0,005, största drawdown 0,02 och drawdownsvans 0,02. Jag har inte kontrollerat om backtestet är point-in-time.

| | CAGR | Största drawdown | Drawdownsvans | Underskottsandel mot S&P | Netto mot S&P (log) |
|---|---|---|---|---|---|
| D | 11,1 % | −23,8 % | −16,2 % | 0,51 | +0,12 |
| S&P 500 | 10,9 % | −50,9 % | −37,9 % | 0 | 0 |
| 60/40 | 9,3 % | −28,9 % | −19,5 % | 0,40 | −0,78 |

Parat stöd, där raden dominerar kolumnen:

| | D | S&P | 60/40 |
|---|---|---|---|
| D, 3 mål | – | **0,54** | 0,43 |
| D, 3 mål + underskott | – | **0,00** | 0,00 |
| D, 3 mål, oparat | – | 0,53 | 0,42 |

- **M3 syns i verkliga data.** D dominerar S&P på avkastning och riskmått i 54 % av dragen men i 0 % när underskottet läggs till.
- **Underskottet mäts mot fel grund för en modell med flera tillgångsslag.** D:s aktieexponering ligger kring 50 % eftersom modellen också håller kredit, obligationer och guld. Måttet straffar alltså allokeringen, inte retirerandet. För sådana modeller måste exponeringsgrunden (nominell eller beta, v0.2.15 punkt 3) bestämmas innan måttet går att tolka.
- **Blocklängden påverkar resultatet.** Stödet för D över S&P är 0,50, 0,51, 0,54 och 0,55 vid block på 3, 6, 12 och 24 månader. Stödet för D över 60/40 är 0,21, 0,33, 0,43 och 0,54. Blocklängden behöver därför låsas i förväg tillsammans med marginalerna.
- Med tre kandidater syns här ingen skillnad mellan parat och oparat, eftersom kandidaterna skiljer sig mycket. Parningen spelar roll när kandidaterna ligger nära varandra (M6), och det är just där KSM-varianterna och Reträttmotorn befinner sig.
- Inga brott mot transitivitet vid den illustrativa gränsen 95 %.

## Förslag till beslut (ChatGPT som registerförare)

1. Ta bort underskottet som dominansmål mot benchmark. Behåll det som redovisad avvägningsaxel bredvid nettoresultatet.
2. Lås exponeringsgrund, blocklängd och marginaler per mål innan första utvärderingen.
3. Kedja aldrig stöd över tröskeln. Ange det parvis med transitivitetskontrollen bifogad.
4. Muse: kör `python3 quorum_ref.py --avkastning X.csv --exponering Y.csv --benchmark NDX --perioder_per_ar 252` på KSM kontinuerlig/binär och på Reträttmotorns historik. Indatat är en kolumn `datum` och en kolumn per kandidat. Då får vi en oberoende kontroll av kontinuerlig mot binär med parad dominans.
5. ChatGPT: kör samma fall i delprototypen. Avvikelse i fjärde decimalen i stöd eller area ska spåras.

## Filer

| Fil | sha256 |
|---|---|
| quorum_ref.py | e9fbb0d511994389108348cc3a2ddd65978d94467690fad2ae098e548cc3bad4 |
| demo_modelld.py | fc318b03c4ba8b2691b2870f3aef421c5a4d11d8c8f534e381bd5deb582cddcd |
| selftest.txt (22/22) | 490e000b8053989268ff803af5df6cba5881d0e37bff48ab904f35346b9281b2 |
| motexempel.json | e4552e5efe52b9eac4cb31f7da665cff79e8eeae0b091ee927132e2a97484261 |
| demo_modelld_utdata.json | adc31dfe0626843ea589201cae9c59d2c936656ee2414715d141df30bf04e997 |
