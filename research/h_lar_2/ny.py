"""H-LAR-2, steg 1–2: ny information till riskmotorn. Räntor, kredit, valutor, råvaror och optionsmarknaden.
Allt nytt används med en dags fördröjning på alla börser: dag t ser bara källor daterade före t. Yen och AUD/JPY dateras av Yahoo en dag sent från augusti 2010 och syns därför två dagar sent.
python3 -I ny.py <panel.pkl> <pylib> <h_lar_1> <extra_json_mapp> <utmapp> <del>      del: motor | fall | kontroll-motor | kontroll-fall | grupper
kontroll: exakt samma nya modeller men utan de nya talen. Skillnaden mot dem är det som den nya informationen ger."""
import os, sys
if __name__ == '__main__': os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'); sys.path.insert(0, sys.argv[2]); sys.path.insert(0, sys.argv[3])
import json, time, pickle, datetime as dt, multiprocessing as mp, numpy as np, pandas as pd, lar
AR0, AR1 = 2010, 2026; LAM_NY = 1.0; SLUT = '2026-12-30'
GRUPP = {'räntor': ['dTNX', 'LUT'], 'kredit': ['HYG', 'LQD', 'EMB'], 'valutor': ['DXY', 'JPY', 'AUDJPY'], 'råvaror': ['CL', 'GC', 'HG'], 'optioner': ['VIX3M', 'VIX9D', 'VVIX', 'SKEW', 'MOVE', 'OVX', 'VXN']}
NIVA = ('LUT', 'VIX3M', 'VIX9D', 'VVIX', 'SKEW', 'MOVE', 'OVX', 'VXN')

def las(mapp, s):
    r = json.load(open(f'{mapp}/{s}.json'))['chart']['result'][0]; q = r['indicators']['quote'][0]; a = (r['indicators'].get('adjclose') or [{}])[0].get('adjclose') or q['close']
    ix = pd.to_datetime(pd.Series(r['timestamp']), unit='s', utc=True).dt.tz_convert(r['meta'].get('exchangeTimezoneName', 'America/New_York')).dt.tz_localize(None).dt.normalize().values
    d = pd.Series(pd.to_numeric(pd.Series(a), errors='coerce').values, index=ix); d = d[d > 0]; d = d[~d.index.duplicated(keep='last')].sort_index(); return d[(d.index.dayofweek < 5) & (d.index <= SLUT)]
def kallor(mapp):
    L = {k: las(mapp, f) for k, f in dict(TNX='_TNX', IRX='_IRX', IEF='IEF', HYG='HYG', LQD='LQD', EMB='EMB', DXY='DX-Y.NYB', JPY='JPY=X', AUDJPY='AUDJPY=X', CL='CL=F', GC='GC=F', HG='HG=F', VIX3M='_VIX3M', VIX9D='_VIX9D', VVIX='_VVIX', SKEW='_SKEW', MOVE='_MOVE', OVX='_OVX', VXN='_VXN', VIX='_VIX').items() if os.path.exists(f'{mapp}/{f}.json')}
    r = lambda k: np.log(L[k]).diff().dropna(); U = {'dTNX': L['TNX'].diff().dropna(), 'LUT': (L['TNX'] - L['IRX'].reindex(L['TNX'].index).ffill(limit=5)).dropna()}
    for k in ('HYG', 'LQD', 'EMB'): U[k] = (r(k) - r('IEF')).dropna()                      # kreditdelen: mer än statsobligationen
    for k in ('DXY', 'JPY', 'AUDJPY', 'CL', 'GC', 'HG'): U[k] = r(k)
    for k in ('VIX3M', 'VIX9D', 'VXN'): U[k] = np.log(L[k] / L['VIX'].reindex(L[k].index)).dropna()
    for k in ('VVIX', 'MOVE', 'OVX'): U[k] = np.log(L[k])
    U['SKEW'] = L['SKEW'] / 10.0; return U
def egenskaper(U):
    """Per källa: avkastningar ger riktning (5 och 15 dagar) och oro mot egen långtidsnivå; nivåer ger läge mot eget långt medel och veckans ändring. Bara bakåt."""
    ut = {}
    for k, x in U.items():
        x = x.replace([np.inf, -np.inf], np.nan).dropna(); e = lambda v, hl: v.ewm(halflife=hl, adjust=True).mean(); varm = np.arange(len(x)) >= 250
        if k in NIVA: m = x - e(x, 500); sd = np.sqrt(e(m ** 2, 500)) + 1e-9; f = {'niva': m / sd, 'and5': x.diff(5) / sd}
        else: V = e(x.clip(-0.3, 0.3) ** 2 if k != 'dTNX' else x ** 2, 1000) + 1e-12; z = (x / np.sqrt(V)).clip(-8, 8); f = {'r5': e(z, 5), 'r15': e(z, 15), 'oro': 0.5 * np.log(e(z ** 2, 5) + 0.02)}
        for n, v in f.items(): ut[f'{k}_{n}'] = v.where(varm).clip(-6, 6)
    return ut
