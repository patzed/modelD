"""H-LAR-1, steg 2: tränar om varje årsskifte 2005–2026 på allt som då var känt och gissar året efter.
python3 -I kor.py <panel.pkl> <pylib> <kodmapp> <utmapp> <del>     del: motor-<set> | fall-<set> | kurva-ar | kurva-antal"""
import os, sys
os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'); sys.path.insert(0, sys.argv[2]); sys.path.insert(0, sys.argv[3])
import pickle, time, json, multiprocessing as mp, numpy as np, pandas as pd, lar
panel, _, _, UT, DEL = sys.argv[1:6]; AR = range(lar.AR0, lar.AR1 + 1); dag = lambda a: pd.Timestamp('%d-01-01' % a)
qlike = lambda y, f: y / f - np.log(y / f) - 1

def motor(a):
    s, h, (m, hl), ar = a; q = lar.trana(T, s, h, dag(ar), m, hl); i = np.where((T.datum >= dag(ar)) & (T.datum < dag(ar + 1)))[0]; X = T[lar.namn(s)].values
    ut = dict(i=i, f=lar.spa(q, X[i]).astype(np.float32)); 
    if s == 'HV':                                                                # hur snabbt åldras en modell som inte tränas om?
        j = np.where((T.datum >= dag(ar)) & IND & T['y%d' % h].notna())[0]; f = lar.spa(q, X[j]); y = np.clip(T['y%d' % h].values[j] / T.V.values[j], 1e-3, 200)
        ut['alder'] = pd.Series(qlike(y, f)).groupby(T.datum.dt.year.values[j]).agg(['sum', 'size']).reset_index().values.tolist()
        if ar == lar.AR0: j = np.where(T.datum >= dag(ar))[0]; ut['frys_i'] = j; ut['frys'] = lar.spa(q, X[j]).astype(np.float32)
    return a, ut
def fall(a):
    s, k, m, ar = a; q = lar.trana(T, s, None, dag(ar), m, 20, fall=k); i = np.where((T.datum >= dag(ar)) & (T.datum < dag(ar + 1)))[0]
    return a, dict(i=i, f=lar.spa(q, T[lar.namn_fall(s)].values[i], True).astype(np.float32))
PROVAR = (2010, 2014, 2018, 2022)
def kurva(a):
    typ, h, m, ar, val, fro = a; kw = {}
    if typ == 'ar': kw['fran'] = dag(ar) - pd.Timedelta(days=round(365.25 * val)) if val else None
    else: rng = np.random.default_rng(fro); namn = [str(x) for x in T.s.cat.categories]; kw['urval'] = ['_GSPC'] + list(rng.permutation([x for x in namn if x != '_GSPC']))[:val - 1]
    q = lar.trana(T, 'HV', h, dag(ar), m, 20, **kw); j = np.where((T.datum >= dag(ar)) & (T.datum < dag(ar + 4)) & IND & T['y%d' % h].notna())[0]
    y = np.clip(T['y%d' % h].values[j] / T.V.values[j], 1e-3, 200); f = lar.spa(q, T[lar.namn('HV')].values[j]); return a, dict(summa=float(qlike(y, f).sum()), n=len(j))

if __name__ == '__main__':
    t0 = time.time(); D = pickle.load(open(panel, 'rb')); slag, _, s = DEL.partition('-'); P = lar.fri(D['P']) if s == 'HV' or slag == 'kurva' else D['P']      # motorn HV tränas helt utan tick
    T = lar.bygg(P, D['INDEX'], D['FONDER'], D['VIX']); IND = T.s.isin(D['INDEX']).values; os.makedirs(UT, exist_ok=True)
    if slag == 'motor': jobb = [(s, h, k, ar) for ar in reversed(AR) for k in lar.KAND for h in lar.H]; F = motor
    elif slag == 'fall': jobb = [(s, k, m, ar) for ar in reversed(AR) for m in ('lin', 'trad') for k in lar.FALLEN]; F = fall
    elif s == 'ar': jobb = [('ar', h, m, ar, v, 0) for ar in PROVAR for m in ('lin', 'trad') for h in lar.H for v in (1, 2, 5, 10, 20, 0)]; F = kurva
    else: jobb = [('antal', h, 'lin', ar, v, fro) for ar in PROVAR for h in lar.H for v in (1, 2, 4, 8, 16, 32, len(T.s.cat.categories)) for fro in (1, 2, 3)]; F = kurva
    with mp.get_context('fork').Pool(int(os.environ.get('ARBETARE', '4'))) as p: R = p.map(F, jobb, chunksize=1)
    if slag in ('motor', 'fall'):
        ut, alder, frys = {}, [], {}
        for a, r in R:
            n = '%s|%s%d' % (a[1], *a[2]) if slag == 'motor' else '%s|%s' % (a[1], a[2]); ut.setdefault(n, np.full(len(T), np.nan, np.float32))[r['i']] = r['f']
            if 'alder' in r: alder += [[a[1], a[2][0], a[2][1], a[3]] + x for x in r['alder']]
            if 'frys' in r: z = np.full(len(T), np.nan, np.float32); z[r['frys_i']] = r['frys']; frys['frys|' + n] = z
        if DEL == 'motor-HV': frys.update({'fri|%d' % h: (T['y%d' % h] / T.V).values.astype(np.float32) for h in lar.H})     # motorns egna facit, utan tick
        np.savez_compressed(f'{UT}/{DEL}.npz', **ut, **frys); json.dump(alder, open(f'{UT}/{DEL}_alder.json', 'w')) if alder else None
    else: json.dump([list(a) + [r['summa'], r['n']] for a, r in R], open(f'{UT}/{DEL}.json', 'w'))
    if DEL == 'motor-C': T.to_pickle(f'{UT}/tabell.pkl')
    print(DEL, len(jobb), 'träningar', round(time.time() - t0), 's', flush=True)
