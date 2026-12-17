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

Förklaringen syns i fördelningen av fasmaskinens tillstånd ("Läkning börjar" 34 månader, "Läkning bekräftad" 19). "Läkning börjar" kräver bara att Baa−10y har fallit 0,2 pp från toppen och att T-bill-räntan har sänkts ≥ 1 pp. Båda händer typiskt *mitt i* en björnmarknad, när centralbanken sänker räntan och spreadarna tillfälligt drar ihop sig.

## Slutsats
H6 är oavgjord. AR tillför ingen tidpunktsinformation utöver slumpen. Den användbara lärdomen gäller Modell D: **risken ligger i att den går in för tidigt i björnmarknader med flera ben**, inte i att den går in för sent. Ett förregistrerat test av ett hårdare krav för "Läkning börjar" är nästa naturliga steg. Ett exempel är att även kräva att aktiemarknaden har stigit en viss sträcka från botten under perioden. Det ska prövas mot hela portföljen, med bytesavgifter, och inte bara mot aktiedelen.

## Läget nu
Den pågående perioden startade i april 2025. p_AR ligger på 0,002 och har som högst varit 0,64 under perioden. Det har inte funnits någon panik att lugna sig från, och marknaden har inte fallit 10 % vid något månadsslut (som mest −8,3 % i april 2025).
