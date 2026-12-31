"""H-LAR-1, steg 3: domen. Läser gissningarna, blandar kandidaterna med vikter som lärs av gamla fel, jämför och dömer.
python3 -I doma.py <panel.pkl> <pylib> <kodmapp> <utmapp> <french.csv> <exit_dag.csv.gz>"""
import os, sys
if __name__ == '__main__': sys.path.insert(0, sys.argv[2]); sys.path.insert(0, sys.argv[3])
import json, pickle, numpy as np, pandas as pd, lar
SISTA = pd.Timestamp('2022-07-01'); B = 10000; BLOCK, BLOCK_FALL, BLOCK_AR = (63, 252), (126, 252), (252,)       # p och intervall är det sämsta av blocklängderna
MINST = {'P1': 0.01, 'P2': 0.01, 'P3': 0.01, 'P4': 0.01, 'P5': 0.01, 'P6': 0.0025}
ETA, GLOM = 1.0, 250

def qlike(y, f): return y / f - np.log(y / f) - 1
def logf(e, p): p = np.clip(p, 1e-4, 1 - 1e-4); return -(e * np.log(p) + (1 - e) * np.log(1 - p))

def vikter(L, klar, datum):
    """L: förlust per datum och kandidat. Vikten dag t bygger bara på gissningar vars facit var färdigt före dag t."""
    n, K = L.shape; A = np.maximum.accumulate(klar.values.astype('datetime64[ns]')); d = datum.values.astype('datetime64[ns]'); lam = 0.5 ** (1 / GLOM); S = np.zeros(K); W = np.zeros((n, K)); j = 0
    for t in range(n):
        S *= lam
        while j < t and A[j] < d[t]:
            if np.isfinite(L[j]).all(): S += L[j] * lam ** (t - j)
            j += 1
        e = np.exp(-ETA * (S - S.min())); W[t] = 0.9 * e / e.sum() + 0.1 / K
    return W
def blanda(F, y, T, h):
    """F: kandidaternas gissningar (rad × kandidat) på testraderna. Samma vikter för alla marknader en viss dag."""
    ok = np.isfinite(y) & np.isfinite(F).all(1); L = np.full(F.shape, np.nan); L[ok] = np.column_stack([qlike(y[ok], F[ok, k]) for k in range(F.shape[1])])
    g = pd.DataFrame(L).groupby(T.datum.values).mean(); k = pd.Series(T['klar%d' % h].values).fillna(pd.Timestamp('2100-01-01')).groupby(T.datum.values).max(); W = vikter(g.values, k, pd.Series(g.index))
    w = pd.DataFrame(W, index=g.index).reindex(T.datum.values).values; return (w * F).sum(1), pd.DataFrame(W, index=g.index)

