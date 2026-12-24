"""H-TOLV-1, tak v1 (CLAUDE-CODE, fenomensessionen). Grov ordinal uppskattning för tillstånd utan godkänt tal: mellan vilka platser skulle de hamna om källornas minsta och största tal gällde? Ger ingen rang och jämförs inte med något utfall.
python3 -I tak_v1.py selftest | kor <kandidat dag_id> <doser_tak.csv> <tak.csv> <valjare_tolv_v1.py> <ut.json> <ut platser.csv.gz>
tak.csv: axel, state_id, lag, hog (effekt på BNP i procentenheter per enhet dos, med tecken), alder, kalla. Plats 1 = större än alla rangordnade tillstånds median. Fristående: numpy, pandas och motorns funktion steg."""
import sys, json, importlib.util
import numpy as np, pandas as pd


def platser(R, lag, hog):
    """R: dag x rangordnade tillstånd, effekt utan tecken (NaN utan rang). lag, hog: effektens gränser den dagen, med tecken. Ger bästa och sämsta plats. Rymmer spannet noll är sämsta platsen efter alla rangordnade."""
    st, li = np.maximum(np.abs(lag), np.abs(hog)), np.where(lag * hog <= 0, 0., np.minimum(np.abs(lag), np.abs(hog))); A = np.nan_to_num(R); return 1 + (A > st[:, None]).sum(1), 1 + (A > li[:, None]).sum(1)


def tak(R, dos, T, direkt=None):
    """dos: axel -> dos per dag. Flera mått på samma tillstånd: spannet täcker alla. direkt: tillstånd -> (lag, hog) per dag, för kandidater som föll i provet. Ger en rad per dag och tillstånd som är mätt, och en sammanfattning."""
    n = len(R); led = np.nan_to_num(R).max(1, initial=0.); U, rad, alla = {}, [], np.zeros(n, bool)
    for s, g in [*T.groupby('state_id', sort=False), *((s, None) for s in direkt or {})]:
        lo, hi, m = np.zeros(n), np.zeros(n), np.zeros(n, bool)
        if g is None: lo, hi = (np.asarray(x, float) for x in direkt[s]); m = ~np.isnan(lo) & ~np.isnan(hi); lo, hi = np.where(m, lo, 0.), np.where(m, hi, 0.)
        for r in [] if g is None else g.itertuples(index=False): d = np.asarray(dos[r.axel], float); m |= ~np.isnan(d); d = np.nan_to_num(d); a, b = r.lag * d, r.hog * d; forsta = (lo == 0) & (hi == 0); lo, hi = np.where(forsta, a, np.where(d > 0, np.minimum(lo, a), lo)), np.where(forsta, b, np.where(d > 0, np.maximum(hi, b), hi))
        b, w = platser(R, lo, hi); slar = m & (np.maximum(np.abs(lo), np.abs(hi)) > 0); over = slar & (b == 1); alla |= over; rad.append(pd.DataFrame(dict(dag=np.arange(n)[m], state_id=s, lag_pp=lo[m].round(4), hog_pp=hi[m].round(4), basta_plats=np.where(slar, b, 0)[m], samsta_plats=np.where(slar, w, 0)[m])))
        U[s] = dict(sista_matt=bool(m[-1]), sista_lag=round(float(lo[-1]), 3), sista_hog=round(float(hi[-1]), 3), sista_basta=int(b[-1]) if slar[-1] else 0, sista_samsta=int(w[-1]) if slar[-1] else 0, dagar_matt=int(m.sum()), dagar_utslag=int(slar.sum()), dagar_kan_vara_etta=int(over.sum()), storsta_tak=round(float(np.maximum(np.abs(lo), np.abs(hi)).max()), 3))
    return U, dict(dagar=n, dagar_nagon_kan_vara_etta=int(alla.sum()), andel=round(float(alla.mean()), 4), sista_dagens_ledare=round(float(led[-1]), 3), sista_dagen_kan_andras=bool(alla[-1])), pd.concat(rad, ignore_index=True)


