"""H-TOLV-1, efterkoll v1 (CLAUDE-CODE, fenomensessionen). Vad ändras i listan när de tolv får underlag? Bara beskrivning, inget utfall, inga kurser.
python3 -I efterkoll_v1.py selftest | kor <v1.4 dag_id> <kandidat dag_id> <ut.json>
Säker etta = samma definition som V058 (integrate.py): den största effektens minsta storlek inom sitt spann är större än alla andras största storlek. Fristående: numpy, pandas."""
import sys, json
import numpy as np, pandas as pd
TOLV = ['G', 'G-FIN', 'H', 'J', 'M', 'P', 'P+2', 'P+3', 'P+5', 'P+7', 'P+8']
LIKA = ['status', 'unknown_or_zero_reason', 'strength_0_100', 'strength_component', 'strength_known_from', 'dose', 'dose_component', 'beta', 'assoc_12m_pp', 'spread80_low_pp', 'spread80_high_pp', 'abs_assoc_pp', 'sign', 'data_status', 'obs_end', 'known_from', 'effect_label']


def las(fil): return pd.read_csv(fil, compression='infer', low_memory=False)


def tabeller(D):
    """Dag x tillstånd: effekt utan tecken, minsta och största storlek inom spannet, om underlag finns, och kandidatens storlek."""
    ids = D.state_id.unique().tolist(); f = lambda k: D.pivot(index='date', columns='state_id', values=k)[ids]; e, l, h = f('assoc_12m_pp'), f('spread80_low_pp'), f('spread80_high_pp'); a = e.abs().where(e != 0)
    lo = pd.DataFrame(np.where(l * h <= 0, 0., np.minimum(l.abs(), h.abs())), e.index, ids).where(a.notna()); hi = pd.DataFrame(np.maximum(l.abs(), h.abs()), e.index, ids).where(a.notna()); return dict(a=a, lo=lo, hi=hi, har=f('status') != 'UNKNOWN', kand=f('candidate_effect_pp').abs() if 'candidate_effect_pp' in D else e * np.nan)


def etta(T):
    """Största effekten varje dag, och om den är säker."""
    a = T['a'].fillna(-1.); s = a.idxmax(axis=1).where(a.max(axis=1) > 0); A, lo, hi = a.values, T['lo'].fillna(0.).values, T['hi'].fillna(0.).values.copy(); i = A.argmax(1); r = np.arange(len(A)); v = lo[r, i]; hi[r, i] = -1.; return s, pd.Series((A.max(1) > 0) & (v > hi.max(1)), a.index)


def perioder(s):
    """Sammanhängande dagar med samma värde."""
    b = (s != s.shift()).cumsum(); g = s.groupby(b); return [dict(fran=x.index[0], till=x.index[-1], dagar=len(x), varde=x.iloc[0]) for _, x in g if isinstance(x.iloc[0], str)]


def klocka(v):
    """Groks och Muses invändning mot B i V059: ett värde kan inte vara känt samma dag som mätperioden slutar. Datum är ISO-text och jämförs som text."""
    return dict(rader=len(v), kant_efter_dagen=int((v.known_from > v.date).sum()), kant_senast_periodens_sista_dag=int((v.known_from <= v.obs_end).sum()), per_tillstand={k: dict(rader=len(g), minst_dagar_efter=int((pd.to_datetime(g.known_from) - pd.to_datetime(g.obs_end)).dt.days.min())) for k, g in v.groupby('state_id')}, datastatus={k: int(n) for k, n in v.data_status.value_counts().items()})


