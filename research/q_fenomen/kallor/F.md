# Spår F – handelspolitisk chock: oberoende fenomenmått (källinventering)

Skrivet 2026-12-22 av CLAUDE-CODE (underagent, spår F) enligt `research/q_fenomen/BRIEF.md`.
Data: `research/q_fenomen/data/F/`. Skript: `research/q_fenomen/scripts_F/` (`fr_fetch.py`, `inventory.py`, körda med `python3 -I`).
Inga tester mot F:s aktivering är gjorda. Det enda som lästs ut ur datat är täckning, kolumner, datumintervall och några stickprov för att kontrollera rimligheten (redovisas öppet under "Iakttagelser" så att granskaren vet vad som har setts).

## F:s operationalisering i dag (det som ska prövas)
Poängen är 2^(-dagar/28) från den senaste händelsen i en fryst lista som skrivits ur minnet: 1930-06-17, 1971-08-16, 2018-03-01, 2018-03-22, 2018-06-15, 2018-09-17, 2019-05-06, 2019-08-01, 2019-08-23 och 2025-04-03. Avspänningsdatum: 2018-12-03, 2019-10-11, 2019-12-13, 2025-04-09 och 2025-05-12. Statet räknas som känt från 1930-01-01.
Datumen i listan är en blandning av tillkännagivanden (2018-03-01, 2019-05-06, 2019-08-01) och lagakraft eller undertecknande (1930-06-17). Ett oberoende mått bör därför helst mäta **lagstadgad handling** eller **realiserad tullbelastning**, inte nyhetsuppmärksamhet.

## Åtkomst från containern (testat 2026-12-22)
| Värd | Resultat |
|---|---|
| fred.stlouisfed.org (fredgraph.csv) | ja, 200 |
| api.stlouisfed.org | nås, men kräver API-nyckel (400 utan nyckel). Ingen nyckel finns i miljön. |
| alfred.stlouisfed.org | **nej**, proxyn nekar (403). Parametern `vintage_date` till fredgraph.csv ignoreras, så den levererar senaste vintage. |
| www.federalregister.gov API | ja, 200, utan nyckel |
| api.census.gov (intltrade) | nås, men **kräver gratis nyckel** (302 till missing_key.html, `x-datawebapi-keyerror: 1`) |
| www.bea.gov | 200. Men apps.bea.gov (BEA:s API och interaktiva tabeller) **nekas** (403). NIPA-serierna hämtades i stället via FRED. |
| raw.githubusercontent.com | ja (datahub/`datasets`-spegeln av USITC/HSUS). api.github.com nekar repot (inte aktiverat i sessionen), men `git ls-remote` fungerar: HEAD 155611e1d738d9c5187f0f2c9a2a1f733a50bb85. |
| matteoiacoviello.com, minneapolisfed.org, policyuncertainty.com, globaltradealert.org, fiscaldata.treasury.gov, usitc.gov, dataweb.usitc.gov, govinfo.gov | står inte på tillåtlistan och är **inte testade** (enligt proxyns regel att inte prova värdar) |

---

## Kandidat F1: Federal Register, presidentdokument som ändrar tulltaxan (HTSUS)
| Fält | Värde |
|---|---|
| Källa | Federal Register API v1, `documents.json` med `conditions[type][]=PRESDOCU` och `conditions[term]="Harmonized Tariff Schedule"`, hämtat år för år |
| URL | https://www.federalregister.gov/api/v1/documents.json?conditions%5Btype%5D%5B%5D=PRESDOCU&conditions%5Bterm%5D=%22Harmonized+Tariff+Schedule%22 |
| Fil | `fr_presdoc_hts.csv`, 282 rader. Kolumner: document_number, publication_date, signing_date, effective_on, type, subtype (Proclamation 241, Executive Order 34, Memorandum 7), title, agencies, html_url, presidential_document_number, executive_order_number |
| Frekvens | händelser med dagsdatum (publiceringsdag). Äkta daglig PIT-information. |
| Första/sista | 1994-02-17 till 2026-11-02 |
| Publiceringsfördröjning | publication_date är dagen då dokumentet blev offentligt i FR. Normalt är det ca 2–7 dagar efter signing_date (stickprov: 2018-03-08 → 2018-03-15, 2025-04-02 → 2025-04-07). Använd publication_date som PIT. signing_date finns i 281 av 282 rader. |
| Revideringar | FR-dokument ändras inte i efterhand. Rättelser publiceras som egna dokument. Sökindexet kan däremot ändras, så frågan bör fryses med hash. |
| Luckor | API:ts fulltextsökning ger inget före 1994 (de första träffarna är från 1994). Frågan fångar även **liberaliserande** proklamationer, till exempel GSP, AGOA, Andean och FTA-genomföranden. En riktningsregel måste därför förregistreras: till exempel titel med "Adjusting Imports", "Imposing Duties", "Positive Adjustment", "Reciprocal Tariff", "Section 203/232/301" eller "Increase", mot "Duty-Free", "Beneficiary", "Implement ... Agreement" och "Normal Trade Relations". Section 301-tullarna mot Kina 2018–2019 beslutades av USTR och syns **inte** här, se F2. |
| Licens/åtkomst | public domain, **ja** |
| sha256 | 95a8a09bec17288a10cd2c070d0fa26fb16e3dcade489704f3e231e9b5e6afcb |

