"""H-TOLV-1c mot V063 (CLAUDE-CODE, fenomensessionen, 2026-12-25). Bara beskrivning: ingen dom, ingen avkastning.
Platserna räknas med V063:s egen regel (integrate.py): bara RATED med en effekt som inte är noll på fyra decimaler, störst först, källans plats avgör lika tal. Regeln kontrolleras genom att v1.5-serien ska ge V063:s platser cell för cell.
python3 -I jamfor_v063.py selftest | kor <V063-panel> <v1.5-serie> <1b-serie> <1c-serie> <bnp.csv> <ut.json>"""
import sys, json
import numpy as np, pandas as pd
RORLIGT = ['status', 'unknown_or_zero_reason', 'assoc_12m_pp', 'spread80_low_pp', 'spread80_high_pp', 'abs_assoc_pp', 'sign', 'rank_abs_effect', 'rank_among_rated', 'p_largest', 'channel_deduction_pp', 'beta', 'effect_label', 'interval_label']   # det enda som får skilja för H och J mot 1b


def rang(D):
    """V063:s plats per rad. Ägarregeln om pandemin är inte med här, precis som i kolumnen economic_rank."""
    q = D[D.status.eq('RATED') & D.assoc_12m_pp.notna() & D.assoc_12m_pp.ne(0)]; s = q.assign(ab=q.assoc_12m_pp.abs()).sort_values(['date', 'ab', 'rank_abs_effect', 'state_id'], ascending=[True, False, True, True]); r = pd.Series(np.nan, D.index); r.loc[s.index] = s.groupby('date').cumcount() + 1; return r


def olika(a, b): return ~((a == b) | (a.isna() & b.isna()))


def lagen(D, r):
    d = D.assign(r=r); d = d[d.r.notna()]; g = d.groupby('date'); return dict(rangceller=len(d), ids=sorted(d.state_id.unique()), per_dag=g.size(), topp={k: d[d.r <= k].groupby('date').state_id.agg(frozenset) for k in (1, 2, 5)}, d=d)


def t2(W, y, start, slut, med_pandemi=False):
    """V063:s T2: största väntade BNP-sänkning sista dagen i kvartalet mot hur långt BNP hamnar under tioårstrenden de fyra kvartalen efter."""
    w = W.loc[start:slut]; s = (-w.min(axis=1)).clip(lower=0).groupby(w.index.to_period('Q')).last(); R = []
    for q, x in s.items():
        if pd.isna(x) or q - 40 not in y or q + 4 not in y or (not med_pandemi and pd.Period('2019Q2') <= q <= pd.Period('2020Q4')): continue
        g = (y[q] / y[q - 40]) ** .1; R.append((x, 100 * np.mean([g ** (i / 4) - y[q + i] / y[q] for i in range(1, 5)])))
    f = pd.DataFrame(R, columns=['x', 'y']); return dict(n=len(f), rangkorr=round(float(f.x.rank().corr(f.y.rank())), 6))


