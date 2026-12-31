"""H-LAR-1, de enkla standarderna. Varje marknad för sig, bara dess egen historia, samma dagsdata som motorn (ingen tick).
EWMA 0,94 (RiskMetrics) · GJR-GARCH(1,1) · HAR (Corsi) · log-HAR · VIX (bara S&P 500).
python3 -I rivaler.py <panel.pkl> <pylib> <kodmapp> <utmapp>"""
import os, sys
os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'); sys.path.insert(0, sys.argv[2]); sys.path.insert(0, sys.argv[3])
import pickle, time, multiprocessing as mp, numpy as np, pandas as pd, lar
from scipy.signal import lfilter
from scipy.optimize import minimize

def nivaratt(f, y, klar_pos, h):
    """Prognosens nivå rättas med summan av färdigmätta utfall genom summan av prognoser, bara förfluten tid."""
    n = len(f); ok = np.isfinite(f) & np.isfinite(y); a = np.cumsum(np.where(ok, y, 0)); b = np.cumsum(np.where(ok, f, 0)); m = np.cumsum(ok)
    c = np.ones(n); i = np.arange(n) - h - 1; g = i >= 0; g[g] &= m[i[g]] >= 250; c[g] = np.clip(a[i[g]] / b[i[g]], 0.3, 3.0); return f * c

def gjr_s2(p, r, sm2):
    a, g, b = p; w = sm2 * (1 - a - b - g / 2); u = w + (a + g * (r < 0)) * r * r
    return lfilter([1.0], [1.0, -b], u, zi=np.array([b * sm2]))[0]                       # s2[t] = varians för dag t+1
def gjr_fit(r, start):
    sm2 = r.var()
    def nll(q):
        a, g, b = np.abs(q)
        if a + b + g / 2 > 0.9995: return 1e10 * (a + b + g / 2)
        s = gjr_s2((a, g, b), r, sm2)[:-1]; return 0.5 * np.mean(np.log(s) + r[1:] ** 2 / s) if (s > 0).all() else 1e10
    o = min((minimize(nll, x0, method='Nelder-Mead', options=dict(xatol=1e-4, fatol=1e-8, maxiter=400)) for x0 in start), key=lambda o: o.fun); return np.abs(o.x), sm2

def en(s):
    d = P[s]; m = lar.marknad(d); n = len(d); r = d.r.values; b = m['basta']; ar = d.index.year.values; ut = {}; b0 = np.where(np.isfinite(b), b, np.nan)
    e = pd.Series(d.vC.values).ewm(alpha=0.06, adjust=True).mean().values
    m5 = pd.Series(b0).rolling(5).mean().values; m22 = pd.Series(b0).rolling(22).mean().values; X = np.column_stack([np.ones(n), b0, m5, m22]); XL = np.log(X[:, 1:]); XL = np.column_stack([np.ones(n), XL])
    F = {(k, h): np.full(n, np.nan) for k in ('EWMA', 'GJR', 'HAR', 'logHAR') for h in lar.H}; par = None
    for h in lar.H: F['EWMA', h] = e.copy()
    for y0 in range(lar.AR0 - 3, lar.AR1 + 1):                                             # tre år extra så att nivårättningen är igång 2005
        i0 = int(np.searchsorted(d.index.values, np.datetime64('%d-01-01' % y0))); i1 = int(np.searchsorted(d.index.values, np.datetime64('%d-01-01' % (y0 + 1))))
        if i0 < lar.VARM_MARKNAD or i1 <= i0: continue
        x = r[1:i0]; x = x[np.isfinite(x)]; par, sm2 = gjr_fit(x, [par] if par is not None else [(0.03, 0.10, 0.90), (0.08, 0.02, 0.88)])
        g2 = gjr_s2(par, np.where(np.isfinite(r[:i1]), r[:i1], 0.0), sm2); fi = min(par[0] + par[2] + par[1] / 2, 0.9995)
        for h in lar.H:
            F['GJR', h][i0:i1] = sm2 + (g2[i0:i1] - sm2) * (1 - fi ** h) / (h * (1 - fi))
            y = m['y%d' % h]; j = np.arange(lar.VARM_MATT + 30, max(i0 - h, 0)); j = j[np.isfinite(y[j]) & np.isfinite(X[j]).all(1)]
            j2 = j[m['typ'][j] != 'C']; j = j2 if len(j2) >= 500 else j
            if len(j) < 250: continue
            q = np.linalg.lstsq(X[j], y[j], rcond=None)[0]; f = X[i0:i1] @ q; f = np.where((f < y[j].min()) | (f > y[j].max()), y[j].mean(), f); F['HAR', h][i0:i1] = f
            q = np.linalg.lstsq(XL[j], np.log(y[j]), rcond=None)[0]; v = np.var(np.log(y[j]) - XL[j] @ q); F['logHAR', h][i0:i1] = np.exp(XL[i0:i1] @ q + v / 2)
    if s == '_GSPC':
        v = ((VIX.close / 100) ** 2 / 252).reindex(d.index).ffill(limit=5).values
        for h in lar.H: F['VIX', h] = v.copy()
    for (k, h), f in F.items(): ut['%s|%d' % (k, h)] = nivaratt(f, m['y%d' % h], None, h) / m['V']
    return s, pd.DataFrame(ut, index=d.index)[m['ok']]

if __name__ == '__main__':
    t0 = time.time(); D = pickle.load(open(sys.argv[1], 'rb')); P, VIX = lar.fri(D['P']), D['VIX'];                    # samma fria dagsdata som motorn
    S = sorted((s for s in D['INDEX'] if len(P[s]) > lar.VARM_MARKNAD + 50), key=lambda s: -len(P[s]))
    with mp.get_context('fork').Pool(int(os.environ.get('ARBETARE', '4'))) as p: R = dict(p.map(en, S, chunksize=1))
    pickle.dump(R, open(sys.argv[4] + '/rivaler.pkl', 'wb')); print('rivaler', len(R), 'marknader', round(time.time() - t0), 's')