def kor(f13, f14):
    A, B = las(f13), las(f14); ids = set(B.state_id); bort = A[~A.state_id.isin(ids)]; A = A[A.state_id.isin(ids)].reset_index(drop=True); antal = len(ids)
    assert bort.assoc_12m_pp.isna().all(), 'ett avfört tillstånd hade en effekt i v1.4'
    assert (A.date.values == B.date.values).all() and (A.state_id.values == B.state_id.values).all(); R = dict(avforda=sorted(set(bort.state_id)), aktiva=antal)
    m = ~A.state_id.isin(TOLV).values; lika = {k: int((~((A[k][m] == B[k][m]) | (A[k][m].isna() & B[k][m].isna()))).sum()) for k in LIKA}; R['tretton_skillnader'] = dict(rader=int(m.sum()), olika_celler=sum(lika.values()), per_kolumn={k: v for k, v in lika.items() if v})
    a, b = tabeller(A), tabeller(B); n = len(a['a']); (s0, k0), (s1, k1) = etta(a), etta(b); ar = pd.Series(a['a'].index.str[:3] + '0-tal', a['a'].index)
    R['underlag'] = dict(dagar=n, celler=n * antal, med_underlag_fore=int(a['har'].values.sum()), med_underlag_efter=int(b['har'].values.sum()), i_snitt_per_dag_fore=round(float(a['har'].sum(1).mean()), 2), i_snitt_per_dag_efter=round(float(b['har'].sum(1).mean()), 2), sista_dagen_fore=int(a['har'].iloc[-1].sum()), sista_dagen_efter=int(b['har'].iloc[-1].sum()), per_decennium={d: [round(float(x), 2) for x in (a['har'].sum(1)[g.index].mean(), b['har'].sum(1)[g.index].mean())] for d, g in ar.groupby(ar)})
    R['per_tillstand'] = {s: dict(dagar_med_underlag=int(b['har'][s].sum()), dagar_med_rang=int(b['a'][s].notna().sum()), forsta=str(b['har'].index[b['har'][s]][0]) if b['har'][s].any() else None, sista=str(b['har'].index[b['har'][s]][-1]) if b['har'][s].any() else None, storsta_effekt=round(float(b['a'][s].max()), 3) if b['a'][s].notna().any() else None, dagar_etta=int((s1 == s).sum()), kandidatdagar=int((b['kand'][s] > 0).sum()), orsaker_unknown={k: int(v) for k, v in B[(B.state_id == s) & (B.status == 'UNKNOWN')].unknown_or_zero_reason.value_counts().items()}) for s in TOLV}
    saknas = lambda T, k: dict(dagar=int(k.sum()), utan_underlag={x: int(v) for x, v in zip(('minst', 'median', 'mest'), np.percentile((antal - T['har'].sum(1))[k], [0, 50, 100]))} if k.any() else None, orankad_kandidat_storre=int((T['kand'].max(axis=1) > T['a'].max(axis=1))[k].sum())); R['saker_etta'] = dict(fore=saknas(a, k0), efter=saknas(b, k1), samma_dagar_efter=saknas(b, k0))
    byt = (s0.fillna('') != s1.fillna('')); R['ettan'] = dict(dagar_byter=int(byt.sum()), tar_over={k: int(v) for k, v in s1[byt].value_counts().items()}, fran={f'{x} -> {y}': int(v) for (x, y), v in pd.DataFrame(dict(x=s0[byt].fillna('ingen'), y=s1[byt])).value_counts().items()}, perioder=sorted(perioder(s1.where(byt)), key=lambda p: p['fran']), minst_en_halv_procentenhet_fore=int((a['a'].max(axis=1) >= .5).sum()), minst_en_halv_procentenhet_efter=int((b['a'].max(axis=1) >= .5).sum()))
    v = B[B.state_id.isin(TOLV) & B.known_from.notna()]; R['klocka_tolv'] = klocka(v)
    nya = [s for s in TOLV if b['a'][s].notna().any()]; ovr = {s: b['a'].drop(columns=[s]).max(axis=1).fillna(0) for s in nya}; R['kanslighet_dagar_etta'] = {s: dict(p10=int((b['lo'][s].fillna(0) > ovr[s]).sum()), median=int((b['a'][s].fillna(0) > ovr[s]).sum()), p90=int((b['hi'][s].fillna(0) > ovr[s]).sum())) for s in nya}
    d = B[B.date == B.date.iloc[-1]]; R['sista_dagen'] = dict(datum=d.date.iloc[0], lista=json.loads(d.sort_values('rank_abs_effect', na_position='last')[['state_id', 'status', 'assoc_12m_pp', 'spread80_low_pp', 'spread80_high_pp', 'rank_abs_effect', 'candidate_effect_pp', 'effect_label', 'data_status', 'known_from', 'unknown_or_zero_reason']].to_json(orient='records'))); return R


