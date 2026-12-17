# MODELLD-REENTRY-001: resultat (2026-12-17)

**Författare:** Claude. Förregistrering sha256 `327965e21a2cdbd00fe2aeb32c3cc809bf6bf26fbe380a9ef01947032e38adde`. Koden låstes före körningen och röktestades bara med en slumpad AR-serie. Egna beräkningar. **Ingen ändring av Modell D har gjorts.**

## Dom
29 avslutade Spricka-perioder 1957–2023.

| | Värde |
|---|---|
| G (summa log-överavkastning av tidigare återinträde) | +0,20 |
| p (förskjutning av AR, 1 122 förskjutningar) | **0,80** |
| Perioder där AR-signalen ändrade återinträdet | 5 av 29 (positiv effekt i 4) |
| **Dom H6** | **OAVGJORT** |

AR-regeln ("flocken lugnar sig") gjorde återinträdet tidigare 1966, 1999, 2019 och 2023 och tjänade på det (+0,20 i log). Men en AR-serie som förskjutits slumpmässigt gör det oftare och tjänar mer: p = 0,80. Röktestet visade samma sak, eftersom en slumpad AR gav G = +0,94. **Nästan vilket tidigare återinträde som helst efter ett fall på 10 % har lönat sig.** AR har ingen egen förmåga att välja rätt tidpunkt.

## Det viktiga beskrivande fyndet: Modell D går in för tidigt, inte för sent
Fasmaskinen lämnar "Spricka" mitt i flera björnmarknader i flera steg. Fasen hade 29 perioder på 70 år, ofta bara 2–5 månader långa. Backtestens faktiska allokering (w·lev) bekräftar det:

- **2008:** ut i december 2007, **in igen juni–augusti 2008** (aktier + guld, 1,5×), ut i september och in i februari 2009. Det sista återinträdet låg en månad före botten och var bra.
- **2001–02:** in juni–augusti 2001 och sedan **aktier + obligationer med 1,5× hela 2002** ned till botten i oktober 2002.
- **1969–70:** fasen släppte i september 1969, åtta månader före botten i maj 1970.

Att återinträdet kommer sent är ett mindre problem: 11 månader efter botten 2022 (+18 % missat) och 18 månader 2018–20, där coronafallet låg emellan.

Fasserien visar två mekanismer:
1. **"Läkning börjar" utlöses mitt i fallet.** 2001 (maj) och 2008 (maj) släppte fasen när Baa−10y hade fallit 0,2 pp från toppen och T-bill-räntan hade sänkts ≥ 1 pp. Båda kan ske medan björnmarknaden fortsätter, och fasen återgick till "Spricka" några månader senare.
2. **Stacken låser ute ett nytt larm.** I januari 2002 blev läkningen bekräftad. Kreditsprickan fanns kvar (crack = 1), men stacken hade sjunkit till 2 när räntorna sänktes och CAPE föll. Fasen kan då inte gå tillbaka till "Spricka", eftersom det kräver en stack ≥ 3, och modellen låg i aktier med 1,5× genom det andra benet. Samma sak gäller 1969: bekräftad läkning i september, sedan "Förvarning" fram till botten.

## Slutsats
H6 är oavgjord. AR tillför ingen tidpunktsinformation utöver slumpen. Den användbara lärdomen gäller Modell D: **risken ligger i att den går in för tidigt i björnmarknader med flera ben**, inte i att den går in för sent. Ett förregistrerat test av ett hårdare krav för "Läkning börjar" är nästa naturliga steg. Ett exempel är att även kräva att aktiemarknaden har stigit en viss sträcka från botten under perioden. Det ska prövas mot hela portföljen, med bytesavgifter, och inte bara mot aktiedelen.

## Läget nu
Den pågående perioden startade i april 2025. p_AR ligger på 0,002 och har som högst varit 0,64 under perioden. Det har inte funnits någon panik att lugna sig från, och marknaden har inte fallit 10 % vid något månadsslut (som mest −8,3 % i april 2025).
