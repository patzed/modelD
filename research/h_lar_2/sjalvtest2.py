"""H-LAR-2, självprov på en påhittad värld. python3 -I sjalvtest2.py <pylib> <h_lar_1> <h_lar_2> <mapp med H-LAR-1:s självprov v3> <utmapp> <del 1-3>
1: ingen läcka och rätt fördröjning · 2: en inlagd förvarning ska hittas · 3: slumpserier ska inte få stöd"""
import sys, os; sys.path[:0] = sys.argv[1:4]
import pickle, subprocess, numpy as np, pandas as pd, lar, doma, ny, doma2
L, K1, K2, V, UT, DEL = sys.argv[1:7]; fel = 0; os.makedirs(UT, exist_ok=True); D = pickle.load(open(V + '/panel.pkl', 'rb')); ix = D['P']['_GSPC'].index; g = np.random.default_rng(77)
def kolla(namn, ok, mer=''):
    global fel; fel += (not ok); print('OK ' if ok else 'FEL', namn, mer, flush=True)
def ar1(fi, n): x = np.zeros(n); e = g.normal(size=n); [x.__setitem__(t, fi * x[t - 1] + e[t]) for t in range(1, n)]; return x
U = {k: pd.Series(ar1(0.97, len(ix)) if k in ny.NIVA else 0.01 * g.normal(size=len(ix)), index=ix) for L_ in ny.GRUPP.values() for k in L_}
if DEL == '1':
    E = ny.egenskaper(U); T = pd.DataFrame({'datum': ix[2000:2100]}); a = ny.lagg_till(T, E); d = ix[2050]; U2 = {k: v.copy() for k, v in U.items()}
    for v in U2.values(): v[v.index >= d] *= -3
    b = ny.lagg_till(T, ny.egenskaper(U2)); lika = np.isclose(a.values, b.values).all(1); kolla('dagens nya tal syns först nästa dag', lika[:51].all() and not lika[51:].any(), str(int(lika.sum()))); kolla('rätt värde: gårdagens', np.isclose(a['VVIX_niva'].values[50], E['VVIX_niva'][ix[2049]]))
    U3 = {k: v[v.index < ix[2030]] for k, v in U.items()}; c = ny.lagg_till(T, ny.egenskaper(U3)); kolla('källa som har slutat blir normalt läge', (c.values[40:] == 0).all() and np.allclose(c.values[:31], a.values[:31])); kolla('alla nya tal finns med', len(ny.ny_namn(E)) == len(E) == 3 * 10 + 2 * 8, len(E))
    from sklearn.linear_model import GammaRegressor, LogisticRegression
    X = g.normal(size=(30000, 6)); w = g.uniform(.2, 2, 30000); m = np.average(X, axis=0, weights=w); sd = np.sqrt(np.average((X - m) ** 2, axis=0, weights=w)); sd[3:] /= np.sqrt(1e-3 / ny.LAM_NY); Z = (X - m) / sd
    y = np.exp(X @ [.4, -.2, 0, 0, .3, 0]) * g.gamma(2, .5, 30000); kolla('regressionen = scikit-learn med hårdare krympning', np.allclose(ny.Lin2(3).fit(X, y, w).predict(X), GammaRegressor(alpha=1e-3, tol=1e-10, max_iter=9000).fit(Z, y, sample_weight=w).predict(Z), rtol=1e-3))
    e = (g.uniform(size=30000) < 1 / (1 + np.exp(3 - X @ [.8, 0, .3, 0, .5, 0]))).astype(float); kolla('fallmodellen = scikit-learn med hårdare krympning', np.allclose(ny.Logit2(3).fit(X, e, w).predict(X), LogisticRegression(C=1 / (1e-3 * w.sum()), tol=1e-10, max_iter=9000).fit(Z, e, sample_weight=w).predict_proba(Z)[:, 1], atol=1e-4))
else:
    if DEL == '2':                                                  # en serie som vet något om de kommande två veckorna: ska hittas
        v = np.log(D['P']['_GSPC'].vC.values + 1e-6); f = pd.Series(v[::-1]).rolling(10).mean().values[::-1]; x = np.nan_to_num(np.append(f[2:], [0, 0]), nan=np.nanmean(f)); U['VVIX'] = pd.Series(x + 0.3 * g.normal(size=len(x)), index=ix)
    pickle.dump(U, open(UT + f'/extra{DEL}.pkl', 'wb')); W = UT + f'/v{DEL}'; miljo = dict(os.environ, ARBETARE='2')
    for q in ('motor', 'fall', 'kontroll-motor', 'kontroll-fall'): subprocess.run([sys.executable, '-I', K2 + '/ny.py', V + '/panel.pkl', L, K1, UT + f'/extra{DEL}.pkl', W, q], check=True, env=miljo, stdout=subprocess.DEVNULL)
    u = doma2.huvud(V, W); [print('   ', k, r['DOM'], '%.4f [%.4f, %.4f] p %.4f' % (r['effekt'], r['lo'], r['hi'], r['p'])) for k, r in u['huvud'].items()]; print('    vikt på nya', u['bisaker']['vikt på de nya kandidaterna'][5])
    if DEL == '2': kolla('hittar den inlagda förvarningen', u['huvud']['N1']['DOM'] == 'STÖD')
    else: kolla('slumpserier får inte stöd', u['huvud']['N1']['DOM'] != 'STÖD' and u['huvud']['N2']['DOM'] != 'STÖD'); kolla('slumpserier förstör inte motorn', u['huvud']['N1']['effekt'] > -0.02, '%.4f' % u['huvud']['N1']['effekt'])
print('KLART del', DEL, 'fel:', fel); sys.exit(1 if fel else 0)
