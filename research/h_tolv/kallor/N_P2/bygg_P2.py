# Bygger dos_P2.csv (axlarna P2 = förbättring och P2N = försämring) ur raw/. Körs: python3 -I bygg_P2.py
#
# Index = V-Dem version 16, v2x_polyarchy (valdemokrati, 0-1), USA.
# Dos  = årets ändring mot året före, i hundradelar av indexet. Uppgång ger dos på P2, nedgång på P2N.
# Noll = uppmätt: ingen ändring åt det hållet på minst 0,01. Gränsen 0,01 är V-Dems egen minsta årsändring för att en episod ska
#        kunna börja (ERT-definitionen, återgiven i Boese-Schlosser m.fl. 2026, fotnot 10).
# fran = sista dagen i den månad då utgåvan med mätåret släpptes (raw/vdem_utgivningsdatum.txt). Före de publika utgåvorna:
#        31 mars året efter, som ren konvention, och raden märks rekonstruerad.
# Alla värden kommer ur version 16. Bara 2025 är därför "som_publicerad"; övriga utgivna år är dagens värde på utgivningsdagen.
import os
import pandas as pd

BAS = os.path.dirname(os.path.abspath(__file__))
GRANS = 1.0            # hundradelar
FORSTA_UTGIVNA = 2016  # version 7 (maj 2017) är den första utgåva vars månad är belagd; första fullständiga utgåvan kom i januari 2016
UTGIVEN = {2016: '2017-05-31', 2017: '2018-04-30', 2018: '2019-04-30'}   # övriga år: 31 mars året efter
SENASTE = 2025         # version 16, släppt i mars 2026

v = pd.read_csv(os.path.join(BAS, 'raw', 'vdem16_usa_urval.csv')).set_index('year')['v2x_polyarchy']
rader = []
for ar in range(1968, SENASTE + 1):
    andring = round((v[ar] - v[ar - 1]) * 100, 1)
    klocka = 'som_publicerad' if ar == SENASTE else ('publicerad' if ar >= FORSTA_UTGIVNA else 'rekonstruerad')
    for axel, storlek in (('P2', andring), ('P2N', -andring)):
        rader.append(dict(axel=axel, fran=UTGIVEN.get(ar, f'{ar + 1}-03-31'), dos=storlek if storlek >= GRANS else 0.0, period_slut=f'{ar}-12-31', klocka=klocka))
d = pd.DataFrame(rader).sort_values(['axel', 'fran'])
d.to_csv(os.path.join(BAS, 'dos_P2.csv'), index=False)
for a, g in d.groupby('axel'):
    x = g[g.dos > 0]; print(a, 'rader', len(g), 'över noll', len(x)); print('  ', ', '.join(f'{p[:4]}: {y}' for p, y in zip(x.period_slut, x.dos)))