def kor(fv, f15, f1b, f1c, fbnp, ut):
    las = lambda f: pd.read_csv(f, low_memory=False); V, A, B, C = las(fv), las(f15), las(f1b), las(f1c); A = A[A.state_id != 'N'].reset_index(drop=True); nyckel = ['date', 'state_id']; V = V.set_index(nyckel).reindex(pd.MultiIndex.from_frame(C[nyckel])).reset_index()
    for X in (A, B): assert (X.date.values == C.date.values).all() and (X.state_id.values == C.state_id.values).all()
    R = {}; r63, r15, r1b, r1c = V.economic_rank, rang(A), rang(B), rang(C); R['regeln_ger_v063'] = dict(platser=int(r63.notna().sum()), avvikelser=int(olika(r15, r63).sum()))
    tretton = sorted(set(V[r63.notna()].state_id)); m = C.state_id.isin(tretton); falt = [('impact_pp', 'assoc_12m_pp'), ('impact_low_pp', 'spread80_low_pp'), ('impact_high_pp', 'spread80_high_pp')] + [(k, k) for k in ('status', 'dose', 'dose_component', 'beta', 'known_from', 'obs_end', 'data_status', 'effect_label', 'strength_0_100', 'strength_known_from')]
    R['tretton_mot_v063'] = dict(ids=tretton, rader=int(m.sum()), avvikelser={b: int(olika(V[a][m], C[b][m]).sum()) for a, b in falt})
    for s in ('H', 'J'):
        k = C.state_id == s; fel = {f: int(olika(B[f][k], C[f][k]).sum()) for f in C.columns}; R[f'{s}_mot_1b'] = dict(orort_som_ska_vara_orort={f: v for f, v in fel.items() if v and f not in RORLIGT}, andrade={f: v for f, v in fel.items() if v and f in RORLIGT})
    LV, LB, LC = lagen(V, r63), lagen(B, r1b), lagen(C, r1c); alla = sorted(C.date.unique()); per = lambda L: L['per_dag'].reindex(alla, fill_value=0)
    R['tackning'] = {n: dict(rangceller=L['rangceller'], antal_id=len(L['ids']), dagar_minst_fem=int((per(L) >= 5).sum()), dagar_farre=int((per(L) < 5).sum()), topp2_hold=int(per(L).clip(upper=2).sum())) for n, L in (('V063', LV), ('1b', LB), ('1c', LC))}
    mangd = lambda X, k: X['topp'][k].reindex(alla).fillna('').tolist(); byten = lambda X, Y: {f'topp{k}': sum(u != v for u, v in zip(mangd(X, k), mangd(Y, k))) for k in (1, 2, 5)}; R['dagar_som_skiljer'] = {'V063_1c': byten(LV, LC), '1b_1c': byten(LB, LC)}
    R['utan_rang'] = {s: int(r1c[C.state_id == s].notna().sum()) for s in ('P+7', 'M', 'P+3', 'G', 'G-FIN', 'P', 'P+2', 'P+5', 'P+8')}; R['ids_1c'] = LC['ids']
    for s in ('H', 'J'):
        R[s] = {}
        for n, D, r in (('1b', B, r1b), ('1c', C, r1c)):
            q = D[D.state_id == s].assign(r=r); on = q[q.r.notna()]; e = on.assoc_12m_pp.abs(); R[s][n] = dict(dagar_med_utslag=int((q.gross_effect_pp.abs() > 0).sum()), dagar_med_rang=len(on), helt_bortdragna=int((q.status == 'CONDITIONAL_ZERO').sum()), dagar_etta=int((on.r == 1).sum()), dagar_topp2=int((on.r <= 2).sum()), dagar_topp5=int((on.r <= 5).sum()), storsta=round(-float(e.max()), 4), storsta_dag=str(on.loc[e.idxmax(), 'date']), snitt=round(-float(e.mean()), 4), per_ar={a: int(v) for a, v in on.groupby(on.date.str[:4]).size().items()}, etta_per_ar={a: int(v) for a, v in on[on.r == 1].groupby(on.date.str[:4]).size().items()})
        x, y_ = (D[D.state_id == s].set_index('date').assoc_12m_pp.fillna(0) for D in (B, C)); d = (y_.abs() - x.abs()); R[s]['skillnad'] = dict(dagar_mindre=int((d < 0).sum()), dagar_storre=int((d > 0).sum()), dagar_lika_med_utslag=int(((d == 0) & (x != 0)).sum()), mest_mindre=[str(d.idxmin()), round(float(d.min()), 4)], mest_storre=[str(d.idxmax()), round(float(d.max()), 4)], tappar_rang=int(((x != 0) & (y_ == 0)).sum()), far_rang=int(((x == 0) & (y_ != 0)).sum()))
    e1 = {n: L['d'][L['d'].r == 1].set_index('date').state_id.reindex(alla) for n, L in (('V063', LV), ('1c', LC))}; b = e1['V063'].fillna('ingen') != e1['1c'].fillna('ingen'); R['ettan'] = {f'{x} -> {y}': int(v) for (x, y), v in pd.DataFrame(dict(x=e1['V063'][b], y=e1['1c'][b])).value_counts().items()}; t = pd.Series(np.where(b, e1['1c'], ''), alla); g = (t != t.shift()).cumsum(); R['ettan_perioder'] = [dict(fran=x.index[0], till=x.index[-1], dagar=len(x), etta=x.iloc[0]) for _, x in t.groupby(g) if x.iloc[0]]
    bnp = pd.read_csv(fbnp); y = pd.Series(bnp.bnp.values, pd.PeriodIndex(bnp.kvartal, freq='Q')); vid = lambda D: (lambda w: w.set_axis(pd.to_datetime(w.index)))(D.pivot(index='date', columns='state_id', values='assoc_12m_pp'))
    R['T2'] = {n: dict(fran_2000_utan_pandemin=t2(W, y, '2000-01-01', '2026-12-24'), fran_2000_med_pandemin=t2(W, y, '2000-01-01', '2026-12-24', True), t_1970_99=t2(W, y, '1970-01-01', '1999-12-31'), fran_2010=t2(W, y, '2010-01-01', '2026-12-24')) for n, W in (('V063', vid(A)), ('1b', vid(B)), ('1c', vid(C)))}
    dagar = ['1990-07-16', '2007-08-09', '2008-09-15', '2008-12-31', '2009-03-09', '2010-06-30', '2011-10-03', '2016-02-11', '2020-04-29', '2022-10-14', '2023-03-17', alla[-1]]; topp = lambda D, r, d: [f'{s} {e:+.2f}' for s, e, _ in sorted(((s, e, x) for s, e, x in zip(D.state_id[D.date == d], D.assoc_12m_pp[D.date == d], r[D.date == d]) if x <= 6), key=lambda z: z[2])]
    R['dagar'] = {d: {'V063': topp(A, r15, d), '1b': topp(B, r1b, d), '1c': topp(C, r1c, d)} for d in dagar}; sist = C[C.date == alla[-1]].assign(plats=r1c[C.date == alla[-1]]).sort_values('plats'); R['sista_dagen'] = json.loads(sist[sist.plats.notna()][['plats', 'state_id', 'assoc_12m_pp', 'spread80_low_pp', 'spread80_high_pp', 'known_from', 'data_status']].to_json(orient='records'))
    json.dump(R, open(ut, 'w'), ensure_ascii=False, indent=1); return R


