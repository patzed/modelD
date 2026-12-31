"""H-LAR-1: riskmotorn som lär sig. Egenskaper, mål, träning och prognoser. Skuggläge: säljer inget, ändrar inget i 8.3.
Allt som matas in på dag t är känt när den egna börsen stänger dag t. Utanför USA används därför världsläget och VIX från dagen före.
Målet är rörelserna dagarna efter."""
import sys, pickle, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
H = (1, 5, 21)                      # handelsdagar framåt
HL = (2, 5, 15, 45, 130)            # halveringstider för medel bakåt
VARM_MATT, VARM_MARKNAD, GOLV = 250, 500, 0.02
FALLEN = {'fall21': (21, -0.10), 'fall252': (252, -0.20)}   # dagens lägsta mot stängningen dag t
NARA = 0.95                         # nära toppen = inom 5 % från högsta stängning på 252 dagar
TAK = 400                           # ett dagsmått kapas vid 400 gånger marknadens långtidsnivå (trasiga kurser)
STEG = {1: 1, 5: 2, 21: 3, 'fall21': 3, 'fall252': 5}       # hur glest överlappande dagar tränas
USA = {'_GSPC', '_NDX', '_IXIC', '_DJI', '_RUT'}            # stänger sist; fonderna handlas också i USA
MATBRUS = {'T': 0.05, 'H': 0.35, 'C': 2.0}
AR0, AR1 = 2005, 2026
SETS = ('C', 'H', 'T', 'HV', 'TV')
KAND = [(m, hl) for m in ('lin', 'trad') for hl in (5, 20)]   # två sorters modell, två takter att glömma

def ewm(x, hl): return pd.Series(x).ewm(halflife=hl, adjust=True, ignore_na=True).mean().values

def skala(r2, v, kalla=None):
    """Mätarens nivå rättas mot kvadrerade avkastningar, bara med dagar före t. Okänd de första 250 dagarna per källa."""
    c = np.full(len(v), np.nan); ok = np.isfinite(v) & np.isfinite(r2); kalla = np.where(ok, 'x', '') if kalla is None else np.asarray(kalla, dtype=object)
    lam = 0.5 ** (1 / 2000)
    for k in pd.unique(kalla):
        if k == '' or k is None: continue
        i = np.where(ok & (kalla == k))[0]
        if len(i) <= VARM_MATT: continue
        a = pd.Series(r2[i]).ewm(alpha=1 - lam, adjust=True).mean().shift(1).values; b = pd.Series(v[i]).ewm(alpha=1 - lam, adjust=True).mean().shift(1).values
        q = np.clip(a / b, 0.5, 2.5); q[:VARM_MATT] = np.nan; c[i] = q
    return c

def marknad(d):
    """Alla serier för en marknad: skalade mått, bästa mått, mål och egenskaper."""
    r, r2, C, L = d.r.values, d.vC.values, d.C.values, d.L.values; n = len(d); lr = np.log(C)
    V = np.full(n, np.nan)
    if n > VARM_MATT:
        start = np.nanmean(r2[:VARM_MATT]); lam = 0.5 ** (1 / 1000); v = start; V[VARM_MATT - 1] = v
        for t in range(VARM_MATT, n): v = lam * v + (1 - lam) * min(r2[t], TAK * v); V[t] = v
    vH, vT = d.vH.values * skala(r2, d.vH.values), d.vT.values * skala(r2, d.vT.values, d.srcT.values)
    typ = np.where(np.isfinite(vT), 'T', np.where(np.isfinite(vH), 'H', 'C')); kl = lambda v: np.clip(v, GOLV * V, TAK * V)
    m = {'C': kl(r2)}; m['H'] = np.where(np.isfinite(vH), kl(vH), m['C']); m['T'] = np.where(np.isfinite(vT), kl(vT), m['H'])
    basta = m['T']; ut = {'V': V, 'typ': typ, 'basta': basta}
    cs = np.concatenate([[0.0], np.cumsum(np.nan_to_num(basta))]); cr = np.concatenate([[0.0], np.cumsum(r2)])
    for h in H:
        y = np.full(n, np.nan); z = np.full(n, np.nan)
        if n > h: y[:n - h] = (cs[1 + h:] - cs[1:n - h + 1]) / h; z[:n - h] = (cr[1 + h:] - cr[1:n - h + 1]) / h
        ut['y%d' % h] = y; ut['ycc%d' % h] = z
    for k, (h, grans) in FALLEN.items():
        fall = np.full(n, np.nan)
        if n > h: w = np.lib.stride_tricks.sliding_window_view(L[1:], h).min(axis=1); fall[:n - h] = (w / C[:n - h] - 1 <= grans).astype(float)
        ut[k] = fall
    topp = pd.Series(C).rolling(252, min_periods=60).max().values; botten = pd.Series(C).rolling(252, min_periods=60).min().values
    ut['nara'] = C >= NARA * topp
    sV = np.sqrt(V); f = {}
    for k in 'CHT':
        x = m[k] / V; f['x%s0' % k] = np.log(x + (0.05 if k == 'C' else 0.0))
        for hl in HL: f['x%s%d' % (k, hl)] = np.log(ewm(np.where(np.isfinite(x), x, np.nan), hl))
    z = r / sV
    for hl in (2, 5, 15, 45): f['r%d' % hl] = ewm(np.where(np.isfinite(z), z, np.nan), hl)
    ned = np.where(np.isfinite(z), np.minimum(z, 0) ** 2, np.nan); tot = np.where(np.isfinite(z), z ** 2, np.nan)
    for hl in (2, 15): f['ned%d' % hl] = np.log((ewm(ned, hl) + 0.02) / (ewm(tot, hl) + 0.04))
    f['topp'] = np.log(C / topp) / (sV * np.sqrt(252)); f['botten'] = np.log(C / botten) / (sV * np.sqrt(252))
    ut['f'] = f; ut['ok'] = np.arange(n) >= VARM_MARKNAD; return ut