def boot(S, n, block, seed=1, b=B):
    if isinstance(block, tuple):
        r = [boot(S, n, k, seed, b) for k in block]; return dict(r[0], lo=min(x['lo'] for x in r), hi=max(x['hi'] for x in r), p=max(x['p'] for x in r))
    """Cirkulär blockbootstrap av kvoten summa(S)/summa(n) över datum. Ger medel, 95 % intervall och ensidigt p (centrerat)."""
    S, n = np.asarray(S, float), np.asarray(n, float); m = len(S); block = min(block, max(1, m // 4)); k = int(np.ceil(m / block)); rng = np.random.default_rng(seed)
    cS = np.concatenate([[0], np.cumsum(np.concatenate([S, S[:block]]))]); cn = np.concatenate([[0], np.cumsum(np.concatenate([n, n[:block]]))]); i = rng.integers(0, m, (b, k))
    st = (cS[i + block] - cS[i]).sum(1) / (cn[i + block] - cn[i]).sum(1); med = S.sum() / n.sum(); lo, hi = np.percentile(st, [2.5, 97.5])
    return dict(effekt=float(med), lo=float(lo), hi=float(hi), p=float((1 + (st - med >= med).sum()) / (b + 1)), dagar=int(m))

def jamfor(FA, FB, Y, T, mask, namn, block=BLOCK):
    """Relativ förbättring av A mot B, medel av tre horisonter, marknadsdagar väger lika. FA, FB: {h: gissning}."""
    ok = mask.copy()
    for h in lar.H: ok &= np.isfinite(Y[h]) & np.isfinite(FA[h]) & np.isfinite(FB[h])
    d = T.datum.values[ok]; tot = 0; per = {}
    for h in lar.H:
        a, b = qlike(Y[h][ok], FA[h][ok]), qlike(Y[h][ok], FB[h][ok]); x = (b - a) / b.mean(); tot = tot + x / len(lar.H); per[h] = dict(A=float(a.mean()), B=float(b.mean()), battre=float(1 - a.mean() / b.mean()))
        g = pd.Series(x).groupby(d).agg(['sum', 'size']); per[h].update({k: v for k, v in boot(g['sum'], g['size'], block).items() if k in ('lo', 'hi', 'p')})
    g = pd.Series(tot).groupby(d).agg(['sum', 'size']); r = boot(g['sum'], g['size'], block); s = g[g.index >= SISTA]; r['sista'] = float(s['sum'].sum() / s['size'].sum()) if len(s) else None
    ar = g.groupby(pd.DatetimeIndex(g.index).year).sum(); r['per_ar'] = {int(k): round(float(v), 4) for k, v in (ar['sum'] / ar['size']).items()}
    mk = pd.Series(tot).groupby(T.s.values.astype(str)[ok]).mean(); r['marknader_battre'] = [int((mk > 0).sum()), len(mk)]; r['per_marknad'] = {k: round(float(v), 4) for k, v in mk.items()}; r['per_horisont'] = per; r['rader'] = int(ok.sum()); r['namn'] = namn; return r

def neutral(FA, FB, T, mask):
    """Samma jämförelse mot vanliga kvadrerade dagsavkastningar, som ingen av upplösningarna är byggd av."""
    ut = {}
    for h in lar.H:
        y = T['ycc%d' % h].values / T.V.values; ok = mask & np.isfinite(y) & np.isfinite(FA[h]) & np.isfinite(FB[h]); x = (y / FB[h] + np.log(FB[h]) - y / FA[h] - np.log(FA[h]))[ok]
        g = pd.Series(x).groupby(T.datum.values[ok]).agg(['sum', 'size']); r = boot(g['sum'], g['size'], BLOCK); ut[h] = {k: r[k] for k in ('effekt', 'lo', 'hi', 'p')}
    return ut

def basfall(T, k, h, mask):
    """Marknadens egen andel av tidigare dagar (samma sort) som följdes av ett fall, krympt mot alla börsers andel med 500 dagars tyngd."""
    e, kl, d = T[k].values, T['klar%d' % h].values.astype('datetime64[ns]'), T.datum.values.astype('datetime64[ns]'); ut = np.full(len(T), np.nan); g = mask & np.isfinite(e)
    o = np.argsort(kl[g], kind='stable'); ka, ea = kl[g][o], np.concatenate([[0], np.cumsum(e[g][o])]); j = np.searchsorted(ka, d, side='left'); alla = (ea[j] + 1) / (j + 100); s = T.s.values.astype(str)
    for m in np.unique(s[mask]):
        q = g & (s == m); r = mask & (s == m); o = np.argsort(kl[q], kind='stable'); c = np.concatenate([[0], np.cumsum(e[q][o])]); j = np.searchsorted(kl[q][o], d[r], side='left'); ut[r] = (c[j] + 500 * alla[r]) / (j + 500)
    return ut
def auc(e, p): r = pd.Series(p).rank().values; a = e.sum(); b = len(e) - a; return float((r[e == 1].sum() - a * (a + 1) / 2) / (a * b)) if a and b else None

def varning(T, p, k, b, mask, block, namn):
    e = T[k].values; ok = mask & np.isfinite(e) & np.isfinite(p) & np.isfinite(b); x = logf(e[ok], b[ok]) - logf(e[ok], p[ok]); L = logf(e[ok], b[ok]).mean(); d = T.datum.values[ok]
    g = pd.Series(x / L).groupby(d).agg(['sum', 'size']); r = boot(g['sum'], g['size'], block); s = g[g.index >= SISTA]; r['sista'] = float(s['sum'].sum() / s['size'].sum()) if len(s) else None
    m = T.s.values.astype(str)[ok]; r.update(namn=namn, rader=int(ok.sum()), andel_fall=float(e[ok].mean()), medel_gissning=float(p[ok].mean()), auc=auc(e[ok], p[ok]), auc_bas=auc(e[ok], b[ok]))
    z = [auc(e[ok][m == q], p[ok][m == q]) for q in np.unique(m)]; z = [v for v in z if v is not None]; r['auc_inom_marknad'] = float(np.mean(z)) if z else None
    ar = pd.DatetimeIndex(d).year.values; larm = np.zeros(len(d), bool)                              # varning = bland de 10 % högsta hittills
    for y in np.unique(ar)[1:]: larm[ar == y] = p[ok][ar == y] >= np.quantile(p[ok][ar < y], 0.9)
    q = ar > ar.min(); ee = e[ok]; dd = pd.DatetimeIndex(d); hd = pd.Series(dd[(ee == 1) & q]).drop_duplicates().sort_values(); ep = (hd.diff().dt.days.fillna(999) > 45).cumsum() if len(hd) else pd.Series(dtype=int); traff = []
    for _, u in hd.groupby(ep.values): w = (dd >= u.iloc[0]) & (dd <= u.iloc[-1]) & (ee == 1); traff.append([str(u.iloc[0])[:10], str(u.iloc[-1])[:10], int(len(np.unique(m[w]))), int(len(np.unique(m[w & larm])))])
    r['varning'] = dict(andel_dagar=float(larm[q].mean()), fall_efter_varning=float(ee[q & larm].mean()) if (q & larm).any() else None, fall_utan=float(ee[q & ~larm].mean()), fangade=float(larm[q & (ee == 1)].mean()) if (q & (ee == 1)).any() else None, episoder=traff); return r

BORS = {'S&P 500 med utdelning': '_GSPC', 'Nasdaq-100': '_NDX', 'Sverige': '_OMX', 'Tyskland': '_GDAXI', 'Storbritannien': '_FTSE', 'Frankrike': '_FCHI', 'Schweiz': '_SSMI', 'Nederländerna': '_AEX', 'Spanien': '_IBEX', 'Italien': 'FTSEMIB.MI',
        'Belgien': '_BFX', 'Österrike': '_ATX', 'Japan': '_N225', 'Hongkong': '_HSI', 'Sydkorea': '_KS11', 'Australien': '_AXJO', 'Singapore': '_STI', 'Taiwan': '_TWII', 'Kanada': '_GSPTSE'}
def lage(s21, V, dagar):
    """Extra andel 100–150 % efter gissad risk. Beslut sista handelsdagen i veckan, ändras bara om skillnaden är minst 0,10."""
    mal = np.clip(1.25 * 0.8 * np.sqrt(V) / np.sqrt(s21), 1.0, 1.5); v = pd.Series(dagar).dt.isocalendar(); nyckel = (v.year * 100 + v.week).values; sist = np.append(nyckel[1:] != nyckel[:-1], True); e = np.ones(len(mal)); nu = 1.0
    for t in range(len(mal)):
        if sist[t] and np.isfinite(mal[t]) and abs(mal[t] - nu) >= 0.10: nu = mal[t]
        e[t] = nu
    return e
def matt(x):
    k = np.exp(np.cumsum(x)); a = len(x) / 252; dd = (k / np.maximum.accumulate(np.concatenate([[1], k]))[1:] - 1).min(); return dict(ar=float(k[-1] ** (1 / a) - 1), storsta_fall=float(dd), svangning=float(np.std(x) * np.sqrt(252)))
def pengar(T, f21, exitfil, rf, avgift=0.001, paslag=0.005):
    E = pd.read_csv(exitfil, parse_dates=['datum']); rad, skillnad = {}, []
    for bors, s in BORS.items():
        x = E[E.bors == bors].set_index('datum'); x = x[x.kapital_bh != x.kapital_bh.shift(1)]; i = (T.s.values.astype(str) == s) & np.isfinite(f21); t = T[i]; e = pd.Series(lage(f21[i] * t.V.values, t.V.values, t.datum), index=t.datum.values)
        if len(e) < 500: continue
        R = x.kapital_bh.pct_change(); e = e.reindex(R.index, method='ffill', tolerance=pd.Timedelta(days=10)).shift(2); m = e.notna() & R.notna(); R, e = R[m], e[m]; r0 = rf.reindex(R.index, method='ffill').fillna(0.0).values   # beslut dag t, affär vid stängning t+1
        till = lambda ex: np.log(np.maximum(1 + ex * R.values - np.maximum(ex - 1, 0) * (r0 + paslag / 252) + np.where(ex < 1, (1 - ex) * r0, 0) - avgift * np.abs(np.diff(ex, prepend=ex[0])), 1e-6))
        ev = e.values; fast = np.full(len(ev), ev.mean()); r83 = np.log1p(x.kapital_8_3.pct_change().reindex(R.index).fillna(0).values); st = np.isclose(r83, np.log1p(R.values), atol=1e-7)       # inne = samma avkastning som börsen
        A = {'Köp och behåll': np.log1p(R.values), 'Fast extra andel, samma medel': till(fast), 'Motorns extra andel': till(ev), '8.3': r83, '8.3 + fast extra': r83 + st * (till(fast) - np.log1p(R.values)), '8.3 + motorns extra': r83 + st * (till(ev) - np.log1p(R.values))}
        rad[bors] = {k: matt(v) for k, v in A.items()} | {'medelandel': float(ev.mean()), 'fran': str(R.index[0])[:10], 'till': str(R.index[-1])[:10], 'byten_per_ar': float((np.abs(np.diff(ev)) > 0).sum() / (len(ev) / 252))}
        skillnad.append(pd.Series(A['Motorns extra andel'] - A['Fast extra andel, samma medel'], index=R.index))
    D = pd.concat(skillnad, axis=1, sort=True); g = D.agg(['sum', 'count'], axis=1); r = boot(g['sum'] * 252, g['count'], BLOCK); s = g[g.index >= SISTA]; r['sista'] = float(s['sum'].sum() * 252 / s['count'].sum())
    dj = np.mean([rad[b]['Motorns extra andel']['storsta_fall'] - rad[b]['Fast extra andel, samma medel']['storsta_fall'] for b in rad]); r.update(namn='Motorns extra andel mot fast extra andel', djupaste_fall_skillnad=float(dj), borser=len(rad)); return r, rad

def holm(p):
    k = sorted(p, key=p.get); ut, m = {}, 0.0
    for i, q in enumerate(k): m = max(m, min(1.0, (len(k) - i) * p[q])); ut[q] = m
    return ut
def dom(r, minst, padj, extra=True):
    if padj < 0.05 and r['effekt'] >= minst and (r['sista'] is not None and r['sista'] > 0) and extra: return 'STÖD'
    return 'EJ STÖD' if r['hi'] < minst or r['effekt'] <= 0 else 'OAVGJORT'

def las_rf(fil):
    rad = [x.split(',') for x in open(fil, encoding='latin-1') if x[:8].strip().isdigit() and len(x.split(',')[0].strip()) == 8]     # datum, Mkt-RF, SMB, HML, RF i procent per dag
    return pd.Series([float(x[-1]) / 100 for x in rad], index=pd.to_datetime([x[0].strip() for x in rad]))

def ladda(ut, s, T, i):
    z = np.load(f'{ut}/motor-{s}.npz'); return {h: np.column_stack([z['%d|%s%d' % (h, *k)][i] for k in lar.KAND]) for h in lar.H}, z

def huvud(panel, UT, french, exitfil):
    D = pickle.load(open(panel, 'rb')); T0 = pd.read_pickle(UT + '/tabell.pkl'); i = np.where((T0.datum >= '%d-01-01' % lar.AR0))[0]; T = T0.iloc[i].reset_index(drop=True); s = T.s.values.astype(str); IND, FON = np.isin(s, D['INDEX']), np.isin(s, D['FONDER']); typ = T.typ.values.astype(str)
    Y = {h: np.clip(T['y%d' % h].values / T.V.values, 1e-3, 200) for h in lar.H}; M, W, LIKA, FRYS, FRYS_LIKA = {}, {}, {}, {}, {}
    for q in lar.SETS:
        F, z = ladda(UT, q, T, i); M[q] = {}; LIKA[q] = {h: F[h].mean(1) for h in lar.H}
        for h in lar.H:
            facit = np.clip(z['fri|%d' % h][i].astype(float), 1e-3, 200) if q == 'HV' else np.where(np.isfinite(T['y%d' % h].values), Y[h], np.nan)     # motorns vikter lärs utan tick
            M[q][h], W[q, h] = blanda(F[h], facit, T, h)
            if q == 'HV': G = np.column_stack([z['frys|%d|%s%d' % (h, *k)][i] for k in lar.KAND]).astype(float); FRYS[h], _ = blanda(G, facit, T, h); FRYS_LIKA[h] = G.mean(1)
    Y = {h: np.where(np.isfinite(T['y%d' % h].values), Y[h], np.nan) for h in lar.H}
    R = pickle.load(open(UT + '/rivaler.pkl', 'rb')); nyckel = pd.MultiIndex.from_arrays([s, T.datum]); RR = pd.concat(R); RR = RR.reindex(nyckel); riv = {k: {h: RR['%s|%d' % (k, h)].values for h in lar.H} for k in ('EWMA', 'GJR', 'HAR', 'logHAR', 'VIX')}
    alla = IND & np.all([np.isfinite(riv[k][h]) & np.isfinite(Y[h]) for k in ('EWMA', 'GJR', 'HAR', 'logHAR') for h in lar.H], axis=0); nivaer = {k: {h: float(qlike(Y[h][alla], riv[k][h][alla]).mean()) for h in lar.H} for k in ('EWMA', 'GJR', 'HAR', 'logHAR')}
    bast = min(nivaer, key=lambda k: np.mean([nivaer[k][h] / min(nivaer[j][h] for j in nivaer) for h in lar.H])); hv = {h: float(qlike(Y[h][alla], M['HV'][h][alla]).mean()) for h in lar.H}
    ut = {'nivaer': nivaer | {'motorn HV': hv}, 'basta_enkla': bast}; P = {}
    P['P1'] = jamfor(M['T'], M['H'], Y, T, FON & (typ == 'T'), 'Tick mot högsta/lägsta, 36 börsfonder')
    P['P2'] = jamfor(M['H'], M['C'], Y, T, IND & (typ != 'C'), 'Högsta/lägsta mot bara stängning, börsindex')
    P['P3'] = jamfor(M['HV'], riv[bast], Y, T, alla, 'Tränad motor mot bästa enkla standard (%s)' % bast)
    P['P4'] = jamfor(M['HV'], FRYS, Y, T, IND, 'Omtränad varje år mot fryst 2004')
    zf = {q: np.load(f'{UT}/fall-{q}.npz') for q in ('HV', 'TV')}; pr = {(q, k): np.mean([zf[q]['%s|%s' % (k, m)][i] for m in ('lin', 'trad')], axis=0) for q in zf for k in lar.FALLEN}; nara = T.nara.values.astype(bool)
    s0 = np.isin(T0.s.values.astype(str), D['INDEX']); n0 = s0 & T0.nara.values.astype(bool); BT = {(k, u): basfall(T0, k, lar.FALLEN[k][0], q)[i] for k in lar.FALLEN for u, q in (('nara', n0), ('alla', s0))}      # hela historien, som motorn
    P['P5'] = varning(T, pr['HV', 'fall21'], 'fall21', BT['fall21', 'nara'], IND & nara, BLOCK_FALL, 'Varning före fall ≥10 % inom 21 dagar, nära toppen')
    P['P6'], ut['pengar'] = pengar(T, M['HV'][21], exitfil, las_rf(french))
    pj = holm({k: P[k]['p'] for k in P})
    for k in P: P[k]['p_holm'] = pj[k]; P[k]['minst'] = MINST[k]; P[k]['DOM'] = dom(P[k], MINST[k], pj[k], k != 'P6' or P[k]['djupaste_fall_skillnad'] >= -0.02)
    ut['huvud'] = P; S = {}
    par = {'P1': (M['T'], M['H'], FON & (typ == 'T')), 'P2': (M['H'], M['C'], IND & (typ != 'C')), 'P3': (M['HV'], riv[bast], alla), 'P4': (M['HV'], FRYS, IND)}
    S['neutralt mått'] = {k: neutral(a, b, T, m) for k, (a, b, m) in par.items()}
    S['med tick+VIX mot motorn, fonder'] = jamfor(M['TV'], M['HV'], Y, T, FON & (typ == 'T'), ''); S['tick mot dag, S&P 500 (index)'] = jamfor(M['T'], M['H'], Y, T, (s == '_GSPC') & (typ == 'T'), ''); S['VIX tillför, index'] = jamfor(M['TV'], M['T'], Y, T, IND, ''); S['med tick+VIX mot motorn, index med tick'] = jamfor(M['TV'], M['HV'], Y, T, IND & (typ == 'T'), '')
    S['lärda vikter mot lika vikter'] = jamfor(M['HV'], LIKA['HV'], Y, T, IND, ''); S['hela inlärningen mot fryst utan inlärning'] = jamfor(M['HV'], FRYS_LIKA, Y, T, IND, ''); S['motorn mot VIX, S&P 500'] = jamfor(M['HV'], riv['VIX'], Y, T, (s == '_GSPC'), '')
    for k in ('EWMA', 'GJR', 'HAR', 'logHAR'): S['motorn mot ' + k] = jamfor(M['HV'], riv[k], Y, T, alla, '')
    S['varning 10 %, alla dagar'] = varning(T, pr['HV', 'fall21'], 'fall21', BT['fall21', 'alla'], IND, BLOCK_FALL, ''); S['varning 10 %, nära toppen, S&P 500'] = varning(T, pr['HV', 'fall21'], 'fall21', BT['fall21', 'nara'], (s == '_GSPC') & nara, BLOCK_FALL, ''); S['varning 10 %, nära toppen, med tick'] = varning(T, pr['TV', 'fall21'], 'fall21', BT['fall21', 'nara'], IND & nara, BLOCK_FALL, '')
    S['varning 20 % inom ett år, nära toppen'] = varning(T, pr['HV', 'fall252'], 'fall252', BT['fall252', 'nara'], IND & nara, BLOCK_AR, ''); S['varning 20 % inom ett år, alla dagar'] = varning(T, pr['HV', 'fall252'], 'fall252', BT['fall252', 'alla'], IND, BLOCK_AR, '')
    al = pd.DataFrame(json.load(open(UT + '/motor-HV_alder.json')), columns=['h', 'm', 'hl', 'ar', 'y', 'summa', 'n']); al['alder'] = al.y - al.ar; bas = al[al.alder == 0].groupby(['h', 'y'])[['summa', 'n']].sum(); al['kvot'] = al.summa / al.n / al.set_index(['h', 'y']).index.map(bas.summa / bas.n); S['ålder'] = al.groupby('alder').kvot.mean().round(4).to_dict()
    S['vikter vid årsskiften'] = {'%s|%d' % (q, h): {str(d)[:10]: [round(float(x), 3) for x in W[q, h].loc[d]] for d in W[q, h].index[np.unique(np.searchsorted(W[q, h].index, [pd.Timestamp('%d-01-05' % y) for y in (2006, 2010, 2015, 2020, 2026)]))]} for q in ('HV',) for h in lar.H}
    ut['bisaker'] = S; json.dump(ut, open(UT + '/dom.json', 'w'), ensure_ascii=False, indent=1, default=str); np.savez_compressed(UT + '/blandat.npz', **{'%s|%d' % (q, h): M[q][h].astype(np.float32) for q in M for h in lar.H}, **{'FRYS|%d' % h: FRYS[h].astype(np.float32) for h in lar.H}, **{'bas|%s|%s' % k: v for k, v in BT.items()}, **{'p|%s|%s' % k: v.astype(np.float32) for k, v in pr.items()}); return ut
if __name__ == '__main__':
    u = huvud(sys.argv[1], sys.argv[4], sys.argv[5], sys.argv[6])
    for k, r in u['huvud'].items(): print(k, r['namn'], '| effekt %.4f [%.4f, %.4f] p %.4f Holm %.4f sista %.4f →' % (r['effekt'], r['lo'], r['hi'], r['p'], r['p_holm'], r['sista']), r['DOM'])