def selftest():
    D = pd.DataFrame([('d1', 'A', 'RATED', -.5, 2), ('d1', 'B', 'RATED', .5, 1), ('d1', 'C', 'RATED', 0., 3), ('d1', 'E', 'UNKNOWN', np.nan, np.nan), ('d2', 'A', 'INACTIVE_BASELINE', 0., np.nan), ('d2', 'B', 'RATED', .1, 1)], columns=['date', 'state_id', 'status', 'assoc_12m_pp', 'rank_abs_effect']); r = rang(D); L = lagen(D, r)
    y = pd.Series(100 * 1.01 ** np.arange(80), pd.period_range('1985Q1', periods=80, freq='Q')); w = pd.DataFrame({'B': -np.linspace(1, 0, 200)}, pd.date_range('2000-01-01', periods=200, freq='7D')); y2 = y.copy(); y2.iloc[62:] *= .9
    ok = [('lika stora: källans plats avgör', r.iloc[:2].tolist() == [2., 1.]), ('noll på fyra decimaler och UNKNOWN får ingen plats', r.iloc[2:5].isna().all()), ('ny dag börjar om', r.iloc[5] == 1), ('topplistor', L['topp'][1].to_dict() == {'d1': frozenset('B'), 'd2': frozenset('B')} and L['rangceller'] == 3), ('saknat mot saknat är lika', olika(pd.Series([np.nan, 1., 1.]), pd.Series([np.nan, 1., 2.])).tolist() == [False, False, True]), ('T2 räknar varje kvartal en gång', t2(w, y2, '2000-01-01', '2003-12-31')['n'] == 16)]
    for n, v in ok: print('OK ' if v else 'FEL', n)
    print(sum(bool(v) for _, v in ok), 'av', len(ok)); return all(bool(v) for _, v in ok)


if __name__ == '__main__':
    if sys.argv[1] == 'selftest': sys.exit(0 if selftest() else 1)
    if sys.argv[1] == 'kor': kor(*sys.argv[2:8])
