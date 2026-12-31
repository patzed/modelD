"""H-LAR-FRAMAT-1, självprov: läcka, månadsurval och domprogram. Säger inget om hur bra motorn är.
python3 -I sjalvtest_framat.py <mapp med yahoo/> <pylib> <h_lar_1> <arbetsmapp>"""
import os, sys, subprocess, json
DATA, PY, K1, UT = [os.path.abspath(x) for x in sys.argv[1:5]]; HAR = os.path.dirname(os.path.abspath(__file__)); os.makedirs(UT, exist_ok=True); sys.argv = ['framat.py', DATA, PY, K1, UT, '2026-12-30']; sys.path[:0] = [K1, PY, HAR]
import numpy as np, pandas as pd, framat, lar, doma, utmanare; fel = 0
def kolla(namn, ok, mer=''):
    global fel; fel += not ok; print('OK ' if ok else 'FEL', namn, mer, flush=True)
# 1. läcka: alla kurser efter 30 september ändras. Septembers gissningar ska vara exakt desamma
P, VIX, _ = framat.panel(); IX = [s for s in framat.bygg_panel.INDEX if s in P][:12]; FO = [s for s in framat.bygg_panel.FONDER if s in P][:4]; d = pd.Timestamp('2026-09-30'); g = np.random.default_rng(1); P2, V2 = {}, VIX.copy()
for s in IX + FO:
    q = P[s].copy(); i = q.index > d; n = i.sum(); q.loc[i, ['r', 'vC', 'vH', 'natt2']] = q.loc[i, ['r', 'vC', 'vH', 'natt2']].values * g.uniform(.2, 5, (n, 4)); q.loc[i, 'C'] *= g.uniform(.5, 2, n); q.loc[i, 'L'] = q.loc[i, 'C'] * .8; P2[s] = q
V2.loc[V2.index > d, 'close'] *= 3; a, b = pd.Timestamp('2026-09-01'), pd.Timestamp('2026-10-01'); sen = pd.Timestamp('2026-11-01'); U = {}
for namn, PP, VV in (('a', P, VIX), ('b', P2, V2)):
    framat.T = lar.bygg(PP, IX, FO, VV); U[namn] = [framat.en(('motor', a, b, h, k))[2] for h, k in ((1, ('lin', 5)), (21, ('trad', 20)))] + [framat.fall((a, b, 'trad'))[2], framat.bag((a, b, 21, 20, 0))[2], framat.bag((a, b, 'fall21', 20, 3))[2]] + [framat.bag((pd.Timestamp('2026-11-01'), pd.Timestamp('2026-12-01'), 5, 5, 1))[2]]
T = framat.T
kolla('ingen läcka: septembers gissningar oförändrade', all(np.array_equal(x, y) for x, y in zip(U['a'][:5], U['b'][:5])), '%d gissningar per modell' % len(U['a'][0])); kolla('provet märker ändringen i november', not np.allclose(U['a'][5], U['b'][5]))
# 2. månadsurvalet ligger fast när nya månader kommer till, och varje modell ser ungefär 70 %
m = np.arange(23000, 24330); kolla('månadsurvalet är fast', all(np.array_equal(utmanare.med(k, m)[:1300], utmanare.med(k, m[:1300])) for k in range(utmanare.ANTAL))); kolla('andel månader', all(.65 < utmanare.med(k, m).mean() < .75 for k in range(utmanare.ANTAL)), [round(float(utmanare.med(k, m).mean()), 2) for k in range(utmanare.ANTAL)]); kolla('modellerna ser olika månader', len({tuple(utmanare.med(k, m)) for k in range(utmanare.ANTAL)}) == utmanare.ANTAL)
kolla('tom period ger inget fel', len(framat.bag((sen, sen, 5, 5, 0))[2]) == 0 and len(framat.en(('motor', sen, sen, 1, ('trad', 5)))[2]) == 0 and len(framat.fall((sen, sen, 'trad'))[2]) == 0)
# 3. domprogrammet på påhittade gissningar
def varld(motor, utm, slut='2028-12-31', fran='2027-01-01', sann=0.35):
    dag = pd.bdate_range(fran, slut); R = []; g = np.random.default_rng(7)
    for s in ('A', 'B', 'C', 'D'):
        z = np.cumsum(g.normal(0, .1, len(dag))); z -= pd.Series(z).ewm(halflife=60).mean().values; f = np.exp(z); y = f[:, None] * g.gamma(4, .25, (len(dag), 3)); br = lambda sd: f * np.exp(g.normal(0, sd, len(dag))) if sd else f; p = np.clip(.04 * f ** 2, .001, .6); w = g.uniform(size=len(dag)) < p
        t = pd.DataFrame({'s': s, 'datum': dag, 'typ': 'H', 'V': 1e-4, 'nara': True, 'fall21': w.astype(float), 'p21': p, 'p21utm': p, 'bas21': .04}); M, B, L, W = br(motor), br(sann), br(sann), br(utm)
        for j, h in enumerate((1, 5, 21)): t[f'Y{h}'] = y[:, j]; t[f'motor{h}'] = M; t[f'fryst{h}'] = B; t[f'utm{h}'] = W; t[f'logHAR{h}'] = L
        R.append(t)
    return pd.concat(R)
def dom(t, ar):
    t.to_csv(UT + '/g.csv.gz', index=False); r = subprocess.run([sys.executable, '-I', '-W', 'ignore', HAR + '/dom_framat.py', UT + '/g.csv.gz', PY, K1, UT + '/d.json', str(ar)], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]; return json.load(open(UT + '/d.json'))
r = dom(varld(0, .35), 2028); kolla('bättre motor får STÖD i F1–F3', [r['huvud'][k]['DOM'] for k in ('F1', 'F2', 'F3')] == ['STÖD'] * 3, [round(r['huvud'][k]['effekt'], 3) for k in r['huvud']]); kolla('sämre utmanare tar inte över', not r['utmanaren']['gissningar']['TAR_OVER'])
t = varld(.35, 0); t['p21'] = t.bas21; r = dom(t, 2028); kolla('lika bra motor får inte STÖD', all(r['huvud'][k]['DOM'] != 'STÖD' for k in r['huvud']), [round(r['huvud'][k]['effekt'], 3) for k in r['huvud']]); kolla('bättre utmanare tar över', r['utmanaren']['gissningar']['TAR_OVER'], 'dagar %d' % r['utmanaren']['gissningar']['dagar'])
r = dom(varld(.35, 0, fran='2027-02-01'), 2027); kolla('för få dagar: tar inte över trots att den är bättre', not r['utmanaren']['gissningar']['TAR_OVER'] and r['utmanaren']['gissningar']['effekt'] > .01, 'dagar %d' % r['utmanaren']['gissningar']['dagar']); kolla('2027 prövas bara utmanaren', 'huvud' not in r); r = dom(varld(.35, 0), 2027); kolla('ett helt år räcker', r['utmanaren']['gissningar']['TAR_OVER'], 'dagar %d' % r['utmanaren']['gissningar']['dagar'])
print('KLART fel:', fel); sys.exit(1 if fel else 0)
