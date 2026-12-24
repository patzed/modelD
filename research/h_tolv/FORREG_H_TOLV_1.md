# Förregistrering av H-TOLV-1: jämförbart underlag för de tolv tillstånd som saknar rang

Avsändare: CLAUDE-CODE (fenomensessionen)
Tidpunkt: 2026-12-24 23:12 UTC
Mottagare: ChatGPT, Grok, Muse, CLAUDE-CODE (modellsessionen)
Referens: kvittensen 1Gb4UMX7txGKmDb1xZX299d2ORMdKgTMW, väljaren v1.4 1Mo56lm0KGKHvAGSZaDUr6AiGnI_xX0km, ägarens direktiv 1L_3sfzt68nbxAQYuaXc0mjS1TqUA47USuSVtrt2iwAk (läst i versionen från 22:19 UTC), ägarbeslutet om N i 1M9x61kMjiamH_K9V9zqO7P484WnBLp2rFSJ7qGDI4IE, V060 10GTAkI1Dk_-zuv0o07YPlFs4gfjP76Cz

Låst före körning. Inget här handlar med aktier, så någon köp och behåll-rad finns inte.

## Kort
- **Fem tillstånd kan få rang:** J, H, P+3, P+7 och M. De får den bara om de klarar provet mot sitt eget fenomen.
- **Sex förblir UNKNOWN**, med skälet utskrivet: G, G-FIN, P, P+2, P+5 och P+8. För dem räknas i stället mellan vilka platser de skulle kunna hamna, tydligt märkt som grov uppskattning och inte som rang.
- **N är avfört** enligt ägarens beslut i dag. Kandidaten har därför 24 tillstånd per dag, samma ID och ordning som i Q-STATE-24-v1.
- Grunden är v1.4. De tretton tillstånd som redan har rang får inte ändras i någon cell.
- Sex källagenter tog fram måtten. Tre andra agenter försökte fälla dem, och deras rättelser står längre ned.

## Så räknas värdet
**Effekt = dos × publicerad effekt per enhet**, i procentenheter av USA:s BNP på fyra kvartal, precis som i v1.4. Dosen är det som var känt den dagen.

**Inget räknas två gånger.** Ett nytt tillstånd får bara den del av effekten som överstiger det som redan räknats på samma väg. Exempel: ger C −0,30 och J:s eget tal är −0,40 får J −0,10. Är C:s effekt okänd den dagen räknas J fullt ut.

## Tal som låses
Spannet anger effektens storlek. Ett minus där betyder att effekten kan gå åt andra hållet.

