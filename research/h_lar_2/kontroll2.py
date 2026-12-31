"""H-LAR-2, omräkning med separat skriven kod. Egen kontroll, inte en oberoende granskning av resultatet.
1 alla 46 nya tal ur råfilerna (kod från granskningsagenten) · 2 blandningsvikter från grunden · 3 två linjära träningar med scikit-learn · 4 domar, p-värden och Holm med numpy.
python3 -I kontroll2.py <panel.pkl> <pylib> <h_lar_1> <h_lar_2> <extra_json_mapp> <utmapp H-LAR-1> <utmapp H-LAR-2>      skriver även dagsvarden2.csv.gz"""
import sys; sys.path[:0] = sys.argv[2:5]
import json, math, pickle, bisect, datetime as dt, zoneinfo, warnings, numpy as np, pandas as pd, lar, ny
from sklearn.linear_model import GammaRegressor, LogisticRegression
warnings.filterwarnings('ignore'); PAN, _, _, _, X, U1, U2 = sys.argv[1:8]; fel = 0
def visa(namn, a, b, tol):
    global fel; ok = abs(a - b) <= tol; fel += not ok; print('OK ' if ok else 'FEL', namn, 'omräknat %.5f' % a, 'domen %.5f' % b, flush=True)
D = pickle.load(open(PAN, 'rb')); T, N = ny.forbered(D, X); T0 = pd.read_pickle(U1 + '/tabell.pkl'); visa('raderna ligger lika i båda tabellerna, antal som skiljer', float((T.s.astype(str).values != T0.s.astype(str).values).sum() + (T.datum.values != T0.datum.values).sum()), 0, 0)

# ---------- 1. de 46 talen ur råfilerna, bara slingor
def talen():
    def rad(s):
        r = json.load(open(f'{X}/{s}.json'))['chart']['result'][0]; z = zoneinfo.ZoneInfo(r['meta']['exchangeTimezoneName']); a = (r['indicators'].get('adjclose') or [{}])[0].get('adjclose') or r['indicators']['quote'][0]['close']; ut = {}
        for t, v in zip(r['timestamp'], a):
            d = dt.datetime.fromtimestamp(t, z).date()
            if v and v > 0 and d.weekday() < 5 and d <= dt.date(2026, 12, 30): ut[d] = v
        return ut
    def ema(v, hl):
        a = 0.5 ** (1 / hl); s = w = 0.0; ut = []
        for x in v: s = s * a + x; w = w * a + 1; ut.append(s / w)
        return ut
    R = {k: rad(f) for k, f in dict(TNX='_TNX', IRX='_IRX', IEF='IEF', HYG='HYG', LQD='LQD', EMB='EMB', DXY='DX-Y.NYB', JPY='JPY=X', AUDJPY='AUDJPY=X', CL='CL=F', GC='GC=F', HG='HG=F', VIX3M='_VIX3M', VIX9D='_VIX9D', VVIX='_VVIX', SKEW='_SKEW', MOVE='_MOVE', OVX='_OVX', VXN='_VXN', VIX='_VIX').items()}
    def logr(p): d = sorted(p); return {b: math.log(p[b] / p[a]) for a, b in zip(d, d[1:])}
    S = {}; d = sorted(R['TNX']); S['dTNX'] = {b: R['TNX'][b] - R['TNX'][a] for a, b in zip(d, d[1:])}; lut = {}; hist = []
    for x in d:
        hist.append(R['IRX'].get(x)); k = next((q for q in reversed(hist[-6:]) if q is not None), None)
        if k is not None: lut[x] = R['TNX'][x] - k
    S['LUT'] = lut; ie = logr(R['IEF'])
    for k in ('HYG', 'LQD', 'EMB'): q = logr(R[k]); S[k] = {x: q[x] - ie[x] for x in q if x in ie}
    for k in ('DXY', 'JPY', 'AUDJPY', 'CL', 'GC', 'HG'): S[k] = logr(R[k])
    for k in ('VIX3M', 'VIX9D', 'VXN'): S[k] = {x: math.log(R[k][x] / R['VIX'][x]) for x in R[k] if x in R['VIX']}
    for k in ('VVIX', 'MOVE', 'OVX'): S[k] = {x: math.log(v) for x, v in R[k].items()}
    S['SKEW'] = {x: v / 10 for x, v in R['SKEW'].items()}; kl = lambda x, a: max(-a, min(a, x)); E = {}
    for k, q in S.items():
        dd = sorted(q); x = [q[z] for z in dd]
        if k in ('LUT', 'VIX3M', 'VIX9D', 'VVIX', 'SKEW', 'MOVE', 'OVX', 'VXN'):
            m = [a - b for a, b in zip(x, ema(x, 500))]; sd = [math.sqrt(v) + 1e-9 for v in ema([a * a for a in m], 500)]; f = {'niva': [a / b for a, b in zip(m, sd)], 'and5': [float('nan') if i < 5 else (x[i] - x[i - 5]) / sd[i] for i in range(len(x))]}
        else:
            V = ema([(a if k == 'dTNX' else kl(a, .3)) ** 2 for a in x], 1000); z = [kl(a / math.sqrt(v + 1e-12), 8) for a, v in zip(x, V)]; f = {'r5': ema(z, 5), 'r15': ema(z, 15), 'oro': [.5 * math.log(a + .02) for a in ema([a * a for a in z], 5)]}
        for n, v in f.items(): E[f'{k}_{n}'] = (dd, [kl(a, 6) if i >= 250 else None for i, a in enumerate(v)])
    g = np.random.default_rng(5); rader = g.choice(np.where((T.datum >= '2010-01-01').values)[0], 800, replace=False); dag = [T.datum[k].date() for k in rader]; avv = {}
    for n in N.columns:
        dd, v = E[n]; a = []
        for t in dag: i = bisect.bisect_left(dd, t) - 1; a.append(v[i] if i >= 0 and v[i] is not None and (t - dd[i]).days <= 7 else 0.0)
        avv[n] = float(np.abs(np.array(a) - N[n].values[rader]).max())
    visa('antal nya tal', len(N.columns), len(E), 0); visa('alla nya tal ur råfilerna, största avvikelse på 800 rader', max(avv.values()), 0, 1e-4)
