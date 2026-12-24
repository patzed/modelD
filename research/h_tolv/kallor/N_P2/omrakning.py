# Visar omräkningen från källornas tal till effekt per enhet dos. Körs: python3 -I omrakning.py
# Använder bara källtal (inskrivna med sida), index och dosfilen. Ingen BNP-, börs- eller krisserie läses.
import os
import numpy as np
import pandas as pd
BAS = os.path.dirname(os.path.abspath(__file__)); RA = os.path.join(BAS, 'raw')

print('=== N ===')
bortfall = dict(lag=10.0, bas=16.9, hog=23.8)          # Graham m.fl. 2002, tabell 1: börsvärde förlorat på grund av skandalerna, %
bnp = dict(lag=0.20, bas=0.34, hog=0.48)               # samma, tabell 2 s. 6: BNP-fall första året, %
print('kontroll, BNP per 1 % förlorat börsvärde:', {k: round(bnp[k] / bortfall[k], 4) for k in bnp})
mult = {'FRB/US, Taylorregel (Fed Bulletin 1999, tab. 4)': 0.2 / 20, 'FRB/US, konstant realränta (samma)': 0.4 / 20,
        'Greenbook aug 2002 s. I-13 (nivå efter fyra kvartal)': 0.45 / 20, 'CEA sept 2002, låg': 0.6 / 20, 'CEA, hög': 1.0 / 20}
for k, m in mult.items(): print(f'  {k}: {m:.4f} per 1 % => vågen {m * bortfall["bas"]:.2f} % av BNP')
d = pd.read_csv(os.path.join(BAS, 'dos_N.csv')).dropna(subset=['dos']); d['ar'] = d.period_slut.str[:4].astype(int); d = d.set_index('ar').dos
vag = d.loc[[2001, 2002]].mean()                       # källans egen händelselista (tabell 8 s. 13) går från okt 2001 till 21 juli 2002
print('dosen för vågen = snitt av 2001 och 2002:', d[2001], d[2002], '=>', round(vag, 2), 'bolag över det normala')
print('median', round(bnp['bas'] / vag, 4), '| p10 = låg börsförlust x Taylorregel', round(bortfall['lag'] * 0.2 / 20 / vag, 4),
      '| p90 = hög börsförlust x CEA:s låga tal', round(bortfall['hog'] * 0.6 / 20 / vag, 4))

print('=== P2N ===')
x = pd.read_csv(os.path.join(RA, 'github', 'sdix_SDI_2.0.csv')).pivot(index='year', columns='st', values='democracy_mcmc').sort_index()
r = (x - x.min().min()) / (x.max().max() - x.min().min())   # studiens omskalning till 0-1
sd_sdi = r.diff().stack().std()
def episoder(s):                                        # studiens regler, s. 10-12
    y, dy, ar, ut, i = r[s], r[s].diff(), list(r.index), [], 1
    while i < len(ar):
        if dy.iloc[i] <= -0.025:
            a, slut, j = i, i, i + 1
            while j < len(ar):
                if dy.iloc[j] <= 0: slut = j; j += 1
                elif dy.iloc[j] < 0.01 and j + 1 < len(ar) and dy.iloc[j + 1] <= 0: j += 1
                else: break
            while slut > a and dy.iloc[slut] == 0: slut -= 1
            ut.append((s, slut - a + 1, y.iloc[a - 1] - y.iloc[slut])); i = j
        else: i += 1
    return ut
E = pd.DataFrame(sum([episoder(s) for s in r.columns], []), columns=['st', 'ar', 'fall'])
v = pd.read_csv(os.path.join(RA, 'vdem16_polyarchy_alla_lander.csv')).pivot(index='year', columns='country_text_id', values='v2x_polyarchy')
sd_v = v.diff().loc[2000:2023].stack().std()
print(f'årsändringens standardavvikelse: delstatsindex {sd_sdi:.3f} (artikeln 0.049), V-Dem polyarchy {sd_v:.3f} (artikeln 0.036)')
# Artikelns tabell 1, panel A, delstats-BNP per invånare, %: (4 faktorer, 5 faktorer)
median7 = dict(bred=(-0.465, -0.233), mellan=(-0.143, -0.297), snav=(-0.250, -0.662))
ovre11 = dict(bred=(-0.692, -0.585), mellan=(-0.865, -0.991), snav=(-1.033, -1.195))
# Panel B, samma tabell men med pandemiåren borträknade. Bara känslighet, används inte i talet.
median7_b = dict(bred=(-0.329, -0.393), mellan=(-0.531, -0.387), snav=(-0.906, -0.479))
ovre11_b = dict(bred=(-0.706, -0.615), mellan=(-0.989, -0.758), snav=(-1.147, -0.807))
per, per_b = [], []
for namn, g in (('bred', .10), ('mellan', .15), ('snav', .20)):
    e = E[E.fall >= g]; arsfall = e.groupby('st').fall.sum().sum() / e.ar.sum()
    vd = arsfall / sd_sdi * sd_v * 100                  # samma antal standardavvikelser, i V-Dem-hundradelar
    print(f'  {namn}: {e.st.nunique()} stater, {len(e)} episoder, indexfall per episodår {arsfall:.4f} = {vd:.2f} V-Dem-hundradelar')
    for L, tab in ((7, median7), (11, ovre11)):
        for t in tab[namn]:
            arlig = t / ((L + 1) / 2)                   # snitt över L år av en effekt som växer lika mycket varje år
            per.append(-arlig / vd); print(f'     {L} år: {t:+.3f} % i snitt => {arlig:+.3f} per år => {-arlig / vd:.4f} per hundradel')
    per_b += [-t / ((L + 1) / 2) / vd for L, tab in ((7, median7_b), (11, ovre11_b)) for t in tab[namn]]
print('median av 12:', round(float(np.median(per)), 4), 'snitt', round(float(np.mean(per)), 4), 'min-max', round(min(per), 4), round(max(per), 4))
print('känslighet, pandemiåren borträknade (panel B): median', round(float(np.median(per_b)), 4), 'snitt', round(float(np.mean(per_b)), 4), 'min-max', round(min(per_b), 4), round(max(per_b), 4))
# Länderna: polyarchy under medelvärdet, 1999-2023 (Democracy in Decline, tabell 2 kol. 3: -1.601).
# Det är den starkaste av fem trösklar (+0.102, -0.602, -1.601, -1.305, -0.678) och används bara som övre gräns.
m = v.loc[1961:2023].stack().mean(); topp = []
for c in v.columns:
    p = v[c]
    for y in range(1999, 2024):
        if y in p.index and pd.notna(p.get(y)) and pd.notna(p.get(y - 1)) and p[y - 1] > m >= p[y]:
            topp.append(np.nanmax([p.get(y - i, np.nan) for i in range(1, 6)]) - np.nanmin([p.get(y + i, np.nan) for i in range(0, 6)]))
print(f'länder: medeltröskel {m:.3f}, {len(topp)} fall, typiskt fall topp till botten {np.mean(topp):.3f} => om effekten kommer genast: {1.601 / (np.mean(topp) * 100):.3f} per hundradel')
