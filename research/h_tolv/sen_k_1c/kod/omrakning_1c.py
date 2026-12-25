"""Fristående omräkning av H och J i H-TOLV-1c (CLAUDE-CODE, fenomensessionen, 2026-12-25). Utan pandas och utan kod ur motorn. Ersätter inte någon annans granskning.
Varje dag: senast kända dos per axel, avdraget och det som blir kvar. J = max(0; 0,041 x dos - C - K). H = max(0; tal x dos - C - K - J). C = 1,7 x dos, K = 0,153 x dos. Okänt C eller K ger inget avdrag.
Platserna räknas mot V063:s egna effekter för de tretton. Varianter utan dom: H:s och K:s lägsta och högsta tal, K:s tal utan åren 2008-2014, och ett avdrag som är det största av C och K i stället för summan (V063:s not säger att K och C inte får summeras).
python3 -I omrakning_1c.py selftest | kor <doser.csv v1.5> <doser_nya.csv> <V063-panel.csv.gz> <1c-serie.csv.gz> <ut.json>"""
import sys, csv, gzip, json, bisect, datetime as D
TAL = {'C': (1.7, 62), 'K': (.153, 184), 'J': (.041, 45), 'H': (.72, 45)}                             # effekt per enhet, högsta ålder i dagar
VAR = {'h_lagst': (.23, sum, None), 'h_mitt': (.72, sum, None), 'h_hogst': (1.47, sum, None), 'h_mitt_k_lagst': (.72, sum, .076), 'h_mitt_k_hogst': (.72, sum, .191), 'h_mitt_k_utan_2008_14': (.72, sum, .065), 'h_mitt_storsta_av_c_och_k': (.72, max, None)}
dag = D.date.fromisoformat; tal = lambda s: float(s) if s not in ('', 'nan', 'NaN') else None


def las_doser(rader):
    """axel -> sorterade (känd från, dos). Samma dag två gånger: den sista raden gäller."""
    U = {}
    for i, r in enumerate(rader):
        if r['axel'] in TAL: U.setdefault(r['axel'], []).append((dag(r['fran']), i, tal(r['dos'])))
    return {a: ([f for f, _, _ in sorted(v, key=lambda x: x[:2])], [d for _, _, d in sorted(v, key=lambda x: x[:2])]) for a, v in U.items()}


def nu(U, a, d):
    if a not in U: return None
    i = bisect.bisect_right(U[a][0], d) - 1
    return None if i < 0 or (d - U[a][0][i]).days > TAL[a][1] else U[a][1][i]


def netto(U, d, htal=.72, ihop=sum, ktal=None):
    """(J:s dos, J, avdrag J, H:s dos, H, avdrag H) i procentenheter utan tecken. None = okänd dos."""
    ck = ihop([TAL['C'][0] * (nu(U, 'C', d) or 0.), (ktal or TAL['K'][0]) * (nu(U, 'K', d) or 0.)]); j, h = nu(U, 'J', d), nu(U, 'H', d)
    nj = None if j is None else max(0., TAL['J'][0] * j - ck); ah = ck + (nj or 0.); return j, nj, ck, h, None if h is None else max(0., htal * h - ah), ah


def plats(e, andra): return None if not e or round(e, 4) == 0 else 1 + sum(x > round(e, 4) for x in andra)