def selftest():
    ok = []; ids = ['A', 'C', 'J', 'G-FIN']
    def ram(rad): return pd.DataFrame([{**{k: np.nan for k in LIKA}, 'date': d, 'state_id': s, 'status': 'UNKNOWN' if e is None else 'INACTIVE_BASELINE' if e == 0 else 'RATED', 'assoc_12m_pp': np.nan if e is None else e, 'spread80_low_pp': np.nan if e is None else l, 'spread80_high_pp': np.nan if e is None else h, 'candidate_effect_pp': k} for d, s, e, l, h, k in rad])
    D = ram([('2001-01-01', 'A', -2., -3., -1.5, np.nan), ('2001-01-01', 'C', -1., -1.4, -.5, np.nan), ('2001-01-01', 'J', None, 0, 0, np.nan), ('2001-01-01', 'G-FIN', None, 0, 0, -4.), ('2001-01-02', 'A', 0., 0., 0., np.nan), ('2001-01-02', 'C', -1., -2., -.5, np.nan), ('2001-01-02', 'J', .8, -.1, 1., np.nan), ('2001-01-02', 'G-FIN', None, 0, 0, np.nan)]); T = tabeller(D); s, k = etta(T)
    ok += [('största effekten', s.tolist() == ['A', 'C']), ('säker bara när spannen inte möts', k.tolist() == [True, False]), ('noll räknas som underlag men inte som effekt', bool(T['har'].loc['2001-01-02', 'A']) and np.isnan(T['a'].loc['2001-01-02', 'A'])), ('UNKNOWN är inte underlag', not T['har'].loc['2001-01-01', 'J']), ('spann över noll har minsta storlek noll', T['lo'].loc['2001-01-02', 'J'] == 0.), ('kandidaten syns men räknas inte', T['kand'].loc['2001-01-01', 'G-FIN'] == 4. and s.iloc[0] == 'A')]
    ok += [('perioder', perioder(pd.Series(['H', 'H', np.nan, 'H'], list('abcd'))) == [dict(fran='a', till='b', dagar=2, varde='H'), dict(fran='d', till='d', dagar=1, varde='H')])]
    K = klocka(pd.DataFrame(dict(date=['2001-02-10', '2001-02-10', '2001-02-10'], state_id=['G', 'G', 'H'], known_from=['2001-02-01', '2001-01-31', '2001-02-11'], obs_end=['2001-01-31'] * 3, data_status=['a', 'a', 'b']))); ok += [('klockan: känt för tidigt upptäcks', K['kant_efter_dagen'] == 1 and K['kant_senast_periodens_sista_dag'] == 1 and K['per_tillstand']['G']['minst_dagar_efter'] == 0 and K['per_tillstand']['H']['minst_dagar_efter'] == 11)]
    for n, v in ok: print('OK ' if v else 'FEL', n)
    print(sum(bool(v) for _, v in ok), 'av', len(ok)); return all(bool(v) for _, v in ok)


if __name__ == '__main__':
    if sys.argv[1] == 'selftest': sys.exit(0 if selftest() else 1)
    if sys.argv[1] == 'kor': R = kor(sys.argv[2], sys.argv[3]); json.dump(R, open(sys.argv[4], 'w'), ensure_ascii=False, indent=1); print(json.dumps({k: v for k, v in R.items() if k not in ('sista_dagen',)}, ensure_ascii=False, indent=1)[:6000])
