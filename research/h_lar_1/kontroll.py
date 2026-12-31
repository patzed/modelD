"""Omräkning med separat skriven kod. Läser råa Yahoo- och Risk Lab-filer och de sparade gissningarna, importerar inget ur lar.py eller doma.py.
python3 -I kontroll.py <datamapp> <pylib> <utmapp> <dom.json> <french.csv> <exit_dag.csv.gz>       Egen kontroll, inte en oberoende granskning."""
import sys; sys.path.insert(0, sys.argv[2])
import json, math, datetime as dt, numpy as np, pandas as pd
D, UT = sys.argv[1], sys.argv[3]; dom = json.load(open(sys.argv[4])); fel = 0
def visa(namn, a, b, tol):
    global fel; ok = abs(a - b) <= tol; fel += not ok; print('OK ' if ok else 'FEL', namn, 'omräknat %.5f' % a, 'domen %.5f' % b)
T = pd.read_pickle(UT + '/tabell.pkl'); T = T[T.datum >= '2005-01-01'].reset_index(drop=True); B = np.load(UT + '/blandat.npz'); R = pd.read_pickle(UT + '/rivaler.pkl')
IX = [s for s in T.s.cat.categories if s.startswith('_') or s in ('FTSEMIB.MI', '000001.SS')]; ind = T.s.isin(IX).values
# 1. målet för S&P 500 ur råa filer: scaled varians räknas om med vanliga slingor   (datamapp '-' hoppar över den här delen, för självprov på påhittade marknader)
if D != '-':
    def rader(s):
        r = json.load(open(f'{D}/yahoo/{s}.json'))['chart']['result'][0]; q = r['indicators']['quote'][0]; a = (r['indicators'].get('adjclose') or [{}])[0].get('adjclose') or q['close']; ut = {}
        for i, t in enumerate(r['timestamp']):
            d = (dt.datetime(1970, 1, 1) + dt.timedelta(seconds=t + r['meta']['gmtoffset'])).date()
            if q['close'][i] and q['close'][i] > 0 and d.weekday() < 5 and d <= dt.date(2026, 12, 30): ut[d] = (q['open'][i], q['high'][i], q['low'][i], q['close'][i], a[i])
        return sorted(ut.items())
    sp = rader('SPY'); tick = {}
    for rad in open(f'{D}/risklab/SPY.txt').read().split('\n')[6:]:
        w = rad.split()
        if len(w) >= 12: v = float(w[2]) if float(w[2]) > 1e-4 else float(w[5]); tick[dt.datetime.strptime(w[1], '%Y%m%d').date()] = v * v / 252 if 1e-3 < v < 3 else None
    dag, rr, vv = [], [], []
    for (d0, x0), (d1, x1) in zip(sp, sp[1:]):
        r = math.log(x1[4] / x0[4]); natt = r - math.log(x1[3] / x1[0]); dag.append(d1); rr.append(r * r); vv.append(tick[d1] + natt * natt if tick.get(d1) else None)
    lam = 0.5 ** (1 / 2000); a = b = w = 0.0; n = 0; best = []
    for r2, v in zip(rr, vv):
        best.append(v * min(max(a / b, 0.5), 2.5) if v is not None and n >= 250 else None)
        if v is not None: a = lam * a + r2; b = lam * b + v; n += 1
    t = T[T.s == 'SPY'].set_index('datum'); j = {pd.Timestamp(d): i for i, d in enumerate(dag)}; av = []
    for d in t.index[(t.index >= '2006-01-01') & (t.index <= '2026-08-31')][::37]:
        x = best[j[d] + 1:j[d] + 22]
        if len(x) == 21 and all(z is not None for z in x): av.append(abs(sum(x) / 21 / t.y21[d] - 1))
    visa('målet 21 dagar för SPY ur råfiler, största avvikelse (%d dagar)' % len(av), max(av), 0, 0.02)
    fa = [(min(x1[2] for _, x1 in sp[k + 1:k + 22]) / sp[k][1][3] - 1 <= -0.10) for k in range(len(sp) - 21)]; f2 = {pd.Timestamp(sp[k][0]): z for k, z in enumerate(fa)}; q = t.fall21.dropna(); visa('falldagar för SPY, antal', sum(f2[d] for d in q.index), q.sum(), 0)
