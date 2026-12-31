"""H-LAR-FRAMAT-1: riskmotorn körs vidare och tränas om varje månad. Skuggläge: säljer inget, ändrar inget.
Varje månad gissas med en modell som bara har tränats på mål färdigmätta före månadens första dag. Jämförs med samma motor fryst vid starten och med de enkla standarderna.
Utmanaren (utmanare.py) är samma motor med stadigare trädmodeller.
python3 -I framat.py <mapp med yahoo/> <pylib> <h_lar_1> <utmapp> [sista dag ÅÅÅÅ-MM-DD] [start ÅÅÅÅ-MM-DD, bara för provkörning]"""
import os, sys
os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'); sys.path[:0] = [sys.argv[3], sys.argv[2], os.path.dirname(os.path.abspath(__file__))]
import json, hashlib, datetime as dt, multiprocessing as mp, numpy as np, pandas as pd
DATA, PY, KOD, UT = [os.path.abspath(x) for x in sys.argv[1:5]]; os.makedirs(UT, exist_ok=True); A = sys.argv[5:]
sys.argv = ['x', DATA, PY, KOD, UT]; import bygg_panel, lar, doma, rivaler, utmanare
SIST = pd.Timestamp(A[0]) if A else pd.Timestamp(dt.datetime.now(dt.timezone.utc).date()) - pd.Timedelta(days=1)
START = pd.Timestamp(A[1]) if len(A) > 1 else pd.Timestamp('2027-01-01'); VARM = [START - pd.DateOffset(years=k) for k in (2, 1)]      # två års uppvärmning av vikterna, tränade en gång per år

def panel():
    bygg_panel.SLUT = str(SIST)[:10]; bygg_panel.D = DATA; P, saknas = {}, []
    for s in bygg_panel.INDEX + bygg_panel.FONDER:
        try: P[s] = bygg_panel.dagsmatt(bygg_panel.yahoo(s)).assign(vT=np.nan, srcT='')
        except Exception as e: saknas.append((s, repr(e)[:80]))
    return P, bygg_panel.yahoo('_VIX')[['open', 'high', 'low', 'close']], saknas
def gissa(q, Z, fall=False): return lar.spa(q, Z, fall) if len(Z) else np.zeros(0)          # en period kan sakna handelsdagar, till exempel den 3 januari
def en(a):
    slag, s0, s1, h, (m, hl) = a; q = lar.trana(T, 'HV', h, s0, m, hl); i = np.where((T.datum >= s0) & (T.datum < s1))[0]; return a, i, gissa(q, T[lar.namn('HV')].values[i])
def fall(a):
    s0, s1, m = a; q = lar.trana(T, 'HV', None, s0, m, 20, fall='fall21'); i = np.where((T.datum >= s0) & (T.datum < s1))[0]; return a, i, gissa(q, T[lar.namn_fall('HV')].values[i], True)
def bag(a):
    s0, s1, h, hl, k = a; i = np.where((T.datum >= s0) & (T.datum < s1))[0]; fall = h == 'fall21'; q = utmanare.trana(T, None if fall else h, s0, hl, k, 'fall21' if fall else None) if len(i) else None
    return a, i, lar.spa(q, T[lar.namn_fall('HV') if fall else lar.namn('HV')].values[i], fall) if len(i) else np.zeros(0)
def poang(t, A, B, ind):
    """Månad för månad: hur mycket mindre fel A har än B, medel av tre horisonter."""
    ok = ind & (t.datum >= START).values
    for h in lar.H: ok &= np.isfinite(t['Y%d' % h].values) & np.isfinite(A[h]) & np.isfinite(B[h])
    if ok.sum() < 100: return {}
    x = np.mean([(doma.qlike(t['Y%d' % h].values[ok], B[h][ok]) - doma.qlike(t['Y%d' % h].values[ok], A[h][ok])) / doma.qlike(t['Y%d' % h].values[ok], B[h][ok]).mean() for h in lar.H], axis=0)
    g = pd.Series(x).groupby(t.datum.dt.strftime('%Y-%m').values[ok]).agg(['mean', 'size']); return {'totalt': float(x.mean()), 'rader': int(ok.sum()), 'per_manad': {k: [round(float(a), 4), int(n)] for k, a, n in g.itertuples()}}
