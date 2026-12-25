"""H-TOLV-1, prov v1 (CLAUDE-CODE, fenomensessionen). Två frågor:
F  Mäter dosen sitt eget fenomen? Rangkorrelation mellan dosen och en oberoende serie för samma fenomen, i den grövsta av de två frekvenserna. p = andelen cirkulära förskjutningar som ger minst lika högt samband. Holm över alla prövade axlar.
V  Tål väljaren de nya tillstånden? T1-T4 ur jamfor_v1.py (bad21ad0…), oförändrad, på v1.4 och på kandidaten.
Aldrig mot börskurser, krisfönster eller avkastning. Dosen hämtas efter mätperiodens slut (period_slut), eftersom frågan är vad den mäter, inte när den blev känd.
python3 -I prova_tolv_v1.py selftest | fenomen <doser_nya.csv> <fenomen.csv> <katalog med prov-serier> <ut.json> | valjare <jamfor_v1.py> <v1.4 dag_id> <kandidat dag_id> <facit_guardian.csv> <bnp.csv> <larm.csv> <ut.json>
fenomen.csv: axel,fil,tecken,frekvens(D|M|Q|Y),form(niva|forandring),fran,till,beskrivning. tecken = +1 om en hög provserie betyder mer av fenomenet, annars -1. flytta_manader (får saknas): så många månader flyttas dosens datum framåt, när provserien avser andra månader än sitt kalenderkvartal. Då räknas även provet utan flytt, för jämförelse och utan egen dom. form = forandring när provserien själv mäter förändring sedan förra perioden: då jämförs den med dosens förändring. Tomt fil = ingen oberoende serie finns: EJ PROVBAR med skälet i beskrivningen. Utfilen läses av motorn som domar.json. Fristående: numpy, pandas."""
import sys, json, importlib.util
import numpy as np, pandas as pd


def rang(x):
    """Medelrang. Avrundas till tolv decimaler först, så att två värden som är lika men räknats fram olika (0,2333333333333333 och 0,23333333333333336) får samma rang."""
    return pd.Series(np.asarray(x, float)).round(12).rank().values


def korr(a, b):
    a, b = rang(a), rang(b); return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else np.nan