# 2. huvudproven räknas om med vanliga medelvärden
Q = lambda y, f: y / f - np.log(y / f) - 1; Y = {h: np.clip(T['y%d' % h] / T.V, 1e-3, 200).where(T['y%d' % h].notna()).values for h in (1, 5, 21)}; nyckel = pd.MultiIndex.from_arrays([T.s.astype(str), T.datum]); RR = pd.concat(R).reindex(nyckel)
fr = np.load(UT + '/motor-HV.npz'); T0 = pd.read_pickle(UT + '/tabell.pkl'); sen = (T0.datum >= '2005-01-01').values; KAND = ('lin5', 'lin20', 'trad5', 'trad20')
def blandning(pre, h, delar=(.05, .2, .45, .7, .97)):
    """Vikterna för några datum, räknade från grunden: summan av gamla fel vars facit var klart före datumet, halverade var 250:e handelsdag."""
    G = np.column_stack([fr['%s%d|%s' % (pre, h, k)][sen] for k in KAND]).astype(float); y = np.clip(fr['fri|%d' % h][sen].astype(float), 1e-3, 200); fe = np.column_stack([Q(y, G[:, k]) for k in range(4)]); fe[~np.isfinite(fe).all(1)] = np.nan
    d = T.datum.values; u, inv = np.unique(d, return_inverse=True); ant = np.bincount(inv, np.isfinite(fe[:, 0]), len(u)); snitt = np.column_stack([np.bincount(inv, np.nan_to_num(fe[:, k]), len(u)) for k in range(4)]) / np.where(ant > 0, ant, np.nan)[:, None]
    kl = pd.Series(T['klar%d' % h].values).fillna(pd.Timestamp('2100-01-01')).groupby(inv).max().values; avv = 0.0; facit = (B['HV|%d' % h] if not pre else B['FRYS|%d' % h]).astype(float)
    for t in [int(len(u) * q) for q in delar]:
        s4 = np.zeros(4); hogst = np.datetime64('1900-01-01')
        for j in range(t):
            hogst = max(hogst, kl[j])
            if hogst < u[t] and ant[j] > 0: s4 += snitt[j] * 0.5 ** ((t - j) / 250)
        w = np.exp(-(s4 - s4.min())); w = 0.9 * w / w.sum() + 0.025; r = inv == t; avv = max(avv, np.nanmax(np.abs(G[r] @ w / facit[r] - 1)))
    return avv
for pre, vad in (('', 'motorn'), ('frys|', 'den frysta')):
    for h in (1, 21): visa('blandningsvikterna för %s, %d dagar, största avvikelse' % (vad, h), blandning(pre, h), 0, 2e-3)
def rel(A, Bb, m):
    for h in Y: m = m & np.isfinite(Y[h]) & np.isfinite(A[h]) & np.isfinite(Bb[h])
    return np.mean([1 - Q(Y[h][m], A[h][m]).mean() / Q(Y[h][m], Bb[h][m]).mean() for h in Y])
M = {q: {h: B['%s|%d' % (q, h)].astype(float) for h in Y} for q in ('C', 'H', 'T', 'HV', 'TV')}; H = dom['huvud']; typ = T.typ.astype(str).values; bast = dom['basta_enkla']; riv = {k: {h: RR['%s|%d' % (k, h)].values for h in Y} for k in ('EWMA', 'GJR', 'HAR', 'logHAR')}
alla = ind & np.all([np.isfinite(riv[k][h]) for k in riv for h in Y], axis=0)
visa('P1', rel(M['T'], M['H'], ~ind & (typ == 'T')), H['P1']['effekt'], 1e-4); visa('P2', rel(M['H'], M['C'], ind & (typ != 'C')), H['P2']['effekt'], 1e-4); visa('P3', rel(M['HV'], riv[bast], alla), H['P3']['effekt'], 1e-4); visa('P4', rel(M['HV'], {h: B['FRYS|%d' % h].astype(float) for h in Y}, ind.copy()), H['P4']['effekt'], 1e-4)
# 3. fallprovet: bastalet räknas om för varje börs, med hela historien
p = B['p|HV|fall21'].astype(float); nara = T.nara.values.astype(bool); g = ind & nara & T.fall21.notna().values; E = T[g].copy(); E['p'] = p[g]; E = E[E.p.notna()]
hela = T0[T0.s.isin(IX) & T0.nara & T0.fall21.notna()]; k2 = hela.klar21.values; e2 = hela.fall21.values; o = np.argsort(k2); ks, es = k2[o], np.cumsum(e2[o]); bas = np.zeros(len(E)); i = np.searchsorted(ks, E.datum.values, side='left'); alla_p = np.array([(es[x - 1] if x else 0) + 1 for x in i]) / (i + 100.0)
for s in E.s.unique():
    m = (E.s == s).values; z = hela[hela.s == s].sort_values('klar21'); c = np.concatenate([[0], np.cumsum(z.fall21.values)]); u = np.searchsorted(z.klar21.values, E.datum.values[m], side='left'); bas[m] = (c[u] + 500 * alla_p[m]) / (u + 500)