## Kandidat F2: Federal Register, USTR-notiser om Section 301
| Fält | Värde |
|---|---|
| URL | https://www.federalregister.gov/api/v1/documents.json?conditions%5Bagencies%5D%5B%5D=trade-representative-office-of-united-states&conditions%5Bterm%5D=%22Section+301%22 |
| Fil | `fr_ustr_301.csv`, 456 rader, samma kolumner som F1 (signing_date saknas i alla rader) |
| Frekvens | händelser med dagsdatum |
| Första/sista | 1994-01-03 till 2026-12-16 |
| Publiceringsfördröjning | PIT = publication_date. Beslutet tillkännages ofta före FR-publiceringen. |
| Revideringar | som F1 |
| Luckor | Mycket brus: kommentarsförfaranden, undantagsprocedurer och förlängningar (stickprov 2018: "Request for Comments", "Procedures To Consider Requests for Exclusion"). Bara titlar av typen "Notice of Action" och "Notice of Modification of Section 301 Action" är faktiska tullbeslut. En titelregel måste förregistreras. Inget finns före 1994. |
| Åtkomst | **ja** |
| sha256 | 715533c58ec2932b428d665ecd7c7e48a47c1eeccbb3f9f0a6c3600d786293c5 |

## Kandidat F3: Federal Register, "Section 232" + "Trade Expansion Act" (alla myndigheter)
| Fält | Värde |
|---|---|
| URL | https://www.federalregister.gov/api/v1/documents.json?conditions%5Bterm%5D=%22Section+232%22+%22Trade+Expansion+Act%22 |
| Fil | `fr_sec232.csv`, 472 rader: Notice 365, Presidential Document 74, Rule 22, Proposed Rule 9, Uncategorized 2 |
| Frekvens / första / sista | händelser med dagsdatum, 1994-04-12 till 2026-12-21 |
| Luckor | Domineras av utredningar och undantagsnotiser (168 träffar 2026). Presidentdokumenten överlappar med F1. Lägre värde än F1+F2. |
| Åtkomst | **ja** |
| sha256 | 85a103a64b755d36fafec2d549d75cef4d599e62597273c7a3b4632983668813 |

