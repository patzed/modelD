"""Sparar dagsvärdena bakom de sex domarna i H-LAR-1, så att de kan räknas om med resultat/omrakna.py utan rådata.
python3 -I dagsvarden.py <panel.pkl> <pylib> <h_lar_1> <utmapp> <ff_daily.csv> <dag.csv.gz> <utfil>"""
import sys; PAN, L, K, U, FF, EX, UT = sys.argv[1:8]; sys.path[:0] = [L, K]
import pickle, numpy as np, pandas as pd, lar, doma
D = pickle.load(open(PAN, 'rb')); T0 = pd.read_pickle(U + '/tabell.pkl'); i = np.where(T0.datum >= '2005-01-01')[0]; T = T0.iloc[i].reset_index(drop=True); s = T.s.values.astype(str); IND, FON = np.isin(s, D['INDEX']), np.isin(s, D['FONDER']); typ = T.typ.values.astype(str); nara = T.nara.values.astype(bool); B = np.load(U + '/blandat.npz')
Y = {h: np.where(np.isfinite(T['y%d' % h].values), np.clip(T['y%d' % h].values / T.V.values, 1e-3, 200), np.nan) for h in lar.H}; M = {q: {h: B[f'{q}|{h}'].astype(float) for h in lar.H} for q in ('T', 'H', 'C', 'HV', 'FRYS')}
R = pd.concat(pickle.load(open(U + '/rivaler.pkl', 'rb'))).reindex(pd.MultiIndex.from_arrays([s, T.datum])); riv = {k: {h: R['%s|%d' % (k, h)].values for h in lar.H} for k in ('EWMA', 'GJR', 'HAR', 'logHAR')}; alla = IND & np.all([np.isfinite(riv[k][h]) & np.isfinite(Y[h]) for k in riv for h in lar.H], axis=0)
ut, sist, urboot = [], [], doma.boot
def fanga(S, n, block, seed=1, b=10):               # pengar() räknar sin dagsserie själv; den fångas här
    if isinstance(block, tuple) and hasattr(S, 'index'): sist[:] = [S.copy(), n.copy()]
    return urboot(S, n, block, seed, 10)
doma.boot = fanga
def spara(p, S, n): ut.append(pd.DataFrame({'prov': p, 'datum': pd.DatetimeIndex(S.index).strftime('%Y-%m-%d'), 'summa': S.values, 'antal': n.values}))
def jam(p, a, b, m):                                # som doma.jamfor, bara dagsvärdena
    ok = m.copy()
    for h in lar.H: ok &= np.isfinite(Y[h]) & np.isfinite(a[h]) & np.isfinite(b[h])
    tot = 0
    for h in lar.H: x, y = doma.qlike(Y[h][ok], a[h][ok]), doma.qlike(Y[h][ok], b[h][ok]); tot = tot + (y - x) / y.mean() / 3
    g = pd.Series(tot).groupby(T.datum.values[ok]).agg(['sum', 'size']); spara(p, g['sum'], g['size'])
jam('P1', M['T'], M['H'], FON & (typ == 'T')); jam('P2', M['H'], M['C'], IND & (typ != 'C')); jam('P3', M['HV'], riv['logHAR'], alla); jam('P4', M['HV'], M['FRYS'], IND)
e = T.fall21.values; p, b = B['p|HV|fall21'].astype(float), B['bas|fall21|nara']; ok = IND & nara & np.isfinite(e) & np.isfinite(p) & np.isfinite(b); X = doma.logf(e[ok], b[ok]); g = pd.Series((X - doma.logf(e[ok], p[ok])) / X.mean()).groupby(T.datum.values[ok]).agg(['sum', 'size']); spara('P5', g['sum'], g['size'])
doma.pengar(T, M['HV'][21], EX, doma.las_rf(FF)); spara('P6', *sist)
u = pd.concat(ut); u.to_csv(UT, index=False, float_format='%.9g'); print('dagsvärden:', u.groupby('prov').size().to_dict())
