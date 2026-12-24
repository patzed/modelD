"""Bygger dos_P8.csv och prov_P8.csv ur raw/. Kors: python3 -I bygg_P8.py

KANDIDATDOS. Rekommendationen ar att P+8 forblir UNKNOWN, se rapport.md.
Matt: brist pa industrivaror och arbetskraft i bristindexet av Caldara, Iacoviello och Yu (energi och livsmedel ar borttagna,
de hor till I, P+4 och O). Indexets fyra delar summerar exakt till helheten.
  Q = medel av de tre senaste manaderna.  N = det normala = medel fran januari 1950 till och med samma manad.
  Vantad niva i dag = N + 0,56 x (Q for tolv manader sedan - N). 0,56 = hur mycket av ett bristlage som i kallans egen modell
  finns kvar efter fyra kvartal (figur 8, s. 28: 0,244/0,437).
  Dos = vantad niva - det storsta av Q och N, delat med 80,4 indexenheter (en standardavvikelse i kallans index, 1950-2024).
Noll = bristen var inte over det normala for ett ar sedan, eller har inte slappt snabbare an normalt (uppmatt, inte aktivt).

Publicering: filen laggs ut de forsta dagarna i nasta manad (3 december 2026 for november). Fem dagar anvands for alla rader
utom den senaste. Utgavor finns fran juni 2024: de raderna ar som_publicerad och raknas helt ur sin egen utgava."""
import os, glob, re
import numpy as np, pandas as pd
HAR = os.path.dirname(os.path.abspath(__file__)); KAT = os.path.join(HAR, 'raw', 'shortages')
KVAR, FORDROJNING, DELAR = 0.56, 5, ['industry_shortage', 'labor_shortage']

def las(fil):
    a = pd.read_csv(os.path.join(KAT, fil)); d = a['date'].str.extract(r'^(\d{4})m(\d{1,2})$').astype(int)
    a.index = pd.PeriodIndex([f'{y}-{m:02d}' for y, m in zip(d[0], d[1])], freq='M')
    assert (np.diff(a.index.asi8) == 1).all()
    return a.drop(columns='date')

def enhet(a, sist='2024Q4'):
    s = a.index_all_shortage; n = s.groupby(s.index.asfreq('Q')).agg(['mean', 'size'])
    return n.loc[(n['size'] == 3) & (n.index >= '1950Q1') & (n.index <= sist), 'mean'].std()

def dos(a, sd):
    m = a[DELAR].sum(axis=1)['1950-01':]
    q = m.rolling(3).mean(); n = m.expanding().mean(); da = q.shift(12)
    vantad = n + KVAR * (da - n)
    r = (vantad - np.maximum(q, n)).where(da > n, 0.0).clip(lower=0) / sd
    return r.where(da.notna())

ny = las('shortage_index_web_2026_11.csv'); SD = enhet(las('shortage_index_web_2026_10.csv'))
alla = dos(ny, SD); rader = []
utg = {re.search(r'web_(\d{4}_\d\d)\.csv$', f).group(1): os.path.basename(f) for f in glob.glob(os.path.join(KAT, 'shortage_index_web_20??_??.csv'))}
for m, v in alla['1969-11':'2026-11'].items():
    slut = m.end_time.normalize(); fran = slut + pd.Timedelta(days=FORDROJNING); klocka = 'rekonstruerad'; k = m.strftime('%Y_%m')
    if k in utg:
        a = las(utg[k])
        if a.index[-1] == m:                       # utgavan 2026_02 skrevs over i mars och raknas inte som publicerad
            v = dos(a, enhet(a))[m]; klocka = 'som_publicerad'
    if m == pd.Period('2026-11', freq='M'): fran = pd.Timestamp('2026-12-03')
    rader.append(('P8', fran, v, slut, klocka))
d = pd.DataFrame(rader, columns=['axel', 'fran', 'dos', 'period_slut', 'klocka'])
assert d.fran.is_unique and d.fran.is_monotonic_increasing and d.dos.notna().all() and (d.dos >= 0).all() and (d.fran > d.period_slut).all()
ut = d.copy(); ut['dos'] = ut.dos.round(6)
for k in ('fran', 'period_slut'): ut[k] = ut[k].dt.strftime('%Y-%m-%d')
ut.to_csv(os.path.join(HAR, 'dos_P8.csv'), index=False)

# Fenomenprov: leveranstider i Philadelphia Feds industrienkat (sasongsjusterat), omvant tecken sa att plus = kortare leveranstid.
p = pd.read_csv(os.path.join(HAR, 'raw', 'fred', 'DTCDFSA066MSFRBPHI.csv'), parse_dates=['observation_date']).dropna()
pd.DataFrame({'datum': (p.observation_date + pd.offsets.MonthEnd(0)).dt.strftime('%Y-%m-%d'), 'varde': (-p.iloc[:, 1]).round(2)}).to_csv(os.path.join(HAR, 'prov_P8.csv'), index=False)

hog = d.loc[d.dos.idxmax()]
print('enhet: 1 = %.2f indexenheter' % SD)
print('P8: %d rader, fran %s till %s; %s' % (len(d), d.fran.min().date(), d.fran.max().date(), d.klocka.value_counts().to_dict()))
print('min %.2f, median %.2f, andel over noll %.1f %%, median nar over noll %.2f' % (d.dos.min(), d.dos.median(), 100 * (d.dos > 0).mean(), d.dos[d.dos > 0].median()))
print('hogst %.2f, manad %s, kand %s; senaste %.2f (kand %s)' % (hog.dos, hog.period_slut.strftime('%Y-%m'), hog.fran.date(), d.dos.iloc[-1], d.fran.iloc[-1].date()))
print(ut.tail(4).to_string(index=False)); print('prov_P8: %d varden, %s till %s' % (len(p), p.observation_date.min().date(), p.observation_date.max().date()))