if not X.endswith('.pkl'): talen()                    # självprovet matar in påhittade källor direkt

# ---------- 2. vikterna från grunden
Z1, Zn, Zk = np.load(U1 + '/motor-HV.npz'), np.load(U2 + '/ny-motor.npz'), np.load(U2 + '/ny-kontroll-motor.npz'); B = np.load(U2 + '/blandat2.npz'); KAND = ['lin5', 'lin20', 'trad5', 'trad20']; Q = lambda y, f: y / f - np.log(y / f) - 1
i = np.where(T0.datum >= '2010-01-01')[0]; t = T0.iloc[i].reset_index(drop=True); u, inv = np.unique(t.datum.values, return_inverse=True)
def blandning(Z, namn, h):
    G = np.column_stack([q['%d|%s' % (h, k)][i] for q in (Z1, Z) for k in KAND]).astype(float); y = np.clip(Z1['fri|%d' % h][i].astype(float), 1e-3, 200); fe = np.column_stack([Q(y, G[:, k]) for k in range(8)]); fe[~np.isfinite(fe).all(1)] = np.nan
    ant = np.bincount(inv, np.isfinite(fe[:, 0]), len(u)); snitt = np.column_stack([np.bincount(inv, np.nan_to_num(fe[:, k]), len(u)) for k in range(8)]) / np.where(ant > 0, ant, np.nan)[:, None]; klar = pd.Series(t['klar%d' % h].values).fillna(pd.Timestamp('2100-01-01')).groupby(inv).max().values; avv = 0.0
    for n in [int(len(u) * q) for q in (.003, .1, .5, .99)]:
        s = np.zeros(8); hogst = np.datetime64('1900-01-01')
        for j in range(n):
            hogst = max(hogst, klar[j])
            if hogst < u[n] and ant[j] > 0: s += snitt[j] * 0.5 ** ((n - j) / 250)
        w = np.exp(-(s - s.min())); w = 0.9 * w / w.sum() + 0.1 / 8; r = inv == n; avv = max(avv, np.nanmax(np.abs(G[r] @ w / B['%s|%d' % (namn, h)][r].astype(float) - 1)))
    return avv
for Z, namn, vad in ((Zn, 'NY', 'utmanaren'), (Zk, 'KON', 'kontrollen')):
    for h in (1, 21): visa('blandningsvikterna för %s, %d dagar, största avvikelse' % (vad, h), blandning(Z, namn, h), 0, 2e-3)

# ---------- 3. två linjära träningar med egna rader, vikter och standardisering
BR = {'T': .05, 'H': .35, 'C': 2.}
def egen(ar, h, hl, fall):
    slut = pd.Timestamp(ar, 1, 1); kol = 'fall21' if fall else 'y%d' % h; g0 = lar.namn_fall('HV') if fall else lar.namn('HV'); tr = T[(T['klar%d' % h] < slut) & T[kol].notna() & (T.pos % {1: 1, 5: 2, 21: 3}[h] == 0)]; te = T[(T.datum >= slut) & (T.datum < pd.Timestamp(ar + 1, 1, 1))]; A = lambda q: np.column_stack([q[g0].values, N.loc[q.index].values]).astype(float)
    w = 0.5 ** ((slut - tr.datum).dt.days.values / 365.25 / hl) / (0.3 + tr.typ.astype(str).map(BR).astype(float).values / h); X1 = A(tr); m = np.average(X1, axis=0, weights=w); s = np.sqrt(np.average((X1 - m) ** 2, axis=0, weights=w)) + 1e-9; k = np.ones(X1.shape[1]); k[len(g0):] = np.sqrt(1e-3)          # krympning 1,0 mot 0,001
    if fall: return te.index, LogisticRegression(C=1 / (1e-3 * w.sum()), tol=1e-9, max_iter=5000).fit((X1 - m) / s * k, tr[kol].values, sample_weight=w).predict_proba((A(te) - m) / s * k)[:, 1]
    return te.index, np.clip(GammaRegressor(alpha=1e-3, tol=1e-8, max_iter=3000).fit((X1 - m) / s * k, np.clip(tr[kol].values / tr.V.values, 1e-3, 200), sample_weight=w).predict((A(te) - m) / s * k), .02, 100)
