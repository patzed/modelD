import sys; sys.path.insert(0, sys.argv[2]); sys.path.insert(0, sys.argv[3])
import pickle, time, numpy as np, pandas as pd, lar
D = pickle.load(open(sys.argv[1], 'rb')); t = time.time(); T = lar.bygg(D['P'], D['INDEX'], D['FONDER'], D['VIX']); print('tabell', T.shape, round(time.time() - t, 1), 's', round(T.memory_usage().sum() / 1e6), 'MB')
print('saknade i egenskaper:', T[[c for s in lar.SETS for c in lar.namn(s)]].isna().sum().sum(), {s: len(lar.namn(s)) for s in lar.SETS}); print(T.groupby('typ', observed=True).size().to_dict())
rng = np.random.default_rng(0)
for k in ['y1', 'y5', 'y21', 'fall21', 'fall252']: T[k] = rng.permutation(T[k].values)          # blandade mål: bara tidtagning, inget resultat
for s, h in (('H', 1), ('TV', 21)):
    for m in ('lin', 'trad'):
        t = time.time(); q = lar.trana(T, s, h, pd.Timestamp('2026-01-01'), m, 20); a = time.time() - t; t = time.time(); lar.spa(q, T[lar.namn(s)].values[:80000]); print(s, h, m, 'träna', round(a, 1), 's  gissa', round(time.time() - t, 2), 's')
t = time.time(); q = lar.trana(T, 'TV', 21, pd.Timestamp('2026-01-01'), 'trad', 20, fall='fall21'); print('fall träd', round(time.time() - t, 1)); t = time.time(); q = lar.trana(T, 'TV', 21, pd.Timestamp('2026-01-01'), 'lin', 20, fall='fall21'); print('fall lin', round(time.time() - t, 1))