if __name__ == '__main__':
    P, VIX, saknas = panel(); IX = [s for s in bygg_panel.INDEX if s in P]; FO = [s for s in bygg_panel.FONDER if s in P]; T = lar.bygg(P, IX, FO, VIX); T['nara'] = T.nara.astype(bool); slut = SIST + pd.Timedelta(days=1)
    gr = VARM + [g for g in pd.date_range(START, max(slut, START), freq='MS')] + ([SIST] if SIST < START else []);     # före starten: sista dagen gissas med en modell tränad fram till dagen före
    gr = sorted(set(g for g in gr if g < slut)); per = list(zip(gr, gr[1:] + [slut])); sen = START < slut
    jobb = [('motor', a, b, h, k) for a, b in per for h in lar.H for k in lar.KAND] + ([('fryst', START, slut, h, k) for h in lar.H for k in lar.KAND] if sen else [])
    lar.AR0, lar.AR1 = VARM[0].year, SIST.year; rivaler.P, rivaler.VIX = P, VIX
    with mp.get_context('fork').Pool(int(os.environ.get('ARBETARE', '4'))) as p: R = p.map(en, jobb, chunksize=1); Q = p.map(fall, [(a, b, m) for a, b in per for m in ('lin', 'trad')], chunksize=1); RV = dict(p.map(rivaler.en, IX, chunksize=1)); BG = p.map(bag, [(a, b, h, hl, k) for a, b in per for h, hl in [(h, hl) for h in lar.H for hl in (5, 20)] + [('fall21', 20)] for k in range(utmanare.ANTAL)], chunksize=1)
    F = {(g, h): np.full((len(T), len(lar.KAND)), np.nan) for g in ('motor', 'fryst') for h in lar.H}; p21 = np.full((len(T), 2), np.nan)
    TB = {(h, hl): np.zeros(len(T)) for h in lar.H for hl in (5, 20)} | {('fall21', 20): np.zeros(len(T))}
    for (a, b, h, hl, k), i, f in BG: TB[h, hl][i] += f / utmanare.ANTAL
    for (g, a, b, h, k), i, f in R:
        F[g, h][i, lar.KAND.index(k)] = f
        if g == 'motor' and a < START: F['fryst', h][i, lar.KAND.index(k)] = f                     # samma uppvärmning
    for (a, b, m), i, f in Q: p21[i, ('lin', 'trad').index(m)] = f
    for h in lar.H: F['utm', h] = np.column_stack([F['motor', h][:, i] if m == 'lin' else np.where(np.isfinite(F['motor', h][:, i]), TB[h, hl], np.nan) for i, (m, hl) in enumerate(lar.KAND)])          # samma linjära modeller, stadigare träd
    j = np.where(T.datum >= VARM[0])[0]; t = T.iloc[j].reset_index(drop=True); M = {g: {} for g in ('motor', 'fryst', 'utm')}
    for h in lar.H:
        y = np.where(np.isfinite(t['y%d' % h].values), np.clip(t['y%d' % h].values / t.V.values, 1e-3, 200), np.nan); t['Y%d' % h] = y
        for g in M: M[g][h], _ = doma.blanda(F[g, h][j], y, t, h)
    t['p21'] = p21[j].mean(1); t['p21utm'] = (p21[j, 0] + TB['fall21', 20][j]) / 2; arix = T.s.astype(str).isin(IX).values; ind = arix[j]; t['bas21'] = doma.basfall(T, 'fall21', 21, arix)[j]
    riv = pd.concat(RV).reindex(pd.MultiIndex.from_arrays([t.s.astype(str), t.datum])); RR = {k: {h: riv['%s|%d' % (k, h)].values for h in lar.H} for k in ('EWMA', 'GJR', 'HAR', 'logHAR')}
    for h in lar.H: t['motor%d' % h], t['fryst%d' % h], t['utm%d' % h], t['logHAR%d' % h] = M['motor'][h], M['fryst'][h], M['utm'][h], RR['logHAR'][h]
    sista = t[ind].groupby('s', observed=True).tail(1).set_index('s'); nu = pd.DataFrame({'datum': sista.datum.astype(str).str[:10], 'dag_%': 100 * np.sqrt(sista.motor1 * sista.V), 'vecka_%': 100 * np.sqrt(5 * sista.motor5 * sista.V), 'manad_%': 100 * np.sqrt(21 * sista.motor21 * sista.V), 'normal_manad_%': 100 * np.sqrt(21 * sista.V), 'fall10_%': 100 * sista.p21, 'fall10_normalt_%': 100 * sista.bas21, 'utm_manad_%': 100 * np.sqrt(21 * sista.utm21 * sista.V), 'utm_fall10_%': 100 * sista.p21utm})
    nu.round(3).to_csv(UT + '/nu.csv'); ut = {'korning': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), 'sista_dag': str(SIST)[:10], 'start': str(START)[:10], 'saknas': saknas, 'motor mot fryst': poang(t, M['motor'], M['fryst'], ind)}
    for k in RR: ut['motor mot ' + k] = poang(t, M['motor'], RR[k], ind)
    ut['utmanaren mot motor'] = poang(t, M['utm'], M['motor'], ind)
    q = ind & (t.datum >= START).values & np.isfinite(t.fall21.values.astype(float)) & np.isfinite(t.p21.values)
    if q.sum() >= 100: e = t.fall21.values.astype(float)[q]; a, b = doma.logf(e, t.p21.values[q]).mean(), doma.logf(e, t.bas21.values[q]).mean(); ut['varning mot normalt'] = dict(battre=float(1 - a / b), rader=int(q.sum()), falldagar=int(e.sum()))
    json.dump(ut, open(UT + '/poang.json', 'w'), ensure_ascii=False, indent=1); t.loc[(t.datum >= START).values & ind, ['s', 'datum', 'typ', 'V', 'nara', 'fall21', 'p21', 'p21utm', 'bas21'] + [x % h for x in ('Y%d', 'motor%d', 'fryst%d', 'utm%d', 'logHAR%d') for h in lar.H]].to_csv(UT + '/gissningar.csv.gz', index=False)
    print(nu.round(1).to_string()); print(json.dumps({k: (v.get('totalt', v.get('battre')) if isinstance(v, dict) else v) for k, v in ut.items()}, ensure_ascii=False))
    for f in ('nu.csv', 'poang.json', 'gissningar.csv.gz'): print(hashlib.sha256(open(f'{UT}/{f}', 'rb').read()).hexdigest(), f)