BAS = ['r2', 'r5', 'r15', 'r45', 'ned2', 'ned15', 'topp', 'botten']
def namn(s):
    n = list(BAS)
    for k in 'CHT'[:{'C': 1, 'H': 2, 'T': 3}[s[0]]]: n += ['x%s0' % k] + ['x%s%d' % (k, hl) for hl in HL] + ['g%s0' % k, 'g%s2' % k, 'g%s15' % k]
    if s.endswith('V'): n += ['vix', 'vix5', 'vixgap']
    return n

def namn_fall(s): return namn(s) + ['lnV']          # fallet är ett bestämt antal procent, därför behövs nivån

def fri(P):
    """Samma kurser utan tick, varken som indata eller som mål. Det här får köras löpande."""
    return {s: d.assign(vT=np.nan, srcT='') for s, d in P.items()}

def bygg(P, INDEX, FONDER, VIX):
    """Samlar allt i en tabell. Världsläget (g) är medel över börserna samma datum, minst tre börser, annars den egna."""
    M = {s: marknad(P[s]) for s in INDEX + FONDER if len(P[s]) > VARM_MARKNAD + 50}
    ram = lambda k: pd.DataFrame({s: pd.Series(M[s]['f'][k], index=P[s].index) for s in INDEX if s in M}).sort_index()
    G = {}
    for k in 'CH':
        for hl in (0, 2, 15): R = ram('x%s%d' % (k, hl)).replace([np.inf, -np.inf], np.nan); G['g%s%d' % (k, hl)] = R.mean(axis=1).where(R.notna().sum(axis=1) >= 3)
    for hl in (0, 2, 15): G['gT%d' % hl] = pd.Series(M['_GSPC']['f']['xT%d' % hl], index=P['_GSPC'].index) if '_GSPC' in M else G['gH%d' % hl]
    vx = np.log((VIX.close / 100) ** 2 / 252); VS = pd.Series(np.log(M['_GSPC']['V']), index=P['_GSPC'].index) if '_GSPC' in M else None
    delar = []
    for s in M:
        ix = P[s].index; m = M[s]; d = pd.DataFrame(m['f'], index=ix)
        us = s in USA or s in FONDER; sen = lambda g: (g.dropna() if us else g.dropna().pipe(lambda q: pd.Series(q.values, index=q.index + pd.Timedelta(days=1)))).reindex(ix, method='ffill', tolerance=pd.Timedelta(days=7)).values
        for k, g in G.items(): d[k] = sen(g); e = d['x' + k[1:]]; d[k] = np.where(np.isfinite(d[k]), d[k], e)
        if VS is not None:
            d['vix'] = sen(vx - VS.reindex(vx.index, method='ffill')); d['vix5'] = sen(vx - vx.shift(5))
            d['vix'] = np.where(np.isfinite(d.vix), d.vix, d.gH15); d['vix5'] = np.where(np.isfinite(d.vix5), d.vix5, 0.0); d['vixgap'] = d.vix - d.gH15
        else: d['vix'] = d.gH15; d['vix5'] = 0.0; d['vixgap'] = 0.0
        d['lnV'] = 0.5 * np.log(m['V'] * 252)
        for k in ['V', 'basta'] + list(FALLEN) + ['y%d' % h for h in H] + ['ycc%d' % h for h in H]: d[k] = m[k]
        d['typ'] = m['typ']; d['nara'] = m['nara']; d['s'] = s; d['datum'] = ix; d['pos'] = np.arange(len(ix)); n = len(ix)
        for h in H + (252,): d['klar%d' % h] = pd.Series(ix).shift(-h).values                     # dagen då målet är färdigmätt
        delar.append(d[m['ok']])
    T = pd.concat(delar, ignore_index=True); T['s'] = pd.Categorical(T.s, categories=list(M)); T['typ'] = pd.Categorical(T.typ, categories=['C', 'H', 'T'])
    kol = sorted(set(sum((namn_fall(s) for s in SETS), []))); T[kol] = T[kol].replace([np.inf, -np.inf], np.nan).clip(-12, 12).astype(np.float32); return T