def lagg_till(T, E):
    """Senaste värdet daterat före dagen (högst 7 dagar gammalt). Saknas källan: 0, alltså normalt läge."""
    ut = {}
    for n, v in E.items():
        v = v.dropna(); i = np.searchsorted(v.index.values, T.datum.values, side='left') - 1; ok = i >= 0; w = np.zeros(len(T), np.float32); j = np.where(ok)[0]; gammal = (T.datum.values[j] - v.index.values[i[j]]) > np.timedelta64(7, 'D'); w[j] = np.where(gammal, 0.0, v.values[i[j]]); ut[n] = w
    return pd.DataFrame(ut, index=T.index)
def ny_namn(E, grupper=None): return [n for g, L in GRUPP.items() if grupper is None or g in grupper for k in L for n in E if n.split('_')[0] == k]

class Lin2(lar.Lin):
    """Samma loglinjära motor, men de nya talen krymps hårdare: de är lika för alla börser samma dag och ger få oberoende dagar."""
    def __init__(self, p, lam=1e-3): self.p, self.lam = p, lam; self.sk = np.sqrt(lam / LAM_NY)
    def fit(self, X, y, w):
        X = np.asarray(X, np.float64); w = w / w.sum(); self.m = (w[:, None] * X).sum(0); self.sd = np.sqrt((w[:, None] * (X - self.m) ** 2).sum(0)) + 1e-9; self.sd[self.p:] /= self.sk
        Z = np.column_stack([np.ones(len(X)), (X - self.m) / self.sd]); R = np.eye(Z.shape[1]) * self.lam; R[0, 0] = 0; A = np.linalg.inv(Z.T @ (w[:, None] * Z) + R); b = np.zeros(Z.shape[1]); b[0] = np.log((w * y).sum())
        def f(b): e = np.clip(Z @ b, -12, 12); return (w * (y * np.exp(-e) + e)).sum() + 0.5 * self.lam * (b[1:] ** 2).sum()
        f0 = f(b)
        for _ in range(60):
            g = Z.T @ (w * (y * np.exp(-np.clip(Z @ b, -12, 12)) - 1)) - R @ b; steg = A @ g; s = 1.0
            while s > 1e-4 and f(b + s * steg) > f0: s /= 2
            b = b + s * steg; f1 = f(b)
            if f0 - f1 < 1e-10: break
            f0 = f1
        self.b = b; return self
class Logit2(lar.Logit):
    def __init__(self, p, lam=1e-3): self.p, self.lam = p, lam; self.sk = np.sqrt(lam / LAM_NY)
    def fit(self, X, y, w):
        X = np.asarray(X, np.float64); w = w / w.sum(); m = (w[:, None] * X).sum(0); sd = np.sqrt((w[:, None] * (X - m) ** 2).sum(0)) + 1e-9; sd[self.p:] /= self.sk; Z = np.column_stack([np.ones(len(X)), (X - m) / sd]); R = np.eye(Z.shape[1]) * self.lam; R[0, 0] = 0
        p0 = np.clip((w * y).sum(), 1e-4, 1 - 1e-4); b = np.zeros(Z.shape[1]); b[0] = np.log(p0 / (1 - p0))
        for _ in range(40):
            p = 1 / (1 + np.exp(-np.clip(Z @ b, -30, 30))); g = Z.T @ (w * (y - p)) - R @ b; steg = np.linalg.solve(Z.T @ ((w * p * (1 - p))[:, None] * Z) + R + 1e-10 * np.eye(len(b)), g); b = b + np.clip(steg, -2, 2)
            if np.abs(steg).max() < 1e-8: break
        self.m, self.sd, self.b = m, sd, b; return self
def trad2(fall=False):
    from sklearn.ensemble import HistGradientBoostingRegressor as R, HistGradientBoostingClassifier as K
    p = dict(learning_rate=0.08, max_iter=100, max_leaf_nodes=16, min_samples_leaf=4000, l2_regularization=10.0, max_bins=127, max_features=0.3, early_stopping=False, random_state=20261231); return K(**p) if fall else R(loss='gamma', **p)