def forskjut(a, b, minst):
    """Verkligt samband, andel cirkulära förskjutningar av a (minst `minst` steg bort) som ger minst lika mycket, och antal förskjutningar."""
    r = korr(a, b); a = np.asarray(a, float); P = [korr(np.roll(a, k), b) for k in range(minst, len(a) - minst + 1, max(1, (len(a) - 2 * minst) // 1500))]; P = [p for p in P if not np.isnan(p)]; return r, (1 + sum(p >= r - 1e-12 for p in P)) / (1 + len(P)) if P and not np.isnan(r) else np.nan, len(P)


def auc(y, m):
    """Sannolikheten att fenomenet är starkare en period då dosen är aktiv än en då den är noll."""
    p, n = np.asarray(y)[m], np.asarray(y)[~m]
    if not len(p) or not len(n): return np.nan
    r = rang(np.concatenate([p, n])); return float((r[:len(p)].sum() - len(p) * (len(p) + 1) / 2) / (len(p) * len(n)))


def till_period(d, frekvens):
    """Medel per period. Månads-, kvartals- och årsvärden görs aldrig finare, bara grövre."""
    d = d.dropna(); return d.groupby(pd.PeriodIndex(d.index, freq=frekvens)).mean()


def holm(p):
    """Holm-justerade p-värden, NaN lämnas utanför."""
    k = [i for i, v in enumerate(p) if not np.isnan(v)]; k.sort(key=lambda i: p[i]); ut = [np.nan] * len(p); t = 0.
    for j, i in enumerate(k): t = max(t, min(1., (len(k) - j) * p[i])); ut[i] = t
    return ut


STEG = {'D': 500, 'M': 24, 'Q': 8, 'Y': 4}                                      # minsta förskjutning: två år, för årsdata fyra år


def fenomen(D, F, kat):
    U = []
    for f in F.itertuples(index=False):
        if pd.isna(f.fil) or not str(f.fil).strip(): U.append(dict(axel=f.axel, n=0, fran='', till='', frekvens='', rangkorr=np.nan, p=np.nan, forskjutningar=0, aktiva=0, episoder=0, auc_aktiv=np.nan, beskrivning=f.beskrivning)); continue
        d0 = D[D.axel == f.axel].dropna(subset=['dos']); flytta = getattr(f, 'flytta_manader', 0); flytta = 0 if pd.isna(flytta) else int(flytta); s = pd.read_csv(f'{kat}/{f.fil}'); s = till_period(pd.Series(pd.to_numeric(s.varde, errors='coerce').values, pd.DatetimeIndex(pd.to_datetime(s.datum))), f.frekvens) * int(f.tecken)
        def ett(manader):
            d = till_period(pd.Series(d0.dos.values, pd.DatetimeIndex(d0.period_slut) + pd.DateOffset(months=manader)), f.frekvens)
            if f.form == 'forandring': d = d.reindex(pd.period_range(d.index.min(), d.index.max(), freq=f.frekvens)).diff()
            g = pd.DataFrame(dict(d=d, s=s)).dropna(); g = g[(g.index >= pd.Period(str(f.fran), f.frekvens)) & (g.index <= pd.Period(str(f.till), f.frekvens))]; return (g, *(forskjut(g.d.values, g.s.values, STEG[f.frekvens]) if len(g) > 2 * STEG[f.frekvens] else (np.nan, np.nan, 0)))
        g, r, p, k = ett(flytta); m = (g.d > 0).values; ep = int((pd.Series(m).astype(int).diff().fillna(int(m[0]) if len(m) else 0) == 1).sum())
        U.append(dict(axel=f.axel, n=len(g), fran=str(g.index.min()) if len(g) else '', till=str(g.index.max()) if len(g) else '', frekvens=f.frekvens, rangkorr=r, p=p, forskjutningar=k, aktiva=int(m.sum()), episoder=ep, auc_aktiv=auc(g.s.values, m), beskrivning=f.beskrivning))
        if flytta: g0, r0, p0, k0 = ett(0); U[-1].update(flytta_manader=flytta, utan_flytt=dict(n=len(g0), rangkorr=r0, p=p0, forskjutningar=k0))
    h = holm([u['p'] for u in U])
    for u, v in zip(U, h): u['p_holm'] = v
    return U


def dom(u):
    """Låst regel. STÖDD: positivt samband och Holm-p högst 0,05. SVAG: positivt och ojusterat p högst 0,10. Annars EJ STÖDD. För få data: EJ PRÖVBAR."""
    if np.isnan(u['p']) or u['n'] < 20: return 'EJ PROVBAR'
    if u['rangkorr'] > 0 and u['p_holm'] <= .05: return 'STODD'
    if u['rangkorr'] > 0 and u['p'] <= .10: return 'SVAG'
    return 'EJ STODD'


def valjare(fj, f13, f14, ff, fy, fl, ut):
    sp = importlib.util.spec_from_file_location('jmf', fj); J = importlib.util.module_from_spec(sp); sp.loader.exec_module(J); N = pd.read_csv(ff, index_col=0); N.index = pd.PeriodIndex(N.index, freq='Q'); N = N.assign(E=N.E1 + N.E2)[J.NAMNGIVNA]; X = N - N.median(); y = pd.read_csv(fy); y = pd.Series(y.bnp.values, pd.PeriodIndex(y.kvartal, freq='Q')); L = pd.read_csv(fl); L = L[L.dag >= '2000-01-01']; R = {}; Wk = {}
    for namn, fil in (('v1.4', f13), ('kandidat', f14)):
        W = Wk[namn] = J.las_k(fil); a = pd.read_csv(fil, usecols=['date', 'state_id', 'rank_among_rated'], compression='gzip', low_memory=False); ag = set(pd.to_datetime(a[(a.state_id == 'A') & (a.rank_among_rated == 1)].date)); d20 = pd.date_range('2020-01-21', '2020-12-10'); f3 = J.frammest(W, 3); T4 = {}
        for k in (2, 3):
            h = [any(s in set(f3[W.index.get_loc(pd.Timestamp(d)), :k]) for s in {'G': ['G-FIN'], 'DI': ['D', 'I']}.get(st, [st])) for d, st in zip(L.dag, L.state)]; T4[k] = dict(ratta=int(L.ratt[h].sum()), av=int(L.ratt.sum()), falska=int((~L.ratt[h]).sum()), av_falska=int((~L.ratt).sum()))
        R[namn] = dict(T1=J.skift(J.kvartalsval(W), X), T2_utan_2020=J.bnp(W, y), T2_med_2020=J.bnp(W, y, False), T3=float(np.mean([d in ag for d in d20])), T4=T4)
    W, W0 = Wk['kandidat'], Wk['v1.4']; nya = [s for s in W if W[s].notna().any() and W0[s].isna().all()]; R['T2_utan_ett_i_taget'] = {s: J.bnp(W.drop(columns=[s]), y)['rangkorr'] for s in nya}; json.dump(R, open(ut, 'w'), ensure_ascii=False, indent=1); [print(k, json.dumps(v, ensure_ascii=False)) for k, v in R.items()]; return R


def selftest():
    ok = []; r = np.random.default_rng(5); ix = pd.period_range('1970-01', '2019-12', freq='M'); n = len(ix); g = np.repeat(r.standard_normal(n // 12 + 1), 12)[:n]; dos = np.maximum(g, 0)
    a, p, k = forskjut(dos, g + .3 * r.standard_normal(n), 24); ok += [('samma fenomen ger högt samband och lågt p', a > .6 and p < .01), ('antal förskjutningar', k == n - 47)]; brus = np.repeat(r.standard_normal(n // 12 + 1), 12)[:n]; a, p, k = forskjut(dos, brus, 24); ok += [('oberoende serie ger högt p', p > .05)]
    ok += [('konstant dos ger inget samband', np.isnan(forskjut(np.zeros(n), g, 24)[0])), ('auc ett när allt skiljer', auc(np.arange(10.), np.arange(10) >= 5) == 1.), ('auc en halv vid lika', auc(np.ones(10), np.arange(10) >= 5) == .5), ('lika värden med avrundningsbrus får samma rang', list(rang([.23333333333333336, .1, .2333333333333333])) == [2.5, 1., 2.5])]
    ok += [('holm', np.allclose(holm([.01, .04, np.nan, .03]), [.03, .06, np.nan, .06], equal_nan=True))]; d = pd.Series([1., 3.], pd.to_datetime(['2001-01-31', '2001-02-28'])); ok += [('grövre medel', till_period(d, 'Q').iloc[0] == 2. and len(till_period(d, 'Q')) == 1)]
    u = lambda **k: {**dict(p=.01, n=100, rangkorr=.5, p_holm=.02), **k}; ok += [('domregeln', [dom(u()), dom(u(p_holm=.2, p=.08)), dom(u(p=.3, p_holm=.9)), dom(u(rangkorr=-.5, p=.99, p_holm=1.)), dom(u(n=10))] == ['STODD', 'SVAG', 'EJ STODD', 'EJ STODD', 'EJ PROVBAR'])]
    import tempfile, os
    with tempfile.TemporaryDirectory() as k:                                   # hela vägen från fil till dom: nivå, förändring, dagsdata, motsatt tecken och saknad serie
        q = pd.period_range('1980Q1', '2019Q4', freq='Q'); v = np.maximum(np.cumsum(r.standard_normal(len(q))) * .3 + 1, 0); slut = q.end_time.normalize(); rad = [pd.DataFrame(dict(axel='X', fran=slut + pd.Timedelta(days=60), dos=v, period_slut=slut, klocka='publicerad'))]
        dd = pd.bdate_range('2005-01-03', '2014-12-31'); w = np.maximum(np.repeat(r.standard_normal(len(dd) // 40 + 1), 40)[:len(dd)], 0); rad += [pd.DataFrame(dict(axel='Y', fran=dd, dos=w, period_slut=dd, klocka='publicerad'))]; D = pd.concat(rad, ignore_index=True)
        pd.DataFrame(dict(datum=slut, varde=v + .1 * r.standard_normal(len(q)))).to_csv(k + '/niva.csv', index=False); pd.DataFrame(dict(datum=slut, varde=-np.r_[0, np.diff(v)] + .05 * r.standard_normal(len(q)))).to_csv(k + '/andring.csv', index=False); pd.DataFrame(dict(datum=dd, varde=w + .2 * r.standard_normal(len(dd)))).to_csv(k + '/dag.csv', index=False)
        F = pd.DataFrame([dict(axel='X', fil='niva.csv', tecken=1, frekvens='Q', form='niva', fran='1980Q1', till='2019Q4', beskrivning='a'), dict(axel='X', fil='andring.csv', tecken=-1, frekvens='Q', form='forandring', fran='1980Q1', till='2019Q4', beskrivning='b'), dict(axel='Y', fil='dag.csv', tecken=1, frekvens='D', form='niva', fran='2005-01-03', till='2014-12-31', beskrivning='c'), dict(axel='X', fil='niva.csv', tecken=-1, frekvens='Q', form='niva', fran='1980Q1', till='2019Q4', beskrivning='d'), dict(axel='Z', fil=np.nan, tecken=1, frekvens='', form='', fran='', till='', beskrivning='e')])
        F.to_csv(k + '/fenomen.csv', index=False); U = fenomen(D, pd.read_csv(k + '/fenomen.csv'), k); ok += [('nivå, förändring, dagsdata, fel tecken och saknad serie', [dom(u) for u in U] == ['STODD', 'STODD', 'STODD', 'EJ STODD', 'EJ PROVBAR']), ('förändringen tappar första perioden', U[0]['n'] == 160 and U[1]['n'] == 159), ('avgränsningen i tid gäller', fenomen(D, F.iloc[:1].assign(fran='1990Q1', till='1999Q4'), k)[0]['n'] == 40)]
        e = pd.Series(np.r_[r.standard_normal(len(q) * 3)], pd.date_range(q[0].start_time, periods=len(q) * 3, freq='MS') + pd.offsets.MonthEnd(0)); enk = pd.DataFrame(dict(datum=slut, varde=[e[(e.index > a - pd.DateOffset(months=4) + pd.offsets.MonthEnd(0)) & (e.index <= a - pd.DateOffset(months=1) + pd.offsets.MonthEnd(0))].mean() for a in slut])); enk.to_csv(k + '/enkat.csv', index=False); DE = pd.DataFrame(dict(axel='E', fran=e.index, dos=e.values, period_slut=e.index, klocka='publicerad'))
        uE = fenomen(DE, pd.DataFrame([dict(axel='E', fil='enkat.csv', tecken=1, frekvens='Q', form='niva', fran='1980Q2', till='2019Q4', beskrivning='enkät', flytta_manader=1)]), k)[0]; ok += [('enkätens månader: flyttad dos stämmer exakt, och provet utan flytt redovisas bredvid', uE['rangkorr'] > .999 and .3 < uE['utan_flytt']['rangkorr'] < .95 and uE['n'] == 159), ('utan flytt i filen räknas inget extra', 'utan_flytt' not in U[0])]
    for s, v in ok: print('OK ' if v else 'FEL', s)
    print(sum(bool(v) for _, v in ok), 'av', len(ok)); return all(bool(v) for _, v in ok)


if __name__ == '__main__':
    if sys.argv[1] == 'selftest': sys.exit(0 if selftest() else 1)
    if sys.argv[1] == 'fenomen':
        U = fenomen(pd.read_csv(sys.argv[2], parse_dates=['fran', 'period_slut']), pd.read_csv(sys.argv[3]), sys.argv[4])
        for u in U: u['dom'] = dom(u); print({k: round(v, 3) if isinstance(v, float) else v for k, v in u.items()})
        json.dump(U, open(sys.argv[5], 'w'), ensure_ascii=False, indent=1)
    if sys.argv[1] == 'valjare': valjare(*sys.argv[2:])