## Kandidat F4: genomsnittlig tullsats, USITC 1891–2025 och HSUS 1821–1895 (spegel)
| Fält | Värde |
|---|---|
| Källa | USITC, "U.S. imports for consumption, duties collected, and ratio of duties to value, 1891-2025" (Table 1, mars 2026), och Historical Statistics of the US, serierna U 207-212. Tredjepartsspegel: github.com/datasets/us-average-tariff-rate. USITC-PDF:en har hämtats via Internet Archive. Raderna för 1821–1895 är **handtranskriberade** av spegelns författare. |
| URL | https://raw.githubusercontent.com/datasets/us-average-tariff-rate/main/data/tariff-rate-by-period.csv (samt `tariff-rate.csv`, `tariff-rate-since-1821.csv`, `tariff-rate-1821-1895.csv` och `datapackage.json`). Original: https://www.usitc.gov/documents/dataweb/ave_table.pdf (ej tillåten värd) |
| Filer | `usitc_tariff-rate-by-period.csv` (137 rader. Kolumner: year, period, tariff_law, duties_to_total_pct, duties_to_dutiable_pct, duty_free_share_pct, total/dutiable/duty_free_imports_thousand_usd, duties_collected_thousand_usd), `usitc_tariff-rate.csv` (135), `usitc_tariff-rate-since-1821.csv` (205), `usitc_tariff-rate-1821-1895.csv` (75), `usitc_datapackage.json` |
| Frekvens | **årlig**: budgetår fram till 1918 (som slutar 30 juni, före 1843 30 sept), kalenderår från 1919. 1930 är delat vid 1930-06-17/18 och 1918 har en halvårsbrygga. **Får inte göras om till dagliga värden.** |
| Första/sista | 1821 till 2025 |
| Publiceringsfördröjning | Årsstatistiken blev känd först efter årets slut, den exakta fördröjningen per år är overifierad. Försiktig PIT: värdet för år t används tidigast från 1 juli år t+1. |
| Revideringar | USITC ger ut nya utgåvor (den här är från mars 2026) och senare år kan revideras. Vintage saknas. HSUS 1975 är statisk. |
| Luckor | Det är ett **intäktsförhållande**, inte en tullsats (jfr Muses invändning). Det rör sig med importens sammansättning, med priserna (specifika tullar väger tyngre vid deflation, t.ex. 1931–33) och med prohibitiva tullar (varor som inte importeras syns inte). Före 1993 är tullpliktigt värde överskattat (HTSUS 9802). Källan byter 1891 (beräknade respektive uppburna tullar). Kolumnen tariff_law är en lagregim per år, men lagbytena är samma händelser som F-listan (risk för dubbelräkning, se nedan). |
| Licens/åtkomst | US-PD, **ja** (via spegel) |
| sha256 | by-period 2f2ee7f7633b7a75a72b6489af245813d477f1e911e01054bada52d366eb1961; tariff-rate a260e2ecb6839b319ade90499badacf509ac1c9856de0b58a60effa3eef3cb06; since-1821 3e0404421bfafd43300e39a1da2f7871e7a3788b3c5815bd01b418a4df020096; 1821-1895 86250466aed0b197c8468dac7f989cd85aa5bcc6db67b2116ddac53cc57c2420; datapackage 53cb54823d0844ba63ab3b77adb8a095b7aa4c16f854e168ff175b7cb0899514 |

## Kandidat F5: NBER Macrohistory, tullintäkter per månad (m15001) och total import per månad (m07028)
| Fält | Värde |
|---|---|
| URL | https://fred.stlouisfed.org/graph/fredgraph.csv?id=M15001USM144NNBR och https://fred.stlouisfed.org/graph/fredgraph.csv?id=M07028USM144NNBR |
| Filer | `M15001USM144NNBR.csv` ("Federal Budget Receipts, Customs", mn USD, 1054 rader), `M07028USM144NNBR.csv` ("Total Imports, Free And Dutiable", mn USD, 1240 rader). Kolumner: observation_date och värde. |
| Frekvens | **månadsvis** |
| Första/sista | m15001: 1871-07 till 1959-04. m07028: 1866-07 till 1969-10. Inga hål i datumföljden och inga tomma värden. |
| Publiceringsfördröjning | Ursprungskällorna var samtida: Treasurys Monthly Summary of Commerce and Finance (från 1875) och Daily Treasury Statements (från 1895), enligt FRED:s anteckning. Exakt fördröjning är overifierad. Försiktig PIT: månad t är känd från slutet av månad t+1 (imports kanske t+2). NBER:s sammanställning gjordes i efterhand, men den återger publicerade tal. |
| Revideringar | statiskt arkiv (FRED dateModified 2012). Inga vintages. |
| Luckor | Tullkvoten (m15001/m07028) har samma sammansättnings- och prisproblem som F4. Tullar uppbärs vid förtullning och import registreras vid ankomst, så kvoten kan förskjutas en månad mellan täljare och nämnare. Bokföringsbyte februari 1954. Sampling av småsändningar från 1953–54. Täcker 1930 men inte 1971 eller senare (m15001 slutar 1959). |
| Licens/åtkomst | NBER (citering krävs), **ja** |
| sha256 | m15001 15bf2be6f95eebe9fb7c10355674f8fd011f2497bdf95248f03af371d3887fdc; m07028 e179ead1d5add415c874643d30dc4e8271e956285b77d3fcd22b0e07ea4a7bdd |