def trana2(T, X, kol, p, h, slut, modell, hl, fall=None):
    """Som lar.trana, med de nya kolumnerna sist. kol: kolumnlägen i X, p: antal gamla."""
    if fall: h = lar.FALLEN[fall][0]
    k = fall or 'y%d' % h; steg = lar.STEG[fall or h]; i = np.where(((T['klar%d' % h] < slut) & T[k].notna() & (T.pos % steg == 0)).values)[0]; D = T.iloc[i][['datum', 'typ', 'V', k]]; Z = X[np.ix_(i, kol)]; w = lar.vikt(D, h, slut, hl)
    if fall:
        y = D[k].values
        if modell == 'lin': return Logit2(p).fit(Z, y, w)
        m = trad2(True).fit(Z, y, sample_weight=w / w.mean()); m.predict_ = lambda Q: m.predict_proba(Q)[:, 1]; return m
    y = np.clip(D[k].values / D.V.values, 1e-3, 200); return Lin2(p).fit(Z, y, w) if modell == 'lin' else trad2().fit(Z, y, sample_weight=w / w.mean())

dag = lambda a: pd.Timestamp('%d-01-01' % a)
def jobb_motor(a): ar, h, (m, hl) = a; q = trana2(T, X, KOL, PG, h, dag(ar), m, hl); i = np.where((T.datum >= dag(ar)) & (T.datum < dag(ar + 1)))[0]; return a, i, lar.spa(q, X[np.ix_(i, KOL)]).astype(np.float32)
def jobb_fall(a): ar, m = a; q = trana2(T, XF, KOLF, PF, None, dag(ar), m, 20, fall='fall21'); i = np.where((T.datum >= dag(ar)) & (T.datum < dag(ar + 1)))[0]; return a, i, lar.spa(q, XF[np.ix_(i, KOLF)], True).astype(np.float32)
def jobb_grupp(a): ar, h, g = a; kol = list(range(PG)) + [PG + j for j, n in enumerate(NYA) if g != 'ingen' and n in ny_namn(E, [g])]; q = trana2(T, X, kol, PG, h, dag(ar), 'lin', 20); i = np.where((T.datum >= dag(ar)) & (T.datum < dag(ar + 1)))[0]; return a, i, lar.spa(q, X[np.ix_(i, kol)]).astype(np.float32)
def forbered(D, mapp):
    global T, E, X, XF, NYA, PG, PF, KOL, KOLF
    T = lar.bygg(lar.fri(D['P']), D['INDEX'], D['FONDER'], D['VIX']); E = egenskaper(pickle.load(open(mapp, 'rb')) if mapp.endswith('.pkl') else kallor(mapp)); NYA = ny_namn(E); N = lagg_till(T, {n: E[n] for n in NYA}); g, f = lar.namn('HV'), lar.namn_fall('HV')
    X = np.column_stack([T[g].values, N[NYA].values]).astype(np.float32); XF = np.column_stack([T[f].values, N[NYA].values]).astype(np.float32); PG, PF = len(g), len(f); KOL, KOLF = list(range(X.shape[1])), list(range(XF.shape[1])); return T, N
if __name__ == '__main__':
    t0 = time.time(); D = pickle.load(open(sys.argv[1], 'rb')); UT, DEL = sys.argv[5:7]; os.makedirs(UT, exist_ok=True); forbered(D, sys.argv[4]); AR = range(AR0, AR1 + 1)
    KONTROLL = DEL.startswith('kontroll-'); SLAG = DEL.replace('kontroll-', '')
    if KONTROLL: KOL, KOLF = KOL[:PG], KOLF[:PF]
    F, J = {'motor': (jobb_motor, [(ar, h, k) for ar in reversed(AR) for k in lar.KAND for h in lar.H]), 'fall': (jobb_fall, [(ar, m) for ar in reversed(AR) for m in ('lin', 'trad')]), 'grupper': (jobb_grupp, [(ar, h, g) for ar in reversed(AR) for h in lar.H for g in ['ingen'] + list(GRUPP)])}[SLAG]
    with mp.get_context('fork').Pool(int(os.environ.get('ARBETARE', '4'))) as p: R = p.map(F, J, chunksize=1)
    ut = {}
    for a, i, f in R: n = {'motor': lambda: '%d|%s%d' % (a[1], *a[2]), 'fall': lambda: 'fall21|' + a[1], 'grupper': lambda: '%d|%s' % (a[1], a[2])}[SLAG](); ut.setdefault(n, np.full(len(T), np.nan, np.float32))[i] = f
    np.savez_compressed(f'{UT}/ny-{DEL}.npz', **ut); print('ny-' + DEL, len(J), 'träningar,', 0 if KONTROLL else len(NYA), 'nya tal', round(time.time() - t0), 's', flush=True)
