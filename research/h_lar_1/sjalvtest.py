"""H-LAR-1, självprov på påhittade marknader. python3 -I sjalvtest.py <pylib> <kodmapp> <tom mapp> <del 1-4>"""
import sys, os
os.environ.setdefault('OMP_NUM_THREADS', '1'); sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
import pickle, json, subprocess, numpy as np, pandas as pd, lar, bygg_panel, doma
UT = sys.argv[3]; os.makedirs(UT, exist_ok=True); K = sys.argv[2]; fel = 0
def kolla(namn, ok, mer=''):
    global fel; fel += (not ok); print('OK ' if ok else 'FEL', namn, mer, flush=True)
IX, FO = ['_GSPC', '_DJI', '_GDAXI', '_N225', '_FTSE', '_OMX'], ['SPY', 'EWG', 'EWJ', 'XLF']
def varld(fro=1, dagar=7000, steg=40, tickbrus=0.0, driv=False):
    """Slumpmässig volatilitet: snabb och trög del, gemensam faktor, nedgångar höjer risken. Dagsvägen har 'steg' steg."""
    g = np.random.default_rng(fro); ix = pd.bdate_range('2000-01-03', periods=dagar); n = dagar; a = np.zeros(n); P = {}
    for t in range(1, n): a[t] = 0.985 * a[t - 1] + 0.12 * g.normal()
    gem = g.normal(size=n)
    for s in IX + FO:
        b = np.zeros(n); r = np.zeros(n); O = np.zeros(n); H = np.zeros(n); L = np.zeros(n); C = np.zeros(n); rv = np.zeros(n); pris = np.log(100.0); chock = 0.0; bas = np.log(0.009 * np.exp(0.2 * g.normal()))
        for t in range(n):
            vikt = 0.35 if (driv and t > n // 3) else 0.9; b[t] = (0.75 if driv and t > n // 3 else 0.92) * b[t - 1] + 0.20 * g.normal() - 0.12 * chock if t else 0
            sig = np.exp(bas + vikt * a[t] + b[t]); natt = 0.45 * sig * (0.6 * gem[t] + 0.8 * g.normal()); e = g.normal(size=steg); e = np.sqrt(0.5) * gem[t] / np.sqrt(steg) + np.sqrt(0.5) * e; dv = 0.9 * sig / np.sqrt(steg) * e
            v = pris + natt + np.concatenate([[0], np.cumsum(dv)]); O[t], C[t], H[t], L[t] = v[0], v[-1], v.max(), v.min(); rv[t] = (dv ** 2).sum(); r[t] = v[-1] - pris; chock = r[t] / sig; pris = v[-1]
        d = pd.DataFrame({'open': np.exp(O), 'high': np.exp(H), 'low': np.exp(L), 'close': np.exp(C), 'adj': np.exp(C)}, index=ix); q = bygg_panel.dagsmatt(d); q['vT'] = rv[1:] * np.exp(tickbrus * g.normal(size=n - 1)) + q.natt2; q['srcT'] = 'risklab'; P[s] = q
    vix = pd.DataFrame({'close': 100 * np.sqrt(252 * P['_GSPC'].vC.ewm(halflife=10).mean() * 1.3)}); return dict(P=P, INDEX=IX, FONDER=FO, VIX=vix, info={})
DEL = sys.argv[4]
if DEL == '1':
    D = varld(1, 3500); T = lar.bygg(D['P'], IX, FO, D['VIX']); d = D['P']['_GDAXI']; m = lar.marknad(d); b, C, L = m['basta'], d.C.values, d.L.values
    t = [700, 1500, 3000]; kolla('mål 5 dagar', all(np.isclose(m['y5'][i], b[i + 1:i + 6].mean()) for i in t)); kolla('mål 21 dagar', all(np.isclose(m['y21'][i], b[i + 1:i + 22].mean()) for i in t)); kolla('neutralt mål', all(np.isclose(m['ycc5'][i], (d.r.values[i + 1:i + 6] ** 2).mean()) for i in t))
    kolla('fall 21 dagar', all(m['fall21'][i] == float(L[i + 1:i + 22].min() / C[i] - 1 <= -0.10) for i in range(600, 3400))); kolla('målets slut saknas', np.isnan(m['y21'][-21:]).all() and np.isfinite(m['y21'][-22]))
    x = T[(T.s == '_GDAXI')]; j = x.index[100]; kolla('klar-datum', x.klar21.iloc[100] == d.index[x.pos.iloc[100] + 21])
    # läcka: ändra allt efter brytdagen
    bryt = pd.Timestamp('2009-06-30'); g = np.random.default_rng(5); D2 = dict(D, P={k: v.copy() for k, v in D['P'].items()}, VIX=D['VIX'].copy())
    for k, v in D2['P'].items():
        i = v.index > bryt
        for c in ('r', 'vC', 'vH', 'vT', 'natt2'): v.loc[i, c] = v.loc[i, c] * g.uniform(0.2, 5, i.sum())
        v.loc[i, 'C'] = v.loc[i, 'C'] * g.uniform(0.5, 2, i.sum()); v.loc[i, 'L'] = v.loc[i, 'C'] * 0.9
    D2['VIX'].loc[D2['VIX'].index > bryt, 'close'] *= 3; T2 = lar.bygg(D2['P'], IX, FO, D2['VIX']); kol = sorted(set(sum((lar.namn(s) for s in lar.SETS), []))) + ['V']; a, c = T[T.datum <= bryt], T2[T2.datum <= bryt]
    kolla('ingen läcka i egenskaperna', len(a) == len(c) and np.allclose(a[kol].values.astype(float), c[kol].values.astype(float), rtol=1e-6, atol=1e-6)); 
    q1, q2 = lar.trana(T, 'TV', 21, bryt, 'lin', 20), lar.trana(T2, 'TV', 21, bryt, 'lin', 20); z = a[lar.namn('TV')].values[-500:]; kolla('ingen läcka i träningen', np.allclose(q1.predict(z), q2.predict(z), rtol=1e-8)); z = a[lar.namn_fall('TV')].values[-500:]; q1, q2 = lar.trana(T, 'TV', 21, bryt, 'lin', 20, fall='fall21'), lar.trana(T2, 'TV', 21, bryt, 'lin', 20, fall='fall21'); kolla('ingen läcka i falldelen', np.allclose(q1.predict(z), q2.predict(z), rtol=1e-8))
    D3 = dict(D, P={k: v.copy() for k, v in D['P'].items()}); v = D3['P']['_GDAXI']; v['r'] *= 2; v[['vC', 'vH', 'vT', 'natt2']] *= 4; q = lar.trana(T, 'HV', None, pd.Timestamp('2012-01-01'), 'lin', 20, fall='fall21'); T3 = lar.bygg(D3['P'], IX, FO, D['VIX']); i = (T.s == '_GDAXI').values; kolla('dubbla rörelser ger högre fallrisk', q.predict(T3[lar.namn_fall('HV')].values[i]).mean() > 1.3 * q.predict(T[lar.namn_fall('HV')].values[i]).mean())
    u = T[(T.s == '_N225')]; w = T[T.s == '_DJI']; G = pd.DataFrame({k: T[T.s == k].set_index('datum').xC0 for k in IX}).mean(axis=1); dt = pd.Timestamp('2010-03-10'); kolla('Tokyo ser gårdagens världsläge, New York dagens', np.isclose(u.set_index('datum').gC0[dt], G[dt - pd.Timedelta(days=1)], atol=1e-4) and np.isclose(w.set_index('datum').gC0[dt], G[dt], atol=1e-4))
if DEL == '2':
    from sklearn.linear_model import GammaRegressor, LogisticRegression
    g = np.random.default_rng(3); X = g.normal(size=(20000, 6)); X[:, 1] = X[:, 0] + 0.3 * X[:, 1]; y = np.exp(X @ [.5, -.3, .2, 0, 0, .1]) * g.gamma(2, .5, 20000); w = g.uniform(.2, 2, 20000); sd = np.sqrt(np.average((X - np.average(X, axis=0, weights=w)) ** 2, axis=0, weights=w)); Z = (X - np.average(X, axis=0, weights=w)) / sd
    a = lar.Lin(1e-3).fit(X, y, w).predict(X); b = GammaRegressor(alpha=1e-3, tol=1e-9, max_iter=5000).fit(Z, y, sample_weight=w).predict(Z); kolla('gammaregression = scikit-learn', np.allclose(a, b, rtol=1e-3), '%.1e' % np.abs(a / b - 1).max())
    e = (g.uniform(size=20000) < 1 / (1 + np.exp(-(X @ [1, 0, .5, 0, 0, 0] - 3)))).astype(float); a = lar.Logit(1e-3).fit(X, e, w).predict(X); b = LogisticRegression(C=1 / (1e-3 * w.sum()), tol=1e-10, max_iter=5000).fit(Z, e, sample_weight=w).predict_proba(Z)[:, 1]; kolla('logit = scikit-learn', np.allclose(a, b, atol=1e-4), '%.1e' % np.abs(a - b).max())
    n = 3000; L = np.column_stack([g.exponential(.30, n), g.exponential(.25, n)]); dt = pd.Series(pd.bdate_range('2005-01-03', periods=n)); kl = dt.shift(-21).fillna(pd.Timestamp('2100-01-01')); W = doma.vikter(L, kl, dt); L2 = L.copy(); L2[1500:] *= 9; W2 = doma.vikter(L2, kl, dt); kolla('vikterna ser bara färdiga facit', np.allclose(W[:1522], W2[:1522]) and not np.allclose(W[1600:], W2[1600:])); kolla('vikterna hittar den bättre', W[1000:, 1].mean() > 0.85, '%.2f' % W[1000:, 1].mean()); kolla('vikterna börjar lika', np.allclose(W[0], 0.5))
    fa = []; tk = []
    for k in range(400):
        x = np.zeros(1500); z = g.normal(size=1500)
        for t in range(1, 1500): x[t] = 0.9 * x[t - 1] + z[t]
        r = doma.boot(x, np.ones(1500), 63, seed=k, b=400); fa.append(r['p'] < 0.05); tk.append(r['lo'] <= 0 <= r['hi'])
    kolla('falskt larm nära 5 %', 0.02 <= np.mean(fa) <= 0.11, '%.3f' % np.mean(fa)); kolla('intervallet täcker', np.mean(tk) > 0.87, '%.3f' % np.mean(tk)); kolla('Holm', doma.holm({'a': .01, 'b': .04, 'c': .03}) == {'a': .03, 'c': .06, 'b': .06})
    import importlib; sys.argv = ['x', 'x', sys.argv[1], sys.argv[2], UT]; rv = importlib.import_module('rivaler'); s2 = 1e-4; r = np.zeros(20000)
    for t in range(20000): r[t] = np.sqrt(s2) * g.normal(); s2 = 1e-6 + (0.04 + 0.08 * (r[t] < 0)) * r[t] ** 2 + 0.91 * s2
    p, _ = rv.gjr_fit(r, [(0.03, 0.10, 0.90)]); kolla('GJR hittar rätt', abs(p[0] - .04) < .02 and abs(p[1] - .08) < .03 and abs(p[2] - .91) < .02, str(np.round(p, 3))); f = np.abs(g.normal(size=2000)) + .1; y = f * 2; y2 = y.copy(); y2[1200:] *= 5; kolla('nivårättning utan framtid', np.allclose(rv.nivaratt(f, y, None, 21)[:1222], rv.nivaratt(f, y2, None, 21)[:1222]) and np.isclose(rv.nivaratt(f, y, None, 21)[1900], 2 * f[1900]))
    e = np.array([0, 0, 1, 1.]); kolla('AUC', doma.auc(e, np.array([.1, .2, .3, .4])) == 1 and doma.auc(e, np.array([.4, .3, .2, .1])) == 0)
    T = pd.DataFrame({'s': ['A'] * 600 + ['B'] * 600, 'datum': list(pd.bdate_range('2004-01-01', periods=600)) * 2}); T['klar21'] = T.groupby('s').datum.shift(-21); T['fall21'] = np.where(T.s == 'A', 1.0, 0.0); T.loc[T.klar21.isna(), 'fall21'] = np.nan; b = doma.basfall(T, 'fall21', 21, np.ones(1200, bool)); T3 = T.copy(); T3.loc[(T3.datum > '2005-01-01'), 'fall21'] = 1 - T3.fall21; b3 = doma.basfall(T3, 'fall21', 21, np.ones(1200, bool)); i = (T.datum <= '2005-01-01').values; kolla('bastalet lär av det förflutna, inte framtiden', np.allclose(b[i], b3[i]) and b[599] > b[1199] and not np.allclose(b[~i], b3[~i]))
    dg = pd.bdate_range('2010-01-04', periods=600); e = doma.lage(np.full(600, 1e-4), np.full(600, 1e-4), pd.Series(dg)); kolla('extra andel: 1,25·0,8 = 1,0', np.allclose(e, 1.0)); e = doma.lage(np.full(600, .25e-4), np.full(600, 1e-4), pd.Series(dg)); kolla('låg risk ger taket 150 %, bytet sker en fredag', e[-1] == 1.5 and dg[np.argmax(e > 1)].dayofweek == 4 and e.min() == 1.0)
if DEL in ('3', '4'):
    D = varld(11 if DEL == '3' else 12, 7000, tickbrus=0.0 if DEL == '3' else 1.2, driv=DEL == '3'); U = f'{UT}/v{DEL}'; os.makedirs(U, exist_ok=True)
    if DEL == '3': pickle.dump(D, open(U + '/panel.pkl', 'wb'))
    if DEL == '4':                                                   # tickmåttet är här bara dagsmåttet plus brus: ingen ny kunskap
        g = np.random.default_rng(8)
        for v in D['P'].values(): v['vT'] = v.vH * np.exp(1.0 * g.normal(size=len(v)))
        pickle.dump(D, open(U + '/panel.pkl', 'wb'))
    g = np.random.default_rng(4); x = D['P']['_GSPC']; ex = pd.DataFrame({'datum': x.index, 'bors': 'S&P 500 med utdelning', 'v8_2_1': 1, 'v8_3': 1, 'kapital_bh': np.exp(x.r.cumsum() + 0.0003 * np.arange(len(x))).values}); ex['kapital_8_2_1'] = ex['kapital_8_3'] = ex.kapital_bh; ex.to_csv(U + '/exit.csv.gz', index=False)
    open(U + '/ff.csv', 'w').write('rubrik\n' + ''.join('%s,0.1,0,0,0.01\n' % t.strftime('%Y%m%d') for t in x.index))
    miljo = dict(os.environ, ARBETARE='2'); py = [sys.executable, '-I']
    for q in ('motor-C', 'motor-H', 'motor-T', 'motor-HV', 'motor-TV', 'fall-HV', 'fall-TV'):
        fil = f'{U}/{q}.npz'                                          # det som redan är kört med samma kod görs inte om
        if not (os.path.exists(fil) and os.path.getmtime(fil) > max(os.path.getmtime(f'{K}/{f}') for f in ('lar.py', 'kor.py', 'bygg_panel.py'))): subprocess.run(py + [K + '/kor.py', U + '/panel.pkl', sys.argv[1], K, U, q], check=True, env=miljo, stdout=subprocess.DEVNULL)
    subprocess.run(py + [K + '/rivaler.py', U + '/panel.pkl', sys.argv[1], K, U], check=True, env=miljo, stdout=subprocess.DEVNULL); doma.BORS = {'S&P 500 med utdelning': '_GSPC'}; u = doma.huvud(U + '/panel.pkl', U, U + '/ff.csv', U + '/exit.csv.gz'); P = u['huvud']
    for k, r in P.items(): print('   ', k, r['DOM'], '%.4f [%.4f, %.4f] p %.4f' % (r['effekt'], r['lo'], r['hi'], r['p']))
    if DEL == '3': kolla('hittar att tick är bättre', P['P1']['DOM'] == 'STÖD'); kolla('hittar att högsta/lägsta är bättre', P['P2']['DOM'] == 'STÖD'); kolla('hittar att omträning hjälper när världen ändras', P['P4']['DOM'] == 'STÖD')
    else: kolla('värdelöst tickmått får inte stöd', P['P1']['DOM'] != 'STÖD', P['P1']['DOM'])
print('KLART del', DEL, 'fel:', fel); sys.exit(1 if fel else 0)
