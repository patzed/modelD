"""Bygger dos_P3.csv och prov_P3.csv ur raw/. Kors: python3 -I bygg_P3.py

Dos P3 = medel av de fyra senaste kvartalens utnyttjandejusterade produktivitetstillvaxt (dtfp_util, Fernald,
naringslivet i USA, procent i arstakt) minus medel av de 40 kvartalen dessforinnan. Negativa varden satts till noll.
Noll = produktiviteten vaxte inte snabbare an sitt eget tioarssnitt (uppmatt, inte aktivt).

Publicering: San Francisco Fed ger ut varje kvartal tva ganger, forst 33-37 dagar efter kvartalets slut och sedan
65-72 dagar efter. Aldre kvartal finns bara i dagens reviderade utgava (rekonstruerad) och laggs pa dag 72.
Tredje kvartalet 2026 finns i bada utgavorna och laggs pa de verkliga dagarna (som_publicerad)."""
import os, re
import numpy as np, pandas as pd
HAR = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HAR, 'raw')
UTGAVOR = {'2026-11-06': 'quarterly_tfp_utgava_2026-11-06.xlsx', '2026-12-11': 'quarterly_tfp_utgava_2026-12-11.xlsx'}
FORDROJNING, FONSTER, TREND = 72, 4, 40

def las(fil):
    a = pd.read_excel(os.path.join(RAW, fil), sheet_name='quarterly', header=None)
    rad = next(i for i in range(6) if 'dtfp_util' in [str(v).strip() for v in a.iloc[i]])
    kol = [str(v).strip() for v in a.iloc[rad]].index('dtfp_util')
    m = a.iloc[rad + 1:, 0].astype(str).str.match(r'^\d{4}:Q\d$')
    b = a.iloc[rad + 1:][m.values]
    idx = pd.PeriodIndex([v.replace(':', '') for v in b.iloc[:, 0].astype(str)], freq='Q')
    s = pd.Series(pd.to_numeric(b.iloc[:, kol]).values, index=idx).dropna()
    assert (np.diff(s.index.asi8) == 1).all(), 'lucka i serien'
    return s

def dos(s):
    nu = s.rolling(FONSTER).mean()
    normalt = s.rolling(TREND).mean().shift(FONSTER)   # bara kvartal fore de fyra
    return (nu - normalt).clip(lower=0).where(normalt.notna())

serier = {d: las(f) for d, f in UTGAVOR.items()}
ny = dos(serier['2026-12-11']); rader = []
for q, v in ny['1969Q3':'2026Q2'].items():
    slut = q.end_time.normalize()
    rader.append(('P3', slut + pd.Timedelta(days=FORDROJNING), v, slut, 'rekonstruerad'))
for dag, s in serier.items():
    rader.append(('P3', pd.Timestamp(dag), dos(s)['2026Q3'], pd.Timestamp('2026-09-30'), 'som_publicerad'))
d = pd.DataFrame(rader, columns=['axel', 'fran', 'dos', 'period_slut', 'klocka']).sort_values('fran')
assert d.fran.is_unique and d.dos.notna().all() and (d.dos >= 0).all() and (d.fran > d.period_slut).all()
ut = d.copy(); ut['dos'] = ut.dos.round(6)
for k in ('fran', 'period_slut'): ut[k] = ut[k].dt.strftime('%Y-%m-%d')
ut.to_csv(os.path.join(HAR, 'dos_P3.csv'), index=False)

# Fenomenprov: hur mycket det relativa priset pa investeringsvaror fallit pa fyra kvartal, procent. Jamfors inte har.
p = pd.read_csv(os.path.join(RAW, 'fred', 'PIRIC.csv'), parse_dates=['observation_date']).dropna()
p = pd.Series(p.PIRIC.values, index=pd.PeriodIndex(p.observation_date, freq='Q'))
prov = (-100 * (np.log(p) - np.log(p.shift(4)))).dropna()
pd.DataFrame({'datum': [q.end_time.strftime('%Y-%m-%d') for q in prov.index], 'varde': prov.round(4).values}).to_csv(os.path.join(HAR, 'prov_P3.csv'), index=False)

x = d[d.fran >= '1969-12-01']; hog = x.loc[x.dos.idxmax()]
print('P3: %d rader, fran %s till %s' % (len(x), x.fran.min().date(), x.fran.max().date()))
print('min %.2f, median %.2f, andel over noll %.1f %%, median nar over noll %.2f' % (x.dos.min(), x.dos.median(), 100 * (x.dos > 0).mean(), x.dos[x.dos > 0].median()))
print('hogst %.2f, kvartal %s, kand %s; senaste %.2f (kand %s)' % (hog.dos, pd.Period(hog.period_slut, freq='Q'), hog.fran.date(), x.dos.iloc[-1], x.fran.iloc[-1].date()))
print(ut.tail(4).to_string(index=False)); print('prov_P3: %d varden, %s till %s' % (len(prov), prov.index[0], prov.index[-1]))