## Kandidat F6: BEA NIPA, tullintäkter (B235RC) och varuimport (A255RC)
| Fält | Värde |
|---|---|
| URL | https://fred.stlouisfed.org/graph/fredgraph.csv?id=B235RC1Q027SBEA, ...?id=B235RC1A027NBEA, ...?id=A255RC1Q027SBEA och ...?id=A255RC1A027NBEA |
| Filer | B235RC1Q027SBEA (kvartal, mdr USD SAAR, 1959Q1–2026Q3), B235RC1A027NBEA (år, 1929–2025), A255RC1Q027SBEA (varuimport, kvartal, 1947Q1–2026Q3) och A255RC1A027NBEA (år, 1929–2025) |
| Frekvens | **kvartal och år** |
| Publiceringsfördröjning | Kvartal: förstaskattningen kommer ca en månad efter kvartalets slut (FRED dateModified 2026-10-29 för 2026Q3). Detta är overifierat per vintage. |
| Revideringar | Ja: årliga uppdateringar (normalt i september) och omfattande revideringar. **Vintage kan inte nås** (ALFRED nekas, och api.stlouisfed.org kräver nyckel). Med nuvarande nedladdning blir det revideringsläckage om värdet används som PIT. |
| Luckor | Intäktsförhållande (Muses invändning). B235 finns som kvartalsserie först från 1959. Täcker 1971, 2018–19 och 2025, men inte 1930 på kvartalsnivå. |
| Åtkomst | **ja** (via FRED) |
| sha256 | B235Q 2f5dbd0baf2b886f79b1a7509c3ca6749bc57af33b0a2b11da18f5387650482d; B235A fbc5229fa6dc7b542a0ec9c522d7e0b09aee7c5bb0f50d9a0ed0709126cad6e1; A255Q 943189c5c45f1a49efc5dfb75b2c580e50fb65c5d0aa50bd6cd0033b303156cf; A255A d09efd620f16da0165d6fcb9621a28e432f7d3e657343f0510411a6c1b4772ba |

## Kandidat F7: EPU, kategoriindex för handelspolitik (EPUTRADE, Baker–Bloom–Davis)
| Fält | Värde |
|---|---|
| URL | https://fred.stlouisfed.org/graph/fredgraph.csv?id=EPUTRADE |
| Fil | `EPUTRADE.csv`, 502 rader |
| Frekvens | **månadsvis** |
| Första/sista | 1985-01 till 2026-10 |
| Publiceringsfördröjning | Uppdateras i början av månaden efter. Senaste obs är 2026-10 per 2026-12-22 (FRED dateModified 2026-11-30), alltså ca 1–2 månader. |
| Revideringar | Bygger på Access World News (över 2 000 tidningar), vars tidningsurval ändras. Revideringar är sannolika men overifierade, och vintage kan inte nås (ALFRED nekas). |
| Luckor | Nyhetsbaserat. Led 2-risk: både F-listan (skriven ur minnet av uppmärksammade händelser) och EPU drivs av nyhetsgenomslag, så måttet mäter uppmärksamhet och osäkerhet snarare än handling. |
| Åtkomst | **ja** |
| sha256 | fd6a753ba549d89f7b79db81dc96dd990198de96687d0f365095ba7cd6bb794e |

## Kandidat F8: kinesiskt TPU-index från fastlandstidningar (Davis–Liu–Sheng)
| Fält | Värde |
|---|---|
| URL | https://fred.stlouisfed.org/graph/fredgraph.csv?id=CHNMAINLANDTPU |
| Fil | `CHNMAINLANDTPU.csv`, 323 rader, månadsvis, 2000-01 till 2026-11 |
| Fördröjning/revidering | dateModified 2026-12-09. Revideringar overifierade. Originalet går enligt FRED:s anteckning tillbaka till 1949 (policyuncertainty.com, ej tillåten värd), men FRED-serien börjar 2000. |
| Luckor | Speglar kinesiska tidningar (Renmin och Guangming Daily). Nyhetsbaserat och partiellt (Kinaperspektiv). |
| Åtkomst | **ja** |
| sha256 | 0be12898fb2d5443183499f51378cb8aadff9007062af50296253863b6e8fd4b |

