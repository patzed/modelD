# MODELLD-EXIT-001: resultat (2026-12-16)

**Författare:** Claude. Förregistrering sha256 `25d48369aff9a0ab3d8108a3b52fba42a6874f21c526ce626dd4ba49d1bc9bcf`, och koden är låst före körningen. En implementationsdetalj lades till före analysen: exporten använder samma KPI-förbehandling som `scripts/build.mjs`, eftersom KPI för oktober 2025 aldrig publicerades. Modell D:s faser stämmer med de låsta besluten i `data/decisions.json`. Egna beräkningar. **Ingen ändring av Modell D har gjorts.**

## Dom
14 episoder ≥ 20 % från 1957 till 2022.

| | Värde |
|---|---|
| G = medel av U(Xᴱ) − U(X) | **−0,5 pp** |
| p (förskjutning av E, 803 förskjutningar) | 0,30 |
| Precision X / Xᴱ (episodstart inom 12 mån) | 33,8 % (77 larm) / 31,4 % (102 larm) |
| **Dom H5** | **STÖDS EJ** |

En utlösare från aktieflocken (Δξₙ ≥ P80) gav tidigare larm 2007 (10 månader före toppen i stället för 1 månad efter), 2018, 2021 och 1966. Det undvikta fallet blev ändå *mindre* 2007 och lika stort eller något större i övrigt. Ett tidigt larm betalar den uppgång som man går miste om, och det äter upp vinsten.

## Är Modell D:s aktieexit sen? (beskrivande)
| Topp | Fasen "Spricka" startar | Månader före toppen | Undviket fall |
|---|---|---|---|
| 1957 | 1957-01 | 6 | 11 % |
| 1962 | 1960-12 | ≥ 12 | 6 % |
| 1966 | 1966-05 | −3 | 14 % |
| 1968 | 1967-11 | ≥ 12 | 23 % |
| 1973 | 1973-09 | −8 | 42 % |
| 1981 | 1980-08 | ≥ 12 | 7 % |
| 1987 | 1986-08 | ≥ 12 | 13 % |
| 1990 | 1990-10 | −3 | 2 % |
| 1998 | 1997-07 | ≥ 12 | 2 % |
| 2000 | 1999-03 | ≥ 12 | 34 % |
| 2007 | 2007-11 | −1 | 52 % |
| 2018 | 2018-11 | −2 | 15 % |
| 2020 | 2019-02 | ≥ 12 | 19 % |
| 2022 | 2022-03 | −4 | 21 % |

- **Exiten är sen i 6 av 14 fall, men det kostar mindre än befarat.** Sena exits i långa björnmarknader (1973, 2007, 2022) undvek ändå 21–52 %. De svaga fallen är 1990 (exit efter botten nästan nådd, 2 %), 1998 (exit 12 mån före, 2 % netto) och 1962 (6 %).
- **Det är värderingsstacken som bär signalen, inte kreditsprickan.** Basfrekvensen är 24,2 % (andelen månader utanför episoder som följs av en episodstart inom 12 månader). Stack ≥ 3 ensam ger 32,5 % (197 mån). Med kreditsprickan, X, blir det 33,8 % (77 mån), alltså bara drygt en procentenhet mer. Kreditvillkoret gör främst att larmen blir färre, inte bättre. (Beräknat efter körningen, beskrivande.)
- **Tidiga larm har en egen kostnad.** I 7 fall var fasen igång redan 12 månader före toppen (1987, 1998, 2000 och 2020 bland dem). Måttet U räknar det som att man gick ur då och missade uppgången. Fasen var dock inte nödvändigtvis igång hela vägen till toppen: backtesten visar 0,75 i aktieexponering vid toppen 1987. U är alltså signalens mått, inte Modell D:s faktiska utfall.

## Läget nu
Fasen är "Spricka" (stack 4 i oktober, 2 i november, ingen akut kreditspricka). Δξₙ var ≥ P80 i maj–juli 2026 men inte längre.

## Slutsats
Hypotesen att aktieflockens egen utlösare gör Modell D:s exit bättre får inget stöd. Exitens svaghet ligger inte i långa björnmarknader utan i snabba fall och i för tidiga exits. Återinträdet är inte testat här. Läkningsregeln väntar på att Baa−10y ska falla 0,5 pp från toppen, och det är nästa naturliga fråga att förregistrera.
