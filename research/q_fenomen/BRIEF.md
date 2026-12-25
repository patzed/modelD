# Gemensamt uppdrag: oberoende fenomenmått för stateväljaren (QUORUM, Q-STATE-SELECTOR-DAILY-1870-2026)

Kontext: Stateväljaren rankar dagligen 1870-01-01..2026-12-22 de mest relevanta "states". Ett state är ett tillstånd
(risk, obalans eller möjlighet) som ska väcka rätt specialistmodell. Det är INTE en köp-/säljsignal.
Ägarens princip (2026-12-22): varje state prövas mot det fenomen det påstår sig mäta, med ett OBEROENDE mått,
bara på aktivering, ALDRIG mot krisfönster, börsfall eller avkastning.
Oberoende i två led: (1) serien får inte vara samma data som bygger statet, (2) mekanismen/ledtiden får inte vara
definitionsmässigt densamma (t.ex. inget mått härlett ur krisberättelser i efterhand, inget mått byggt av börskurser).

Claudes fem familjer och hur de operationaliseras i dag (SEL-CLAUDE-1 v1.1):
- D geopolitisk eskalering: score 2^(-dagar/28) från senaste händelse i en fryst lista skriven ur minnet:
  1950-06-26 Korea, 1962-10-23 Kuba, 1973-10-08 Yom Kippur, 1973-10-17 oljeembargo, 1979-11-05 Iran-ambassaden,
  1990-08-02 Kuwait, 2001-09-17 (11 sep), 2003-03-20 Irak, 2014-03-03 Krim, 2022-02-24 Ukraina, 2023-10-09 Hamas.
  Nollställs av avspänning: 1953-07-27, 1962-10-29, 1973-10-22, 1991-01-17. Känd från 1950-01-01, annars UNKNOWN.
- F handelspolitisk chock: samma regel, lista: 1930-06-17 Smoot-Hawley, 1971-08-16 Nixon-tull, 2018-03-01, 2018-03-22,
  2018-06-15, 2018-09-17, 2019-05-06, 2019-08-01, 2019-08-23, 2025-04-03. Av: 2018-12-03, 2019-10-11, 2019-12-13,
  2025-04-09, 2025-05-12. Känd från 1930-01-01.
- A_fysisk (pandemi, fysisk väckning): fallsiffror (JHU CSSE, WHO SARS, ebola 2014, OWID mpox). HIGH när C>=500,
  fördubblingstid <=7 d, >=5 områden utanför ursprung, D/C>=1 %; hålls tills fördubblingstid >28 d.
  HIGH bara SARS 2003-03-27 (2 dagar) och COVID från 2020-02-21. UNKNOWN utanför episodfönster.
- TECH teknisk adoption: ingen operationalisering, UNKNOWN alla dagar.
- INST institutionell mekanism (t.ex. regim-/regeländringar: guldmyntfot, Bretton Woods, centralbanksmandat,
  börsstängningar, kapitalkontroller, bankmoratorier, Basel, QE-start): ingen operationalisering, UNKNOWN alla dagar.

Regler:
- Bara gratis, daterade källor. Inga nya kostnader. Inga direkta GDELT-anrop.
- Inga nya pandemispecialisttester (A: bara fenomenmått för statets väckning, ingen exit/återinträde).
- Års- och månadsdata får INTE göras om till dagliga mätningar: ange frekvens ärligt.
- Ange för varje källa: namn, exakt URL (helst direkt nedladdning), frekvens, första datum, publiceringsfördröjning
  (när värdet för period t blev känt), revideringar/vintage, luckor, licens/åtkomst, och om den nås från denna
  container (nätverket tillåter bara vissa värdar, se nedan). Testa åtkomst med curl om värden är tillåten.
- Om värden INTE är tillåten: ange det; föreslå om ägaren kan ladda upp filen till Drive eller om det finns en spegel på
  en tillåten värd (t.ex. raw.githubusercontent.com, FRED, fraser.stlouisfed.org).
- Hitta inte på URL:er eller siffror. Om du inte kunnat verifiera något, skriv "overifierat".

Tillåtna värdar (övriga nekas): github.com, raw.githubusercontent.com, codeload.github.com, objects.githubusercontent.com,
pypi.org, files.pythonhosted.org, registry.npmjs.org, *.googleapis.com, *.amazonaws.com, api.stlouisfed.org,
fred.stlouisfed.org, fraser.stlouisfed.org, markets.newyorkfed.org, www.federalreserve.gov, home.treasury.gov,
www.federalregister.gov, api.census.gov, www.bea.gov, www.who.int, www.riksbank.se, www.bankofengland.co.uk,
www.fdic.gov, banks.data.fdic.gov, mba.tuck.dartmouth.edu, content.guardianapis.com (kräver nyckel, troligen ej),
asafmanela.github.io, asaf.manela.org (Manela-Moreira NVIX), query1.finance.yahoo.com, cdn.cboe.com, www.multpl.com.
WebSearch/WebFetch (via web-fetch-verktyget om det finns) får användas för att hitta och läsa källsidor.