def kor(fd, fn, fv, fc, ut):
    las = lambda f: csv.DictReader(gzip.open(f, 'rt', encoding='utf-8') if f.endswith('.gz') else open(f, encoding='utf-8')); gamla = [r for r in las(fd) if r['axel'] in ('C', 'K')]; U = las_doser(gamla + [r for r in las(fn) if r['axel'] in ('J', 'H')]); T, S = {}, {}
    for r in las(fv):
        if r['economic_rank']: T.setdefault(r['date'], {})[r['state_id']] = abs(float(r['impact_pp']))
    for r in las(fc):
        if r['state_id'] in ('H', 'J'): S[r['date'], r['state_id']] = r
    alla = sorted({d for d, _ in S}); fel = dict(dos=0, effekt=0, avdrag=0, status=0, plats=0); lika = brus = 0; okant = dict(C=0, K=0); storst = 0.; V = {v: dict(H=dict(dagar_med_rang=0, dagar_etta=0, dagar_topp2=0, storsta=0.), J=dict(dagar_med_rang=0, dagar_etta=0, dagar_topp2=0, storsta=0.)) for v in VAR}; kavdrag = dict(H=0, J=0, H_med_rang=0)
    for t in alla:
        d = dag(t); j, nj, aj, h, nh, ah = netto(U, d); t13 = T.get(t, {}); andra = list(t13.values())
        for s, dos, e, a, ovr in (('J', j, nj, aj, andra + ([round(nh, 4)] if nh else [])), ('H', h, nh, ah, andra + ([round(nj, 4)] if nj else []))):
            r = S[t, s]; m = lambda x: abs(float(r[x])) if r[x] else None; vantat = 'UNKNOWN' if dos is None else 'RATED' if e > 0 else 'CONDITIONAL_ZERO' if dos > 0 else 'INACTIVE_BASELINE'; nara = {r['status'], vantat} == {'RATED', 'CONDITIONAL_ZERO'} and round(e, 4) == 0 and not float(r['assoc_12m_pp']); brus += r['status'] != vantat and nara; fel['status'] += r['status'] != vantat and not nara
            if dos is None: fel['effekt'] += m('assoc_12m_pp') is not None; continue
            fel['dos'] += abs(m('dose') - dos) > 6e-5; x = abs(m('assoc_12m_pp') - e); storst = max(storst, x); fel['effekt'] += x > 6e-5; fel['avdrag'] += abs(m('channel_deduction_pp') - a) > 6e-5; p = plats(e, ovr)
            if p: q = round(e, 4); lika += q in ovr; fel['plats'] += not (r['rank_abs_effect'] and p <= int(float(r['rank_abs_effect'])) <= p + ovr.count(q))
        k = TAL['K'][0] * (nu(U, 'K', d) or 0.); kavdrag['H'] += bool(h and k); kavdrag['J'] += bool(j and k); kavdrag['H_med_rang'] += bool(nh and k)
        for a in ('C', 'K'): okant[a] += bool((j or h) and nu(U, a, d) is None)
        for v, (b, f, kt) in VAR.items():
            _, vj, _, _, vh, _ = netto(U, d, b, f, kt); x13 = [round((kt or TAL['K'][0]) * (nu(U, 'K', d) or 0.), 4) if s == 'K' else x for s, x in t13.items()]
            for s, e, o in (('H', vh, vj), ('J', vj, vh)): p = plats(e, x13 + ([round(o, 4)] if o else [])); w = V[v][s]; w['dagar_med_rang'] += bool(p); w['dagar_etta'] += p == 1; w['dagar_topp2'] += bool(p and p <= 2); w['storsta'] = max(w['storsta'], e or 0.)
    sent = sum(U[a][0][bisect.bisect_right(U[a][0], dag(t)) - 1] > dag(t) for a in TAL for t in alla if bisect.bisect_right(U[a][0], dag(t)))
    R = dict(dagar=len(alla), avvikelser=fel, storsta_skillnad=round(storst, 7), dagar_med_lika_tal=lika, celler_med_avrundningsbrus=brus, dagar_med_okant_avdrag=okant, varden_fore_sin_klocka=sent, varianter_utan_agarregeln={v: {s: {**x, 'storsta': round(-x['storsta'], 4)} for s, x in w.items()} for v, w in V.items()}, dagar_med_K_avdrag=kavdrag); json.dump(R, open(ut, 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False)); return not any(fel.values()) and not sent


def selftest():
    r = lambda a, f, d: dict(axel=a, fran=f, dos=d); U = las_doser([r('C', '2001-01-01', '0.1'), r('K', '2001-01-01', '2'), r('J', '2001-01-01', '20'), r('H', '2001-01-01', '3'), r('H', '2001-02-01', 'nan'), r('K', '2001-02-10', '0'), r('K', '2001-02-10', '1')]); d = dag('2001-01-10'); j, nj, aj, h, nh, ah = netto(U, d); a = lambda x, y: abs(x - y) < 1e-9
    ok = [('avdraget är C plus K', a(aj, .17 + .306)), ('J får det som blir kvar', a(nj, .82 - .476)), ('H drar även av J', a(nh, 2.16 - .82)), ('störst i stället för summa', a(netto(U, d, .72, max)[1], .82 - .306)), ('K:s tal kan bytas', a(netto(U, d, .72, sum, .076)[1], .82 - .17 - .152)), ('okänd dos är okänd, inte noll', netto(U, dag('2001-02-05'))[4] is None), ('för gammalt värde räknas inte', nu(U, 'C', dag('2001-03-05')) is None and nu(U, 'C', dag('2001-03-04')) == .1), ('inget värde före sin klocka', nu(U, 'C', dag('2000-12-31')) is None), ('samma dag två gånger: sista raden', nu(U, 'K', dag('2001-02-10')) == 1.), ('plats', plats(.5, [.6, .5, .4]) == 2 and plats(.00001, [1.]) is None and plats(None, []) is None)]
    for n, v in ok: print('OK ' if v else 'FEL', n)
    print(sum(bool(v) for _, v in ok), 'av', len(ok)); return all(bool(v) for _, v in ok)


if __name__ == '__main__':
    sys.exit(0 if (selftest() if sys.argv[1] == 'selftest' else kor(*sys.argv[2:7])) else 1)
