"""H-TOLV-1, fogning v1 (CLAUDE-CODE, fenomensessionen). Gör motorns nya_axlar.csv och doser_nya.csv och provets fenomen.csv ur källagenternas filer och tabellen axlar.json.
Varje tal i axlar.json måste antingen vara exakt detsamma som i källagentens effektfil eller ha en motivering i fältet rattat. Annars stannar skriptet. Inga tal räknas fram här, och inget jämförs med något utfall.
python3 -I foga_v1.py <axlar.json> <katalog med källagenternas mappar> <katalog för in-filerna> <katalog för provserierna>"""
import sys, json, hashlib, shutil, os
import numpy as np, pandas as pd

STATUS = {'REVISED_EXPOST_PUBLICATION_LAG', 'MARKET_AND_CPI_UNREVISED', 'RECONSTRUCTED_EXPOST', 'AS_PUBLISHED_THAT_DAY', 'MARKET_UNREVISED'}
KLOCKOR = {'publicerad', 'rekonstruerad', 'som_publicerad'}
FALT = ('median', 'p10', 'p90', 'tecken', 'etikett', 'hogsta_alder_dagar', 'datastatus')
KOL = ('axel', 'state_id', 'tecken', 'median', 'p10', 'p90', 'hogsta_alder_dagar', 'enhet', 'matomrade', 'datastatus', 'etikett', 'avdrag', 'orsak', 'orsak_tom', 'villkorad', 'noll_galler')


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def las_effekt(p):
    j = json.load(open(p)); return {x['axel']: x for x in (j if isinstance(j, list) else [j])}


def foga(T, kat, ut, prov):
    N, D, F, S = [], [], [], {}
    for r in T:
        p = f"{kat}/{r['mapp']}/{r['effektfil']}"; k = las_effekt(p)[r['axel']]; S[f"{r['mapp']}/{r['effektfil']}"] = sha(p); ratt = r.get('rattat', {})
        for f in FALT:
            if r[f] != k[f]: assert ratt.get(f), f"{r['axel']}: {f} är {r[f]} men källagentens fil säger {k[f]}, och ingen motivering finns"
            else: assert f not in ratt, f"{r['axel']}: {f} är motiverat som rättat men oförändrat"
        har = r['median'] is not None; assert har == (r['etikett'] != 'SAKNAS') and (not har or (r['p10'] <= r['median'] <= r['p90'] and r['median'] > 0)) and (har or r['orsak']), r['axel']; assert r['datastatus'] in STATUS, r['datastatus']
        for a in [x for x in r['avdrag'].split(';') if x]: assert '*' not in a or a.count('*') == 1, a
        r = {'villkorad': 0, 'noll_galler': 0, 'orsak_tom': '', **r}; assert (har and r['orsak']) if r['villkorad'] else (not r['orsak'] or not har), f"{r['axel']}: en axel som bara är kandidat ska ha tal och orsak, en rangordnad ingen orsak"; assert not r['noll_galler'] or r['villkorad'] or not har, f"{r['axel']}: noll_galler hör till axlar utan godkänt tal"
        N.append({f: r[f] for f in KOL})
        d_ = r['dosfil'] if '/' in r['dosfil'] else f"{r['mapp']}/{r['dosfil']}"; assert '/' not in r['dosfil'] or ratt.get('dosfil'), f"{r['axel']}: annan dosfil än källagentens utan motivering"; p = f'{kat}/{d_}'; S[d_] = sha(p); d = pd.read_csv(p); d = d[d.axel == r['axel']][['axel', 'fran', 'dos', 'period_slut', 'klocka']]
        assert len(d) and d.fran.is_monotonic_increasing and not d.fran.duplicated().any() and set(d.klocka) <= KLOCKOR and (d.dos.dropna() >= 0).all(), r['axel']
        g = (pd.to_datetime(d.fran) - pd.to_datetime(d.period_slut)).dt.days; assert (g[d.dos.notna()] >= (0 if r.get('dagshandelse') else 1)).all(), f"{r['axel']}: värdet gäller före eller samma dag som mätperioden slutar"
        assert not r['orsak_tom'] or (har and d.dos.isna().any()), f"{r['axel']}: orsak_tom utan tomma dagar"; D.append(d)
        if har:
            f = r['fenomen']; F.append({'axel': r['axel'], **{x: f.get(x, '') for x in ('fil', 'tecken', 'frekvens', 'form', 'fran', 'till', 'beskrivning')}, 'flytta_manader': int(f.get('flytta_manader', 0))}); assert f['beskrivning']
            if f.get('fil'): p = f"{kat}/{r['mapp']}/{f['fil']}"; S[f"{r['mapp']}/{f['fil']}"] = sha(p); s = pd.read_csv(p); assert {'datum', 'varde'} <= set(s.columns) and f['tecken'] in (1, -1) and f['frekvens'] in 'DMQY' and f['form'] in ('niva', 'forandring'); shutil.copy(p, f"{prov}/{f['fil']}")
    N, D, F = pd.DataFrame(N), pd.concat(D, ignore_index=True), pd.DataFrame(F); assert not N.axel.duplicated().any()
    N.to_csv(f'{ut}/nya_axlar.csv', index=False); D.to_csv(f'{ut}/doser_nya.csv', index=False); F.to_csv(f'{prov}/fenomen.csv', index=False)
    for p in (f'{ut}/nya_axlar.csv', f'{ut}/doser_nya.csv', f'{prov}/fenomen.csv'): S['ut/' + os.path.basename(p)] = sha(p)
    return N, D, F, S