def selftest():
    n = np.nan; T = pd.DataFrame([dict(axel='X', state_id='S', lag=-.5, hog=.2), dict(axel='Y', state_id='S', lag=0., hog=.1), dict(axel='Z', state_id='R', lag=-.2, hog=-.1)]); R = np.array([[.3, .1, n], [.3, n, n], [n, n, n], [.3, .15, .05]])
    U, A, P = tak(R, dict(X=[1., n, 1., 2.], Y=[0., 9., 0., 0.], Z=[0., 1., n, 1.]), T); p = P.set_index(['dag', 'state_id'])
    ok = [('taket är dosen gånger största talet', U['S']['storsta_tak'] == 1.), ('gränserna behåller tecknen', (U['S']['sista_lag'], U['S']['sista_hog']) == (-1., .4)), ('spann över noll: från ettan till sist', tuple(p.loc[(3, 'S'), ['basta_plats', 'samsta_plats']]) == (1, 4)), ('spann på en sida: båda platserna räknas', tuple(p.loc[(3, 'R'), ['basta_plats', 'samsta_plats']]) == (2, 3))]
    ok += [('noll dos ger ingen plats', p.loc[(0, 'R'), 'basta_plats'] == 0 and p.loc[(0, 'R'), 'lag_pp'] == 0), ('saknad dos ger ingen rad', (2, 'R') not in p.index and U['R']['dagar_matt'] == 3), ('dagar som kan vara etta', U['S']['dagar_kan_vara_etta'] == 4 and U['R']['dagar_kan_vara_etta'] == 0 and A['dagar_nagon_kan_vara_etta'] == 4), ('två mått på samma tillstånd: spannet täcker båda', tuple(tak(R[:1], dict(X=[1.], Y=[9.], Z=[0.]), T)[2].iloc[0][['lag_pp', 'hog_pp']]) == (-.5, .9))]
    ok += [('kandidat som föll i provet: spannet tas som det är, och saknad dag ger ingen rad', (lambda z: tuple(z[2][z[2].state_id == 'K'].iloc[-1][['dag', 'lag_pp', 'hog_pp', 'basta_plats', 'samsta_plats']]) == (3, -.4, -.1, 1, 3) and z[0]['K']['dagar_matt'] == 3)(tak(R, dict(X=[1., n, 1., 2.], Y=[0., 9., 0., 0.], Z=[0., 1., n, 1.]), T, dict(K=([-.4, n, 0., -.4], [-.1, n, 0., -.1])))))]
    for a, b in ok: print('OK ' if b else 'FEL', a)
    print(sum(bool(b) for _, b in ok), 'av', len(ok)); return all(bool(b) for _, b in ok)


if __name__ == '__main__':
    if sys.argv[1] == 'selftest': sys.exit(0 if selftest() else 1)
    fil, fd, ft, fv, ut, utp = sys.argv[2:8]; sp = importlib.util.spec_from_file_location('motor', fv); V = importlib.util.module_from_spec(sp); sp.loader.exec_module(V)
    D = pd.read_csv(fil, usecols=['date', 'state_id', 'abs_assoc_pp', 'rank_among_rated', 'candidate_low_pp', 'candidate_high_pp'], low_memory=False); T = pd.read_csv(ft); W = D.assign(v=D.abs_assoc_pp.where(D.rank_among_rated.notna())).pivot(index='date', columns='state_id', values='v'); assert W[sorted(set(T.state_id))].isna().all().all(), 'ett tillstånd med tak har redan rang'
    q = pd.DatetimeIndex(W.index); X = pd.read_csv(fd, parse_dates=['fran', 'period_slut']); kand = {s: tuple(g.sort_values('date')[c].values for c in ('candidate_low_pp', 'candidate_high_pp')) for s, g in D[~D.state_id.isin(T.state_id)].groupby('state_id') if g.rank_among_rated.isna().all() and g.candidate_low_pp.notna().any()}
    U, A, P = tak(W.values.astype(float), {r.axel: V.steg(X[X.axel == r.axel], q, int(r.alder))[0] for r in T.itertuples(index=False)}, T, kand); P.insert(0, 'date', W.index.values[P.pop('dag').values])
    json.dump(dict(per_tillstand=U, samlat=A), open(ut, 'w'), ensure_ascii=False, indent=1); P.to_csv(utp, index=False, compression=dict(method='gzip', mtime=0, compresslevel=9)); [print(k, v) for k, v in U.items()]; print('samlat', A)