L = lambda e, q: -(e * np.log(np.clip(q, 1e-4, .9999)) + (1 - e) * np.log(1 - np.clip(q, 1e-4, .9999))); visa('P5', 1 - L(E.fall21.values, E.p.values).mean() / L(E.fall21.values, bas).mean(), H['P5']['effekt'], 1e-3)
# 4. pengar: dag för dag i en slinga, alla 19 börser
rf = {}
for rad in open(sys.argv[5], encoding='latin-1'):
    c = rad.replace(' ', '').strip().split(',')
    if len(c) >= 5 and len(c[0]) == 8 and c[0].isdigit(): rf[dt.date(int(c[0][:4]), int(c[0][4:6]), int(c[0][6:]))] = float(c[-1]) / 100
rfd = sorted(rf); E = pd.read_csv(sys.argv[6]); sig = B['HV|21'].astype(float); summa, antal, djup = 0.0, 0, []
NAMN = {'S&P 500 med utdelning': '_GSPC', 'Nasdaq-100': '_NDX', 'Sverige': '_OMX', 'Tyskland': '_GDAXI', 'Storbritannien': '_FTSE', 'Frankrike': '_FCHI', 'Schweiz': '_SSMI', 'Nederländerna': '_AEX', 'Spanien': '_IBEX', 'Italien': 'FTSEMIB.MI', 'Belgien': '_BFX', 'Österrike': '_ATX', 'Japan': '_N225', 'Hongkong': '_HSI', 'Sydkorea': '_KS11', 'Australien': '_AXJO', 'Singapore': '_STI', 'Taiwan': '_TWII', 'Kanada': '_GSPTSE'}
for bors, s in NAMN.items():
    if bors not in dom['pengar']: continue
    g = (T.s == s).values & np.isfinite(sig); dd = [x.date() for x in T.datum[g]]; mal = [min(1.5, max(1.0, 1 / math.sqrt(x))) for x in sig[g]]; nu, andel = 1.0, {}        # 1,25 · 0,8 = 1; gissningen är redan delad med långtidsnivån
    for k, d in enumerate(dd):
        sist = k == len(dd) - 1 or dd[k + 1].isocalendar()[:2] != d.isocalendar()[:2]
        if sist and abs(mal[k] - nu) >= 0.10: nu = mal[k]
        andel[d] = nu
    z = E[E.bors == bors]; dagar, kap = [], []
    for d, k in zip(z.datum, z.kapital_bh):
        if not kap or k != kap[-1]: dagar.append(dt.date.fromisoformat(str(d)[:10])); kap.append(k)
    ex, sen_a, i = [], None, 0
    for d in dagar:
        while i < len(dd) and dd[i] <= d: sen_a = (dd[i], andel[dd[i]]); i += 1
        ex.append(sen_a[1] if sen_a and (d - sen_a[0]).days <= 10 else None)
    rad = []
    for k in range(2, len(dagar)):
        if ex[k - 2] is None: continue
        n = np.searchsorted(rfd, dagar[k], side='right') - 1; rad.append((ex[k - 2], kap[k] / kap[k - 1] - 1, rf[rfd[n]] if n >= 0 else 0.0))
    snitt = sum(r[0] for r in rad) / len(rad); fore, km, kf, tm, tf, dm, df = rad[0][0], 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    for e, r, q in rad:
        km += math.log(1 + e * r - (e - 1) * (q + 0.005 / 252) - 0.001 * abs(e - fore)); kf += math.log(1 + snitt * r - (snitt - 1) * (q + 0.005 / 252)); fore = e; tm, tf = max(tm, km), max(tf, kf); dm, df = min(dm, math.exp(km - tm) - 1), min(df, math.exp(kf - tf) - 1)
    summa += km - kf; antal += len(rad); djup.append(dm - df)
    if s in ('_GSPC', '_OMX', '_N225'):
        u = dom['pengar'][bors]; visa('pengar %s, motorn per år' % bors, math.exp(km * 252 / len(rad)) - 1, u['Motorns extra andel']['ar'], 1e-5); visa('pengar %s, motorn största fall' % bors, dm, u['Motorns extra andel']['storsta_fall'], 1e-5); visa('pengar %s, fast andel per år' % bors, math.exp(kf * 252 / len(rad)) - 1, u['Fast extra andel, samma medel']['ar'], 1e-5)
visa('P6', summa / antal * 252, H['P6']['effekt'], 1e-5); visa('P6 djupaste fall, skillnad', sum(djup) / len(djup), H['P6']['djupaste_fall_skillnad'], 1e-5)
print('fel:', fel); sys.exit(1 if fel else 0)