def selftest():
    import tempfile; ok = []
    with tempfile.TemporaryDirectory() as t:
        for k in ('m', 'ut', 'pr'): os.mkdir(f'{t}/{k}')
        e = dict(axel='X', tecken=-1, median=.5, p10=.1, p90=.9, etikett='GROV', hogsta_alder_dagar=45, datastatus='RECONSTRUCTED_EXPOST'); json.dump([e], open(f'{t}/m/e.json', 'w'))
        pd.DataFrame(dict(axel='X', fran=['2001-02-01', '2001-03-01'], dos=[1., 0.], period_slut=['2001-01-31', '2001-02-28'], klocka='publicerad')).to_csv(f'{t}/m/d.csv', index=False); pd.DataFrame(dict(datum=['2001-01-31'], varde=[1.])).to_csv(f'{t}/m/p.csv', index=False)
        bas = dict(e, state_id='H', mapp='m', effektfil='e.json', dosfil='d.csv', enhet='e', matomrade='USA', avdrag='C;J', orsak='', fenomen=dict(fil='p.csv', tecken=1, frekvens='M', form='niva', fran='2001-01', till='2001-12', beskrivning='b')); f = lambda **k: foga([{**bas, **k}], t, f'{t}/ut', f'{t}/pr')
        def stopp(**k):
            try: f(**k); return False
            except AssertionError: return True
        N, D, F, S = f(); ok += [('orört underlag går igenom', len(N) == 1 and len(D) == 2 and len(F) == 1 and F.fil[0] == 'p.csv' and len(S) == 6), ('ändrat tal utan motivering stoppar', stopp(median=.6)), ('ändrat tal med motivering går igenom', f(median=.6, rattat=dict(median='skäl'))[0]['median'][0] == .6), ('motivering utan ändring stoppar', stopp(rattat=dict(median='skäl')))]
        ok += [('borttaget tal kräver orsak', stopp(median=None, p10=None, p90=None, etikett='SAKNAS', rattat=dict(median='a', p10='a', p90='a', etikett='a')) and len(f(median=None, p10=None, p90=None, etikett='SAKNAS', orsak='X', rattat=dict(median='a', p10='a', p90='a', etikett='a'))[2]) == 0)]
        ok += [('bara kandidat kräver orsak', stopp(villkorad=1) and f(villkorad=1, orsak='TECKEN', noll_galler=1)[0].villkorad[0] == 1), ('rangordnad axel får ingen orsak och ingen särskild nolla', stopp(orsak='X') and stopp(noll_galler=1)), ('rättad dosfil kräver motivering', stopp(dosfil='ut/d2.csv') and (shutil.copy(f'{t}/m/d.csv', f'{t}/ut/d2.csv') and len(f(dosfil='ut/d2.csv', rattat=dict(dosfil='skäl'))[1]) == 2))]
        d = pd.read_csv(f'{t}/m/d.csv'); d.assign(period_slut=d.fran).to_csv(f'{t}/m/d.csv', index=False); ok += [('känt samma dag som perioden slutar stoppar', stopp()), ('utom för händelser samma dag', len(f(dagshandelse=True)[1]) == 2)]
    for n, v in ok: print('OK ' if v else 'FEL', n)
    print(sum(bool(v) for _, v in ok), 'av', len(ok)); return all(bool(v) for _, v in ok)


if __name__ == '__main__':
    if sys.argv[1] == 'selftest': sys.exit(0 if selftest() else 1)
    N, D, F, S = foga(json.load(open(sys.argv[1], encoding='utf-8')), *sys.argv[2:5]); print(N[['axel', 'state_id', 'tecken', 'median', 'p10', 'p90', 'etikett', 'avdrag', 'villkorad', 'noll_galler', 'orsak']].to_string()); print(F[['axel', 'fil', 'tecken', 'frekvens', 'form', 'fran', 'till']].to_string()); [print(v, k) for k, v in S.items()]