Fn = np.load(U2 + '/ny-fall.npz'); j, f = egen(2018, 21, 20, False); visa('linjär träning 2018, 21 dagar, med scikit-learn, största avvikelse', float(np.abs(f / Zn['21|lin20'][j] - 1).max()), 0, 5e-3); j, f = egen(2021, 21, 20, True); visa('fallmodellen 2021 med scikit-learn, största avvikelse', float(np.abs(f - Fn['fall21|lin'][j]).max()), 0, 1e-3)

# ---------- 4. domarna
dom = json.load(open(U2 + '/dom2.json'))['huvud']; ind = t.s.astype(str).isin(D['INDEX']).values; ok = ind.copy(); Y = {h: np.clip((t['y%d' % h] / t.V).values, 1e-3, 200) for h in (1, 5, 21)}; a, b = [{h: B[f'{k}|{h}'].astype(float) for h in Y} for k in ('NY', 'KON')]
for h in Y: ok &= t['y%d' % h].notna().values & np.isfinite(a[h]) & np.isfinite(b[h])
x1 = np.mean([(Q(Y[h][ok], b[h][ok]) - Q(Y[h][ok], a[h][ok])) / Q(Y[h][ok], b[h][ok]).mean() for h in Y], axis=0); F1, Fk = np.load(U1 + '/fall-HV.npz'), np.load(U2 + '/ny-kontroll-fall.npz'); med = lambda q: (F1['fall21|lin'][i].astype(float) + F1['fall21|trad'][i] + q['fall21|lin'][i] + q['fall21|trad'][i]) / 4
m = ind & t.nara.values.astype(bool) & t.fall21.notna().values; e = t.fall21.values[m]; L = lambda p: -np.where(e == 1, np.log(np.clip(p, 1e-4, .9999)), np.log(1 - np.clip(p, 1e-4, .9999))); lk, ln = L(med(Fk)[m]), L(med(Fn)[m]); x2 = (lk - ln) / lk.mean()
def boot(S, n, block, b=10000):
    M = len(S); block = min(block, max(1, M // 4)); k = int(np.ceil(M / block)); q = np.random.default_rng(1).integers(0, M, (b, k)); c = [np.concatenate([[0], np.cumsum(np.concatenate([z, z[:block]]))]) for z in (S, n)]; st = (c[0][q + block] - c[0][q]).sum(1) / (c[1][q + block] - c[1][q]).sum(1); mm = S.sum() / n.sum(); return (*np.percentile(st, [2.5, 97.5]), (1 + (st - mm >= mm).sum()) / (b + 1))
r, ut = {}, []
for p, x, mask, bl in (('N1', x1, ok, (63, 252)), ('N2', x2, m, (126, 252))):
    dd, q = np.unique(t.datum.values[mask], return_inverse=True); s, n = np.bincount(q, x), np.bincount(q).astype(float); z = [boot(s, n, k) for k in bl]; sen = dd >= np.datetime64('2022-07-01'); r[p] = dict(effekt=s.sum() / n.sum(), lo=min(k[0] for k in z), hi=max(k[1] for k in z), p=max(k[2] for k in z), sista=s[sen].sum() / n[sen].sum()); ut.append(pd.DataFrame(dict(prov=p, datum=pd.DatetimeIndex(dd).strftime('%Y-%m-%d'), summa=s, antal=n)))
lag, hog = sorted(r, key=lambda k: r[k]['p']); r[lag]['p_holm'] = min(1, 2 * r[lag]['p']); r[hog]['p_holm'] = max(r[lag]['p_holm'], r[hog]['p'])
for p in r:
    for k, tol in (('effekt', 1e-4), ('lo', 3e-4), ('hi', 3e-4), ('p', 2e-3), ('p_holm', 4e-3), ('sista', 2e-4)): visa('%s %s' % (p, k), r[p][k], dom[p][k], tol)
    c = r[p]; d1 = 'STÖD' if c['p_holm'] < .05 and c['effekt'] >= .01 and c['sista'] > 0 else 'EJ STÖD' if c['hi'] < .01 or c['effekt'] <= 0 else 'OAVGJORT'; visa('%s dom: %s, enligt domfilen %s' % (p, d1, dom[p]['DOM']), float(d1 != dom[p]['DOM']), 0, 0)
pd.concat(ut).to_csv(U2 + '/dagsvarden2.csv.gz', index=False, float_format='%.9g'); print('fel:', fel); sys.exit(1 if fel else 0)