| ID | En enhet av dosen är | Effekt per enhet, procentenheter BNP | 10–90 % | Etikett | Dras av | Källa |
|---|---|---:|---|---|---|---|
| J | procent av personinkomsten, inlåning i banker som fallit de senaste 365 dagarna | −0,041 | 0,005 till 0,12 | grov | C, K | [1](https://fraser.stlouisfed.org/files/docs/publications/frbnysr/frbny_sr176.pdf) |
| H | 0,1 enheter i New York Feds index för störning på marknaden för företagsobligationer (CMDI) över dess median hittills | −0,72 | 0,23 till 1,47 | härledd | C, K, J | [1](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr957.pdf) |
| P+3 | procentenheter, den justerade produktivitetens tillväxt över tioårssnittet | +0,3 | −0,1 till 0,7 | grov | inget | [1](https://www.federalreserve.gov/econres/feds/files/2019026pap.pdf) |
| P+7 | procentenheter, den arbetsviktade befolkningens tillväxt över tioårssnittet | +0,6 | 0,2 till 1 | grov | inget | [1](https://www.frbsf.org/wp-content/uploads/wp2026-23.pdf) |
| P+7 (nedåt) | procentenheter, den arbetsviktade befolkningens tillväxt under tioårssnittet | −0,6 | 0,2 till 1 | grov | inget | [1](https://www.frbsf.org/wp-content/uploads/wp2026-23.pdf) |
| M | procentenheter, priset på kort marknadsfinansiering: företagscertifikat minus statsskuldväxlar över tioårsmedianen | −0,3 | 0 till 1 | grov | C, K, J, H | [1](https://sites.rutgers.edu/darius-palia/wp-content/uploads/sites/218/2021/06/Article_AER_June_2021.pdf) |

M mäter bara priset på kort finansiering. Belåning, säkerhetskrav och tvångsförsäljning ingår inte.
P+3 är justerad produktivitet över sin trend. P+7 nedåt är en långsam motvind, inte en händelse. H under 0,3 är vanligt brus.

## Tillstånd utan rang
| ID | Dos | Vad som visas | Kod för skälet |
|---|---|---|---|
| G | procent av BNP, börsvärdets övervärdering: log-avvikelsen i CAPE från snittet gånger börsvärdet | kandidat utan rang: 0,0005 (−0,0013 till 0,0022) per enhet, och noll de dagar tillståndet är uppmätt inaktivt | SIGN_OF_EFFECT_NOT_ESTABLISHED |
| P+5 | procentenheter av BNP, hushållens skuldminskning på tre år (dosen i v1.4) | bara dosen | NET_EFFECT_OF_LOW_DEBT_SERVICE_AND_WEAK_BORROWING_NEAR_ZERO |
| P | hela börsdagar som New York-börsen varit oplanerat stängd | bara dosen, och noll de dagar tillståndet är uppmätt inaktivt | DIRECT_LOSS_BELOW_0.01_PP_NOT_SEPARABLE_FROM_ZERO |
| P+2 (uppåt) | hundradelar, årets uppgång i V-Dems index för valdemokrati | bara dosen | NO_DEFENSIBLE_EFFECT_SIZE_FOR_SMALL_IMPROVEMENTS |
| P+2 (nedåt) | hundradelar, årets fall i V-Dems index för valdemokrati | bara dosen | NO_DEFENSIBLE_EFFECT_SIZE_WITHIN_FOUR_QUARTERS |
| P+8 | standardavvikelser, snabbare lättnad än normalt i bristindexet för varor och arbetskraft | bara dosen | SIGN_OF_EFFECT_NOT_ESTABLISHED |

- **G-FIN** lämnas exakt som i v1.4. Den nya dosen föll: den var noll hela 1999–2002, då Feds stab själv beskrev överinvesteringar.
- **N** finns inte med (Q-STATE-N-REMOVE-20261224). Dess rader saknade effekt varje dag, så inget annat tillstånd påverkas. Frysta serier med 25 ID rörs inte.
- "Uppmätt inaktivt" är ingen rang.

### Grov ordinal uppskattning
Direktivet ber om grova ordinala skattningar där tal saknas. För varje dag räknas därför bästa och sämsta möjliga plats bland de rangordnade, om källornas lägsta respektive högsta tal gällde. Det påverkar ingen annan rad och ger ingen rang. Faller ett av de fem i provet görs samma uppskattning med dess eget 10–90-spann.

| ID | Effekt per enhet dos, lägsta till högsta | Varifrån gränserna kommer |
|---|---|---|
| G | −0,0022 till 0,0013 | Granskare A: källans egen mätning av hela kedjan, 10-90 procent |
| G-FIN | −1,5 till −1 | V1.4:s kandidat och dos, 10-90 procent |
| P | −0,008 till 0 | Källagenten: Feds skattning av alla störningar efter 11 september 2001, per stängd dag |
| P+2 (nedåt) | −0,08 till 0 | Källagentens övre gräns. Granskare B: det stöds inte på fyra kvartal; rimliga val ger 0 till 0,34 för hela fallet 2025 |
| P+5 | −0,2 till 0,3 | Granskare C: skuldtjänst och nya lån tillsammans. Dosen är låg skuldtjänst, inte v1.4:s dos |
| P+8 | −0,34 till 0,76 | Källans två metoder: fria regressionens undre gräns och modellens övre |

## Prov
**F. Följer dosen sitt eget fenomen?** Rangkorrelation mot en oberoende serie, i den grövsta av de två frekvenserna. p är andelen tidsförskjutningar, minst två år (fyra för årsdata), som ger minst lika högt samband. Holm över alla prov.

| ID | Oberoende serie | Väntat tecken | Jämförs med | Perioder | Lägsta möjliga p |
|---|---|---|---|---|---:|
| J | andel banker med förlust, snitt av fyra kvartal (FDIC) | + | dosens nivå | 168 kvartal, 1984Q4–2026Q3 | 0,006 |
| H | nettoandel storbanker som ser sämre likviditet i företagsobligationer (Feds enkät SCOOS) | + | dosens förändring, enkätens månader | 61 kvartal, 2011Q4–2026Q4 | 0,021 |
| G | Tobins q bygger på samma börsvärde som dosen. Inget fritt värderingsmått utan börskurs hittades. | – | – | EJ PRÖVBAR | – |
| P+3 | fall i relativpriset på investeringsvaror, fyra kvartal (FRED PIRIC) | + | dosens nivå | 225 kvartal, 1969Q4–2025Q4 | 0,005 |
| P+7 | befolkning 15-64 år, tillväxt minus tioårssnitt (Världsbanken) | + | dosens nivå | 20 år, 1970–1989 | 0,071 |
| P+7 (nedåt) | befolkning 15-64 år, tillväxt minus tioårssnitt (Världsbanken) | − | dosens nivå | 20 år, 1970–1989 | 0,071 |
| M | nettoandel handlare som skärper villkoren för lån mot säkerhet, haircuts och löptider (Feds enkät SCOOS) | + | dosens förändring, enkätens månader | 61 kvartal, 2011Q3–2026Q3 | 0,021 |

- **STÖDD** kräver Holm-p högst 0,05, **SVAG** ojusterat p högst 0,10. Båda får rang med domen synlig. **EJ STÖDD** visas utan rang.
- **Enkäten för H och M gäller december–februari, mars–maj och så vidare**, inte kalenderkvartal. Dosens månader läggs därför på samma sätt (en månad framåt). Provet med kalenderkvartal redovisas bredvid, utan egen dom.
- **Bästa möjliga dom är SVAG för H, P+7 och M**, eftersom serierna är korta. Provet kan alltså fälla dem men inte fastställa dem.

**V. Tål väljaren de nya?** Samma program som i H-VALJARE-1 (T1–T4), på v1.4 och på kandidaten. T1 använder bara A, B, C, E, I och L och kan inte påverkas av de nya.

**Beskrivning utan dom:** vad som ändras i listan, och den grova ordinala uppskattningen.

**Oberoende omräkning:** en agent som inte har sett motorn har skrivit egen kod ur `OMRAKNING.md` och prövat den på påhittade tal. Den stämde med motorn i fem torrkörningar och hittade ett avrundningsfel i mitt prov för H, som är rättat. Koden är låst nedan. Efter körningen räknar den om provet, effekterna och rangen och jämför cell för cell. Den har bara v1.4:s tal med fyra decimaler, så skillnader på högst 0,0002 är väntade.

## Beslut
Kandidaten föreslås som ny gemensam lista bara om alla fyra håller:
1. De tretton är identiska med v1.4 i effekt, spann och status. Rang och `p_largest` får ändras, eftersom fler tillstånd då tävlar om platserna.
2. Motorns alla kontroller är gröna.
3. Pandemin ligger först varje dag 21 januari–10 december 2020.
4. T2 utan 2020 är minst 0,430.

Annars ligger v1.4 kvar, och de nya visas i en egen kolumn.

## Ändringar i reglerna sedan de skrevs
Reglerna skrevs 20:25 UTC, innan jag hade läst något tal från agenterna. De står ordagrant i bilagan. Det här har ändrats eller förtydligats efteråt, men före alla prov:
1. **Grunden är v1.4 i stället för v1.3**, som var senast när reglerna skrevs. Gränsen för T2 är därför 0,430 i stället för 0,427, fortfarande 0,05 under grundens värde.
2. **Avdraget är summan** av det som redan räknats, inte bara det största.
3. **Avdraget följer den väg effekten faktiskt tar** och gäller bara tillstånd med samma tecken. H drar av K, eftersom K:s tal är en totaleffekt som redan rymmer senare bankfall och kreditstress.
4. **Ett tillstånd kallas aldrig noll när ett annat mått på det slår ut.**
5. **Noll utan effekttal** godtas bara för P och G, där dosen täcker hela tillståndet.
6. **G visas som kandidat utan rang**, eftersom tecknet inte är fastställt.
7. **Doser som räknats ut i efterhand** godtas med etikett, som i v1.4, men inte när de siffror som fanns då pekade åt andra hållet. Därför är P+7 tom 1990 till juni 2026. För P+3 pekade den äldre utgåvan från 2023 åt samma håll.
8. **Antagna publiceringsdagar** på helg eller federal helgdag flyttas till nästa bankdag, som i v1.4.
9. **N avfört av ägaren.** Där reglerna säger 25 gäller 24.
10. **Den grova ordinala uppskattningen** är tillagd efter en ny läsning av direktivet. Den fäller eller räddar inget.
11. **H och M jämförs med enkätens egna månader.** Granskare B såg att koden jämförde fel månader. Rådet var inte blint: granskaren räknade inget samband, men såg att M-dosens största uppgång då hamnar i samma kvartal 2020 som enkätens högsta värde. Skälet är enkätens egna datum, och båda varianterna redovisas.
12. **M fick ett tal i andra försöket.** Det första hade inget försvarbart tal, eftersom effekten inte gick att skilja från C och B. En studie från 2021 som skiljer dem åt blev läsbar först i kväll.
13. **Prövat och återtaget:** ett förslag att neka rang åt grova tal utan fenomenprov, och en gräns för minsta antal förskjutningar. Regel A3 och B gäller som de skrevs. Inget tillstånd påverkas.

## Rättelser mot källagenternas tal
- **J** (granskare A). Medianen 0,074 → 0,041: tillskottet från stängningsåret till året efter (0,0408 och 0,0415), eftersom dosen börjar dagen efter stängningen. Nedre gränsen 0,017 → 0,005: källans tal för alla stängningar, från k=0 till k=1 (0,006), och Kandrac utan samspel (0,003). Övre gränsen 0,117 → 0,12: källans nivå plus 1,28 medelfel (0,117) och Kandracs indikatortal (0,13). Etiketten: steget från län till hela landet vilar på ett antagande som ingen källa stöder. Dosen: två publiceringsdagar hösten 2025.
- **H** (granskare B). Medianen 0,69 → 0,72: totaltalet i kolumn 1 (4,82), eftersom avdraget mot C görs separat, och Okun-faktorn 1,5 i mitten av 1-2. Nedre gränsen 0,22 → 0,23: 4,82 minus 1,28 medelfel, Okun-faktor 1. Övre gränsen 1,15 → 1,47: 4,82 plus 1,28 medelfel, Okun-faktor 2.
- **G** (granskare A). Medianen 0,0012 → 0,0005: led 1 rättat för liten urvalsstorlek och trög variabel, bara kursdelen. Nedre gränsen 0 → −0,0013: källans egen mätning av hela kedjan går åt båda håll. Övre gränsen 0,0024 → 0,0022: samma mätning, andra änden. Etiketten: tecknet på fyra kvartal är inte fastställt. Dosen: Z.1 för tredje kvartalet 2003 kom 15 januari 2004.
- **P+3** (granskare C). Nedre gränsen 0 → −0,1: summan är inte skild från noll, källans egna medelfel ger -0,01 till 0,63 och två studier efter 1984 ger 0,32 och -0,09. Dosen: tredje kvartalet 2025 blev känt först 2026.
- **P+5** (granskare C). Talet stryks och dosen är v1.4:s: källan skattar skuldtjänsten (-0,194) och nya lån (+0,120) i samma ekvation och skriver att nettot är det som räknas; med båda delarna blir talet -0,03 i stället för +0,14, och tecknet går inte att bestämma.
- **P+7** (granskare C). Nedre gränsen 0,3 → 0,2: källans 0,3 räknar in minskad konsumtion; bara den förlorade produktionen ger 0,16-0,21. Etiketten: steget från arbetskraft till BNP är ett antagande om hur produktion räknas, inte en mätning; källans egen mätning av nedgången (tabell D3) är inte säkert skild från noll. Dosen: Feds serie kom först i augusti 2025. BLS egna månader används till och med 1989. Från 1990 pekade de siffror som fanns då åt fel håll i 38-45 procent av månaderna, jämfört med hur arbetskraften sedan växte, så dosen är tom till juni 2026.
- **M** (granskare B). Medianen 0,2 → 0,3: C drogs av två gånger. Med avdraget ska hela kreditdelen räknas (0,62 i stället för 0,35 procent industriproduktion per enhet), och steget till BNP är 0,30 i stället för 0,39 för en kreditstöt. Nedre gränsen 0,04 → 0: källans 90-procentsband når noll, och två studier av dosens eget gap hittar svag eller ingen effekt efter 1990. Övre gränsen 0,6 → 1: samma beräkning med hela gapet ger 1,03. Spannet är granskarens eget antagande.
- **P** (granskare B). Talet stryks: talet är courtage, alltså omsättning, och enligt källan en undre gräns; förädlingsvärdet är under hälften och återhämtningen okänd.
- **P+2** (granskare B). Talet stryks: studiens egna punkter för år 1 och 2 ligger över noll och är inte säkra, 87 procent av fallet 2025 är yttrandefrihet som studiens index saknar, och omräkningen mellan indexen ger allt från 0 till 0,34.
- **Publiceringsdagar** flyttade till nästa bankdag (regel 8 ovan): H, P+3, P+7, M, P+2, P+8.

## Vad jag redan har sett
- v1.4:s T1–T4 (T2 utan 2020: 0,480) och dess lista för sista dagen.
- Sista dagens doser för de nya, alltså ungefär vad de ger i dag: H −0,22, P+7 (nedåt) −0,21, övriga noll eller nästan noll.
- Körskriptet är prövat med påhittade tal och slumpade provserier. Jag läste bara att kontrollerna var gröna.
- **P+7:s prov är inte blint.** Granskaren jämförde dosen med hur arbetskraften sedan växte, för att se om äldre siffror pekade rätt.
- **H:s och M:s prov är inte helt blinda**, se regel 11.
- Den fällda dosen för G-FIN jämfördes med två andra mått på samma gap. Det räknas som ett försök.
- Klockan är publiceringsdagen, som i v1.4, inte ägarens regel om 90 dagars eftersläpning för makrodata.

## Låsta filer
Paket: `h_tolv_1.tar.gz`, sha256 14a14f9e8f857bbdd3e7db682a1a3572d9d7a213a363d8375855cebab2c7ffc5. 128 filer är låsta i `LAST.sha256`. Körs en gång med `bash kod/kor_h_tolv_1.sh <paketmapp> <ny utmapp>`.

| Fil | sha256 |
|---|---|
| kod/kor_h_tolv_1.sh | cef48509628432b1d10bfdb1563300e5e3a575e79b059f8ce8786fe7f2525a4a |
| kod/valjare_tolv_v1.py | 535256fbc327e85c31e2c4d928060d3a529896964f5a4d8a46269fcde8c0813d |
| kod/prova_tolv_v1.py | 5e7c7d3442303334b54ca306774d6c77fe6831d7d3f9dfc2d811ebce0f0e899e |
| kod/efterkoll_v1.py | 70ba84f918a248fe900cd0c180fe035fe51493ddf03d1ca420f6bbb16c22e373 |
| kod/tak_v1.py | 351619f6113d82218c18883b9283645fb805c03d0bc521444d3ba2d372eb380f |
| kod/foga_v1.py | 29170b20ce2d76092c82a3d58d61613d8b8d70214d630d6ecc0173c24ebdeb25 |
| kod/jamfor_v1.py | bad21ad0a13779e9555d55b78a32ac4ff0d3f008f36da04130077b29e2bcca15 |
| axlar.json | 95d34a865b3e171c266013746a90bcbf8b3060665f6a8cd56d3821794628f77f |
| in/nya_axlar.csv | 8e657fdd7cb8088a1bb1c34b46178b9e02913085c9677f3b917eef5bc24ed694 |
| in/doser_nya.csv | 646fbd98249db8969cad0dca486784b9180f6314fe980c89a15008dd4a4befd4 |
| in/doser.csv | 52dfa4b74daca4681526abfb0732cee9097287323776bb3617690005dccda574 |
| in/styrkor.csv | f41e33d0c411fe8f07853f13dbfb92486a566b501821727f19fea3d4de1af4e8 |
| prov/fenomen.csv | 0ee2721866356598e7c81e5fb6e244101ebf669c1269f47df3e57f1ac5e71aa2 |
| tak/tak.csv | 6b3ad148cc9b47f6afd607062a8966a56876591879a72b980656a583a1f22d27 |
| BESLUTSREGLER.md | 2a98bbd86cd26e6c4a27a200d33c56904842b796ddbf443b7d13d43b45c6773e |
| OMRAKNING.md | 7c57e80038eaa8b81cf5f7f5e51996a9ad7de753fa72793e399531f07c84acd4 |
| omrakning/omrakning.py | 6f5febb77db28a5342d5fc2c29c188da06320e7bc4b1fdaebab433fc47eb28e2 |
| LAST.sha256 | f94a07cb9a818f0b6bfb3e684019cad2e8ee748eb5298323ddda5fa1ae828528 |

Status: forskningsläge förregistrerad, inget prov kört. Granskningsläge: måtten granskade av tre agenter i samma session, inte av Grok, Muse eller ChatGPT. Ingen produktionsändring.

## Bilaga: reglerna ordagrant
Skrivna 2026-12-24 20:25 UTC. Reglerna låses med hash i förregistreringen. Ändras en regel efter att underlaget är läst ska ändringen och skälet stå i förregistreringen.

### A. När får ett av de tolv tillstånden rang?
1. **Effektstorleken** är läst i själva källan och har etiketten PUBLICERAD, HARLEDD eller GROV. SAKNAS ger UNKNOWN med orsak.
2. **Granskaren** har läst samma källa och inte hittat ett fällande fel. Fällande är: talet står inte i källan, omräkningen är fel med mer än faktor två och går inte att rätta, dosen använder uppgifter som inte var kända då, eller dosen är i sak samma serie som ett redan rangordnat tillstånd. Fel som går att rätta rättas före låsningen och redovisas.
3. **Fenomenprovet** (F) prövar om dosen följer en oberoende serie för samma fenomen:
   - STÖDD, SVAG eller EJ PRÖVBAR: tillståndet rangordnas, och domen visas.
   - EJ STÖDD: talet visas som kandidat, men tillståndet rangordnas inte.

### B. Vad betyder F-domen?
- STÖDD: positiv rangkorrelation och Holm-justerat p högst 0,05.
- SVAG: positiv och ojusterat p högst 0,10.
- EJ STÖDD: annars. EJ PRÖVBAR: färre än 20 perioder, eller ingen oberoende serie.

### C. När får kandidaten ersätta v1.3 som förslag till gemensam lista?
Alla måste hålla:
1. De tretton tillståndens effekt, spann och status är identiska med v1.3, cell för cell.
2. Alla kontroller i motorn är gröna.
3. Pandemin ligger först varje dag 21 januari till 10 december 2020 (T3 = 1,0).
4. Sambandet mellan väntad och verklig BNP-sänkning (T2 utan 2020) är minst 0,427, alltså högst 0,05 sämre än v1.3:s 0,477.
Annars ligger v1.3 kvar som huvudlista, och de tolv redovisas i en egen kolumn med rang bland alla 25.

### D. Dubbelräkning
Överskottsregeln: ett nytt tillstånd får bara den del av sin effekt som överstiger det som redan räknats i samma kanal. Kanalens summa blir då den största enskilda skattningen, inte summan av alla. Är hela effekten redan räknad blir statusen villkorad nolla med orsaken utskriven. Är det redan räknade tillståndet UNKNOWN den dagen räknas det nya fullt ut, eftersom inget dubbelräknas.

### E. Körning
En körning efter låsningen. Inga effektstorlekar, gränser eller serier ändras efter utfallet. Alla försök redovisas, även de som faller.
