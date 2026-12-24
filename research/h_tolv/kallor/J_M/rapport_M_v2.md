# M, tillägg efter Brunnermeier, Palia, Sastry och Sims (AER 2021)

**Svar: M kan få ett grovt tal. 0,2 procentenheter lägre BNP på fyra kvartal per procentenhet dos, spann 0,04–0,6, etikett GROV.** Talet gäller bara priset på kort finansiering. Belåning, haircuts och tvångsförsäljning mäts fortfarande inte. `dos_M.csv` är oförändrad. (pe = procentenheter)

## 1. Vad källan visar
En modell med styrränta, kreditgapet GZ och krediter samtidigt, januari 1973 till juni 2015. ES är eurodollarräntan minus statsskuldväxeln, tre månader. Stöten heter "ES (stress 2)". Avläst ur vektorgrafiken i figur 5, s. 1865 (pdf-sida 21).

| | Median | 68 % | 90 % |
|---|---|---|---|
| Stöten: ES, första månaden | +0,176 pe | 0,167 till 0,185 | 0,160 till 0,191 |
| Industriproduktion, månad 12 | −0,147 % | −0,252 till −0,051 | −0,319 till +0,004 |
| Samma, per pe ES | −0,83 % | −1,43 till −0,29 | −1,81 till +0,03 |

BNP finns inte i huvudmodellen. GZ-stöten är starkare: −2,4 % per pe GZ. Författarna är försiktiga: "a modestly significant short-term output contraction" (s. 1864). Mönstren "seem to fit" att ES är *bankernas* kreditstress och GZ en störning *utanför* bankerna (s. 1860). Det är tvärtom mot katalogens beskrivning av M.

## 2. Från källans tal till dosen
| Steg | Tal | Spann | Underlag |
|---|---|---|---|
| 1. Industriproduktion per pe ny ES-stöt | 0,83 % | 0,15–1,60 | figur 5 |
| 2. Samma per pe av gapets *nivå*, bara ES-stötarnas del | 0,35 % | 0,22–0,65 | egen räkning på figur 1–4 och tabell 4 |
| 3. BNP per procent industriproduktion | 0,39 | 0,21–0,53 | NY Fed, Current Issues 15:7, diagram 3, s. 7. Lägst: SR 615, s. 35–36. Högst: Stock och Watson 2012, s. 101 |
| 4. ES-dos per pe egen dos | 1,80 | 0,61–2,94 | FRED 1979–2016, samma dosregel på båda |

0,35 × 0,39 × 1,80 = 0,25. Med alla spann ihopräknade 0,24 (0,04–0,58), avrundat 0,2 (0,04–0,6). Risken för fel tecken är ungefär 6 %. Formen på spridningen i steg 2–4 är eget antagande.

**Varför steg 2:** dosen är en nivå, inte en ny stöt. Enligt källans figurer kommer 38 % av gapets rörelser från ES-stötar och 50 % från penningpolitiken (B). Bara den första delen räknas. Utan steg 2 blir talet 0,5 (0,09–1,2), men då räknas B två gånger.

**Är dosen lik ES?** I rörelse ja: korrelationen är 0,86 i nivå och 0,85 med samma dosregel. I skala nej: en pe dos har motsvarat mellan 0,6 och 2,9 pe ES. Därför GROV och inte HARLEDD. Per period blir talet 0,1–0,25 fram till 2007, 0,57 för 2008–10 och 0,02 för 2011–15.

## 3. Utöver C, och före och efter 1984
- **Utöver GZ: ja, i källan.** Stötarna är oberoende. GZ stiger högst 0,017 pe efter en ES-stöt, så högst ungefär en fjärdedel av effekten kan gå den vägen.
- **Före och efter 1984: inte visat var för sig.** Modellen har samma samband hela vägen, och egna samband per period passar sämre (tabell 3, s. 1856). Men stötarna var stora 1973–82 och 2008–10 och små däremellan (tabell 4, s. 1863). Det kan förklara varför gapet slutade förutsäga BNP efter 1984.
- **Stock och Watson 2012 talar emot.** TED-stöten och EBP-stöten har korrelationen 0,84 (s. 114), så deras metod skiljer inte M från C. De räknar dock de två som mått på samma sorts stöt (s. 110), och citatet på s. 119 gäller osäkerhet mot likviditet, inte TED mot EBP. TED förklarar inget av BNP 1984–2007 (R² −0,08), men det gör inte EBP heller (−0,09, s. 112).
- **Vägt:** en studie skiljer M från C, en annan kan inte. Det räcker till en storleksordning med överskottsregeln, inte till addition.

## 4. Regel och gränser
- **Regel, samma dag:** max(0, 0,2 × dos_M − det största av C:s, K:s och J:s effekt). B dras inte av en gång till. Före 1973-04-15 saknas C: visa M brutto, märkt "överlapp ej prövat".
- **Före 1973 och efter juni 2015** är talet en framskrivning. Kanalen "almost completely shuts down" efter 2009 (s. 1864), så talet kan vara för högt i dag.
- **Detta kan fälla talet:** ska M mäta *icke-bankers belåning* är svaret fortfarande SAKNAS.

## 5. Dosens luckor
45 dagar räcker. Bara 61 dagar är äldre (2006, 2023 och 2024). Över luckor på 30–45 dagar rörde sig dosen som mest 0,18 pe.

Ingen tätare serie mäter samma sak. Kortare löptider, finansbolag, ABCP och lägre betyg låg på samma sida om noll som dagens dos bara 75–85 % av dagarna 2011–2026. Finansbolagen (`DCPF3M`) följer ES bäst men saknar ränta 27 mars till 6 maj 2020, så dosen hade stått kvar på 2,35 pe i sex veckor. Därför inget byte och ingen ny skarv.

## 6. Rättat och tillagt
- **Friedman och Kuttner är inte längre ett skäl.** Deras "default risk" är ett gap mellan certifikat, inte C.
- **Goldberg 2020 (FEDS Note):** 25,5 % lägre kapacitet hos värdepappershandlarna har följts av 0,4 pe högre arbetslöshet, omkring 0,3 pe BNP per 10 % (två till ett, San Francisco Fed 2014-12). Det mäter M bättre, men serien slutar i april 2020.
- **`prov_M_v2.csv`:** nettoandel handlare som stramat åt haircuts och andra villkor mot hedgefonder (Feds enkät SCOOS), 61 kvartal 2011–2026. Väntat tecken plus, mot dosens *förändring*.
- **Studier som saknades,** alla utan BNP-effekt per enhet kort finansiering: FEDS 154 (1991), 2008-43, 2012-02, 2012-24, 2012-82, 2013-50 och 2022-034, SR 346, 615 och 982, Chicago Fed 92-17, Dallas Fed 1101, Stock och Watson 2001.

**Kunde inte kontrolleras:** artikelns bilaga (kvartalsmodeller med BNP), effekten efter juni 2015, och hur stor del av *certifikatgapet* som är ES-stötar. Skript och källor ligger i `M_v2/`. Inget är jämfört med BNP-utfall, recessioner, kriser, börskurser eller andra tillstånd.