## Kandidat F9: varuimport efter tullunderlag från hela världen (IMP0004, Census)
| Fält | Värde |
|---|---|
| URL | https://fred.stlouisfed.org/graph/fredgraph.csv?id=IMP0004 |
| Fil | `IMP0004.csv`, månadsvis, 1989-01 till 2026-10 (dateModified 2026-12-08) |
| Bedömning | Inget mått på politik, bara en möjlig nämnare. Importvolym reagerar också på konjunkturen. |
| sha256 | 5d1bde9d88abc284c8c16a9a829ece171100dcdb4d38e16a988167385b46198f |

## Kandidat F10: EMV-trackern för handelspolitik (EMVTRADEPOLEMV) – **underkänd**
| Fält | Värde |
|---|---|
| URL | https://fred.stlouisfed.org/graph/fredgraph.csv?id=EMVTRADEPOLEMV |
| Fil | `EMVTRADEPOLEMV.csv`, månadsvis, 1985-01 till 2026-11 |
| Skäl | Enligt FRED:s anteckning "moves with the VIX and with the realized volatility of returns on the S&P 500", och artiklarna urvalsfiltreras på börsord. Måttet är alltså byggt med hjälp av börsdata, vilket bryter mot led 2 i briefen. |
| sha256 | 884f346b588afd7b77a874fa2e91d6df81bf886f705543e154514da774fc36b2 |

## Kandidater som inte nås från containern
| Kandidat | Frekvens / täckning | Åtkomst | Förslag |
|---|---|---|---|
| Trade Policy Uncertainty, Caldara m.fl. (matteoiacoviello.com/tpu.htm, spegel på minneapolisfed.org) | månadsvis från 1960, daglig från 1985 (enligt källsidorna via websök). Preliminärt och reviderbart när tidningar läggs till. | nej, värden står inte på tillåtlistan. Ingen GitHub-spegel hittades. | Ägaren laddar upp månads- och dagsfilerna till Drive med nedladdningsdatum. Nyhetsbaserat, samma led 2-risk som F7. |
| Daily Treasury Statement, insättningar "Customs and Certain Excise Taxes" (fiscaldata.treasury.gov) | daglig (maskinläsbar från ca 2005, overifierat) | nej, värden står inte på tillåtlistan | Värdefull realiserad daglig flödesserie (inte en omvandling från månadsdata). Ägaren kan ladda ner CSV till Drive. |
| Monthly Treasury Statement, tullintäkter | månadsvis | nej (fiscaldata) | som ovan |
| Census intltrade API (calculated duties per HS, CAL_DUT_MO) | månadsvis, från ca 2013 (overifierat) | nås, men kräver gratis nyckel | Ägaren skaffar nyckel. Tullar per HS-kapitel med fast vikt kan avhjälpa sammansättningsproblemet. |
| Global Trade Alert (globaltradealert.org) | interventioner med datum, från nov 2008 (overifierat) | nej, och registrering krävs troligen | Uppladdning till Drive. Global täckning. |
| USITC DataWeb / HTS-arkiv (lagstadgade tullsatser) | per tulltaxeutgåva | nej | Satsbaserat mått i stället för intäktskvot. Tidsserie före 1989 är overifierad. |
| Federal Register 1936–1993 (govinfo-skanningar) | dagligen | nej (govinfo ej tillåten). FR-API:t täcker inte detta i fulltext. | Ingen spegel hittad. |

---

## Iakttagelser vid inventeringen (inte tester; redovisas för transparens)
- USITC-raderna för 1970–72 visar duties_to_total 6.5, 6.1 och 5.7 %. Nixons tilläggstull (aug–dec 1971) syns alltså **inte** i årskvoten. Årsupplösning kan inte fånga en åtgärd som varade i fyra månader. Det är en täckningsbegränsning för F4, inte ett testresultat.
- Kvoten 1931–33 steg samtidigt med deflation (specifika tullar). Spegelns README pekar på samma mekanism (Irwin 1998). Måttet kan alltså stiga utan ny politik.
- F1 innehåller presidentdokumenten för stål och aluminium 2018 (publicerade 2018-03-15 och 2018-03-28), 2019 och 2025 (t.ex. EO "Regulating Imports With a Reciprocal Tariff", publicerad 2025-04-07, signerad 2025-04-02). USTR:s Kinatullar 2018–19 finns bara i F2. F1 och F2 måste därför slås ihop för att täcka F-listan.

