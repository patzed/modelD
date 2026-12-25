"""Räknar om källornas tal till effekt per enhet dos och kontrollerar att effekt_P5.json och effekt_P7.json stämmer. Körs: python3 -I omrakning.py
Talen ur källorna är avlästa för hand (sida och tabell i rapport.md). Allt annat räknas ur raw/."""
import json, pathlib
import numpy as np, pandas as pd
HAR = pathlib.Path(__file__).resolve().parent; RAW = HAR / 'raw'
f = lambda s: pd.read_csv(RAW / f'fred_{s}.csv', parse_dates=['observation_date']).set_index('observation_date').iloc[:, 0].astype(float)

# P5
andel = (f('DSPI').resample('QS').mean() / f('GDP')).loc['1980':'2019'].mean()                    # disponibel inkomst som andel av BNP
bas, se, tid, land = .194, .054, .084, .601                                                       # BIS WP 1098 tabell 2 s. 17: grund, medelfel, med tidseffekter, land för land
print(f'disponibel inkomst/BNP 1980-2019: {andel:.4f}')
print(f'P5 mitt {bas * andel:.3f}; medelfel x 1,28: {(bas - 1.28 * se) * andel:.3f} till {(bas + 1.28 * se) * andel:.3f}; tidseffekter {tid * andel:.3f}; land för land {land * andel:.3f}; BIS 645 (0,25) {.25 * andel:.3f}')
print(f'BIS 501 (USA): 10 procent lägre skuldtjänst = 4 x 0,23 = {4 * .23:.2f} pe på fyra kvartal; 1 pe av disponibel inkomst = {andel / 16.5:.3f} av hela privata sektorns skuldtjänst (BIS: 16,5 procent 1999-2013) -> {4 * .23 * andel / 16.5 / .10:.2f}')
print(f'Maki 2000 (USA): 0,020 (t 0,157) per kvartal -> {.02 * 4 * .67:.2f} pe BNP på fyra kvartal, 10-90 procent {(.02 - 1.28 * .02 / .157) * 4 * .67:.2f} till {(.02 + 1.28 * .02 / .157) * 4 * .67:.2f}, om konsumtionen är 0,67 av BNP')

# P7
t = pd.read_excel(RAW / 'quarterly_tfp.xlsx', sheet_name='quarterly', header=1); t = t[t['date'].astype(str).str.fullmatch(r'\d{4}:Q\d')]; a = pd.to_numeric(t['alpha']); ar = t['date'].str[:4].astype(int)
arb = 1 - a[ar >= 1970].mean(); arb2 = 1 - a[ar >= 2021].mean(); wz, wzse = .968, .274              # Wilson och Zhou, FRBSF WP 2026-23 tabell 1 kolumn 3
print(f'arbetets andel 1970-2026 {arb:.3f}, 2021-2026 {arb2:.3f}; P7 mitt {wz * arb:.3f} (med senaste andelen {wz * arb2:.3f}); medelfel x 1,28: {(wz - 1.28 * wzse) * arb:.2f} till {(wz + 1.28 * wzse) * arb:.2f}')
print(f'samma studie räknad per invandrare i arbetsför ålder: 0,678 (tabell D1) / 0,70 som arbetar (s. 14) = {.678 / .70:.2f} per arbetare')
print(f'Fed-modellen FEDS 2020-060 s. 10: sysselsättning -0,61 ger BNP -0,39 procent = {.39 / .61:.2f} per procent')
grad = f('LREM64TTUSM156S').loc['2021-03':'2024-03'].mean() / 100                                    # andel av 15-64 år som arbetar
h = pd.read_csv(RAW / 'hplfs_time_series.csv', usecols=['year', 'month', 'en16']); S = h.en16[h.year == 2025].mean() * 1000
for ar_, m, g in ((2025, -260e3, .15), (2025, -70e3, .15), (2026, -890e3, .21), (2026, -340e3, .16)):
    d = 100 * (1e6 - m) * .80 * grad / S; print(f'Brookings {ar_}: nettoinvandring {m / 1e6:+.2f} mot normalt 1 miljon, 80 procent i arbetsför ålder, {grad:.2f} av dem arbetar = {d:.2f} procent färre arbetare -> {g / d:.2f} pe BNP per procent')
e = (1.12 - .65) / 4; print(f'Dallas Fed-modellen, figur 9: BNP +0,21 efter fyra kvartal mot {e * sum(.875 ** k for k in range(4)):.2f}-{e * sum(.875 ** k for k in range(5)):.2f} procent fler -> {.21 / (e * sum(.875 ** k for k in range(5))):.2f}-{.21 / (e * sum(.875 ** k for k in range(4))):.2f}')

E = {o['axel']: o for fil in ('effekt_P5.json', 'effekt_P7.json') if (HAR / fil).exists() for o in json.loads((HAR / fil).read_text('utf8'))}
if E:
    assert abs(E['P5']['median'] - bas * andel) < .005 and abs(E['P5']['p90'] - land * andel) < .005 and E['P5']['p10'] == 0
    for x in ('P7', 'P7N'): assert abs(E[x]['median'] - wz * arb) < .05 and E[x]['p10'] == .3 and E[x]['p90'] == 1.
    for o in E.values(): assert o['p10'] <= o['median'] <= o['p90'] and o['tecken'] in (-1, 1) and all(len(c.split()) <= 40 for c in [o['citat']]), o['axel']
    print('effektfilerna stämmer med omräkningen')