# ---------- modellerna
class Lin:
    """Loglinjär gammaregression med ridge, egen lösare: förlusten är QLIKE."""
    def __init__(self, lam=1e-3): self.lam = lam
    def fit(self, X, y, w):
        X = np.asarray(X, np.float64); w = w / w.sum(); self.m = (w[:, None] * X).sum(0); self.sd = np.sqrt((w[:, None] * (X - self.m) ** 2).sum(0)) + 1e-9
        Z = np.column_stack([np.ones(len(X)), (X - self.m) / self.sd]); R = np.eye(Z.shape[1]) * self.lam; R[0, 0] = 0
        A = np.linalg.inv(Z.T @ (w[:, None] * Z) + R); b = np.zeros(Z.shape[1]); b[0] = np.log((w * y).sum())
        def f(b): e = np.clip(Z @ b, -12, 12); return (w * (y * np.exp(-e) + e)).sum() + 0.5 * self.lam * (b[1:] ** 2).sum()
        f0 = f(b)
        for _ in range(60):
            g = Z.T @ (w * (y * np.exp(-np.clip(Z @ b, -12, 12)) - 1)) - R @ b; steg = A @ g; s = 1.0
            while s > 1e-4 and f(b + s * steg) > f0: s /= 2
            b = b + s * steg; f1 = f(b)
            if f0 - f1 < 1e-10: break
            f0 = f1
        self.b = b; return self
    def predict(self, X): return np.exp(np.clip(self.b[0] + ((np.asarray(X, np.float64) - self.m) / self.sd) @ self.b[1:], -4, 5))

class Logit:
    def __init__(self, lam=1e-3): self.lam = lam
    def fit(self, X, y, w):
        X = np.asarray(X, np.float64); w = w / w.sum(); self.m = (w[:, None] * X).sum(0); self.sd = np.sqrt((w[:, None] * (X - self.m) ** 2).sum(0)) + 1e-9
        Z = np.column_stack([np.ones(len(X)), (X - self.m) / self.sd]); R = np.eye(Z.shape[1]) * self.lam; R[0, 0] = 0; p0 = np.clip((w * y).sum(), 1e-4, 1 - 1e-4); b = np.zeros(Z.shape[1]); b[0] = np.log(p0 / (1 - p0))
        for _ in range(40):
            p = 1 / (1 + np.exp(-np.clip(Z @ b, -30, 30))); g = Z.T @ (w * (y - p)) - R @ b; steg = np.linalg.solve(Z.T @ ((w * p * (1 - p))[:, None] * Z) + R + 1e-10 * np.eye(len(b)), g); b = b + np.clip(steg, -2, 2)
            if np.abs(steg).max() < 1e-8: break
        self.b = b; return self
    def predict(self, X): return 1 / (1 + np.exp(-np.clip(self.b[0] + ((np.asarray(X, np.float64) - self.m) / self.sd) @ self.b[1:], -30, 30)))

def trad(fall=False):
    from sklearn.ensemble import HistGradientBoostingRegressor as R, HistGradientBoostingClassifier as K
    p = dict(learning_rate=0.08, max_iter=100, max_leaf_nodes=16, min_samples_leaf=400, l2_regularization=10.0, max_bins=127, early_stopping=False, random_state=20261231)
    return K(**p) if fall else R(loss='gamma', **p)

def vikt(T, h, ref, hl):
    ar = (ref - T.datum).dt.days.values / 365.25; m = T.typ.astype(str).map(MATBRUS).values.astype(float)
    return 0.5 ** (ar / hl) / (0.3 + m / h)

def trana(T, s, h, slut, modell, hl, urval=None, fall=None, fran=None):
    """Tränar på allt som var färdigmätt före 'slut'. Målet delas med marknadens egen långtidsnivå V."""
    if fall: h = FALLEN[fall][0]
    k = fall or 'y%d' % h; i = (T['klar%d' % h] < slut) & T[k].notna(); steg = STEG[fall or h]
    if fran is not None: i &= T.datum >= fran
    if urval is not None: i &= T.s.isin(urval)
    if steg > 1: i &= (T.pos % steg == 0)
    D = T[i]; X = D[namn_fall(s) if fall else namn(s)].values; w = vikt(D, h, slut, hl)
    if fall:
        y = D[k].values
        if modell == 'lin': return Logit().fit(X, y, w)
        m = trad(True).fit(X, y, sample_weight=w / w.mean()); m.predict_ = lambda Z: m.predict_proba(Z)[:, 1]; return m
    y = np.clip(D[k].values / D.V.values, 1e-3, 200)
    return Lin().fit(X, y, w) if modell == 'lin' else trad().fit(X, y, sample_weight=w / w.mean())

def spa(m, X, fall=False): return (m.predict_(X) if hasattr(m, 'predict_') else m.predict(X)) if fall else np.clip(m.predict(X), 0.02, 100)