## Bedömning av tvåleds-oberoende mot F:s operationalisering
Led 1 = inte samma data som bygger statet. Led 2 = inte samma mekanism eller ledtid per definition, inte efterhandsberättelser och inte börsdata.

| Rang | Mått | Led 1 | Led 2 | Täcker F-händelser | Huvudrisk |
|---|---|---|---|---|---|
| 1 | **F1+F2 Federal Register: restriktiva tullbeslut** (presidentdokument + USTR-beslut enligt "Notice of Action/Modification", med en förregistrerad titelregel), PIT = publication_date | Ja: officiellt register, inte minneslistan | Ja: lagpublicering, ofta dagar till veckor efter tillkännagivandet. Andra datum än F-listan, ingen nyhetsräkning, inga kurser. | 2018–2019 och 2025 (8 av 10 aktiveringar). Kan också hitta falska negativa, t.ex. ståltullarna enligt Section 203 2002 (publicerade 2002-03-07) och 2025-02-07. | Händelseöverlapp med F-listan är avsiktlig (det är fenomenet), men titelregeln måste frysas innan den körs mot F. Täckningen börjar 1994. |
| 2 | **F4 USITC/HSUS genomsnittlig tull** (duties/dutiable och duties/total) | Ja | Ja: realiserad uppbörd | 1930 (delat 1930-06-17/18), 2018–19 och 2025. **Missar 1971** (årsupplösning). | Årsdata, intäktskvot (sammansättning och deflation), handtranskribering 1821–1895, tredjepartsspegel. Kolumnen tariff_law får inte användas, eftersom den är samma lagbytes-händelser som F-listan (dubbelräkning). |
| 3 | **F5 NBER: månatlig tullintäkt ÷ total import** 1871–1959 | Ja | Ja | 1930 med månadsupplösning | Intäktskvot, eventuell månadsförskjutning mellan täljare och nämnare, ingen vintage (men statisk). Härledningen (kvot, glidande fönster) måste förregistreras. |
| 4 | **F6 BEA: tullintäkt ÷ varuimport**, kvartal från 1959 och år från 1929 | Ja | Ja | 1971 (möjligen svagt), 2018–19 och 2025 | Revideringsläckage: bara senaste vintage kan hämtas. Kräver ALFRED eller FRED-nyckel för PIT. |
| 5 | **F7 EPUTRADE** månadsvis från 1985 | Ja | Delvis: nyhetsgenomslag ligger nära hur F-listan valdes (salienta händelser ur minnet) | 2018–19 och 2025 | Mäter osäkerhet och uppmärksamhet, inte handling. Revideringar okända. |
| 6 | F8 CHNMAINLANDTPU från 2000 | Ja | Delvis (nyheter) | 2018–19 och 2025 (Kina) | Partiellt perspektiv |
| 7 | F3 bred Section 232-sökning | Ja | Ja | 2018 och framåt | Brus. Överlappar med F1. |
| – | F9 IMP0004 | Ja | – | – | Inte ett politikmått (bara nämnare) |
| underkänd | F10 EMVTRADEPOLEMV | Ja | **Nej** (VIX/S&P-skalning) | – | Bryter mot briefens börsregel |

Rekommendation inför förregistreringen: använd F1+F2 som **dagligt händelsemått** från 1994 och F4 plus F5 som **årlig och månatlig realiserad tullbelastning** med ärlig frekvens. Pröva varje mått bara på F:s aktiveringsdagar mot sin egen period. Årsvärdet för året med aktiveringen används, med PIT-fördröjning, och skrivs aldrig ut på enskilda dagar. F6 får användas först när vintage finns. Be ägaren om TPU-filerna, DTS tull per dag och en Census-nyckel om satsbaserad eller daglig realiserad belastning önskas.
