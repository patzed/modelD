# MODELLD-DAGLIG-001: resultat (2026-12-17)

**Författare:** Claude. Reglerna valdes av Patrik. Förregistrering inklusive tillägg A: sha256 `cf56ccceeea34c20f21bfb389cdc127fbc0f4d7521e421d20e014a4a9291330d`. Tillägget och koden låstes före körningen på de riktiga faserna. Bara aktiedelen testas, med statsskuldväxlar (RF) som alternativ och 0,1 % per byte, 1956-02 till 2026-10. **Ingen ändring av Modell D har gjorts.**

## Dom
| | V (dagligt lager, 25 %) | B (dagens regel) | Köp och behåll | V på slumpade faser |
|---|---|---|---|---|
| Årlig avkastning | 11,6 % | 8,6 % | 10,8 % | 10,6 % |
| Maximalt fall | −53,7 % | **−39,3 %** | −54,6 % | −49,4 % |
| Antal byten | 98 | 59 | 0 | 94 |

- **H7 (V mot B): OAVGJORT.** ΣD = +1,69 (log), KI 90 % för medelvärdet [+0,006; +0,115], men V:s maximala fall är 14 procentenheter sämre än B:s. Kravet var högst 3.
- **H8 (V mot köp-och-behåll): OAVGJORT.** Avkastningen är högre (+0,8 pp/år), men det maximala fallet är bara 0,8 procentenheter bättre. Kravet var 5.
- På slumpade faser klarar samma lager båda kraven. Med riktiga faser ger det högre avkastning men sämre skydd än med slumpade faser.

## Varför: regel c tar bort exiten
Regel c (köp tillbaka vid 99 % av exitnivån efter en dipp under den) utlöstes i 20 av 29 perioder, ofta inom dagar. Ett dagsfall på 1 % följt av en återhämtning är vardag, så V blir i praktiken nästan alltid investerad. I de stora fallen gav det upprepade byten där stop loss slog till: **2000–01 gav D = −0,32 (fem stop loss)** och **2008 gav −0,12 (tre stop loss)**. Lagret fungerar alltså som köp-och-behåll med extra bytesavgifter i de fall där exiten behövs som mest.

Köpstoppet (a, 5 % över exit) gjorde det det var tänkt för: **1995–99 gav D = +0,65**, vilket täcker in falsklarmet. Rallyregeln (b, 25 %) utlöstes bara tre gånger: 1974, 2008 och 2022.

## Beskrivande: samma regler, kontrollerade vid månadsslut
| | Årlig avkastning | Maximalt fall | Byten |
|---|---|---|---|
| V vid månadsslut | **11,6 %** | **−40,1 %** | 76 |
| Samma på slumpade faser | 10,7 % | −50,9 % | 68 |

Kontrollerat vid månadsslut i stället för dagligen behåller regelpaketet avkastningen men nästan hela B:s skydd. Det slår köp-och-behåll på både avkastning och maximalt fall, och de slumpade faserna på båda. Månadsdipparna är för få och för stora för att regel c ska slå till på brus. **Det här var inte huvudhypotesen.** Det är beskrivande och upptäcktes efter körningen, så det behöver en ny förregistrering och helst ett prov utanför urvalet (Modell D:s faser finns inte före 1955, så framåtspårning eller andra länders data) innan det kan räknas som ett fynd.

## Läget nu
V gick in igen redan 2025-05-07 via regel c, en vecka efter exiten i maj 2025, och står fortfarande i aktier. B (dagens regel) står utanför aktier sedan dess.

## Slutsats
Ett dagligt lager med en köpgräns på 1 % under exit fungerar inte. Gränsen ligger inom det dagliga bruset. Köpstoppet ovanför exit fungerar som tänkt mot falsklarm. Den lovande varianten är samma paket kontrollerat vid månadsslut, men det måste prövas på nytt.
