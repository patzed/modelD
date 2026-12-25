# Bygger prov_N.csv och prov_P2.csv ur raw/. Körs: python3 -I bygg_prov.py. Serierna jämförs INTE med doserna här.
import os, re
import pandas as pd
BAS = os.path.dirname(os.path.abspath(__file__)); RA = os.path.join(BAS, 'raw')
# N: USA:s finansdepartement (Scholz 2008), tabell 1 tryckt s. 13: rättade bokslut som gäller bedrägeri, per år.
t = open(os.path.join(RA, 'treasury_scholz_2008.txt'), encoding='utf-8', errors='replace').read()
t = t[t.index('Table 1 — Incidence of Restatements'):]
rad = next(l for l in t.splitlines() if re.match(r'\s*Fraud\s+count', l))
tal = [int(x.replace(',', '')) for x in re.findall(r'\d[\d,]*', rad)]
assert len(tal) == 11 and sum(tal[:10]) == tal[10], tal   # tio år plus summakolumnen
pd.DataFrame(dict(datum=[f'{1997 + i}-12-31' for i in range(10)], varde=tal[:10])).to_csv(os.path.join(BAS, 'prov_N.csv'), index=False)
# P2/P2N: Freedom House, delpoängen Rule of Law (0-16) för USA. Egna bedömare, inte V-Dems. Läst ur V-Dems fil (kolumnen e_fh_rol).
v = pd.read_csv(os.path.join(RA, 'vdem16_usa_urval.csv'))
f = v.dropna(subset=['e_fh_rol'])
pd.DataFrame(dict(datum=f.year.astype(int).astype(str) + '-12-31', varde=f.e_fh_rol)).to_csv(os.path.join(BAS, 'prov_P2.csv'), index=False)
for n in ('prov_N.csv', 'prov_P2.csv'):
    d = pd.read_csv(os.path.join(BAS, n)); print(n, len(d), d.datum.iloc[0], d.datum.iloc[-1], 'min', d.varde.min(), 'max', d.varde.max())
