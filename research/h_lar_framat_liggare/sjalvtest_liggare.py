"""Självprov för liggaren på påhittade månadspaket där svaret är känt.
python3 -I sjalvtest_liggare.py <pylib> <h_lar_1> <h_lar_framat_1> <arbetsmapp>"""
import os, sys, json, hashlib, io, subprocess, tarfile, shutil; PY, K1, KF, UT = [os.path.abspath(x) for x in sys.argv[1:5]]; HAR = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [K1, PY]
import numpy as np, pandas as pd; fel = 0
def kolla(namn, ok, mer=''):
    global fel; fel += not ok; print('OK ' if ok else 'FEL', namn, mer, flush=True)
def varld(slut='2028-12-31'):
    """Slutfilen: motorn är bra, den frysta och log-HAR sämre, utmanaren lite bättre än motorn."""
    dag = pd.bdate_range('2027-01-01', slut); g = np.random.default_rng(3); R = []
    for s in ('_GSPC', '_N225', '_GDAXI', '_HSI'):
        z = np.cumsum(g.normal(0, .1, len(dag))); z -= pd.Series(z).ewm(halflife=60).mean().values; f = np.exp(z); br = lambda sd: f * np.exp(g.normal(0, sd, len(dag))); p = np.clip(.04 * f ** 2, .001, .6)
        t = pd.DataFrame({'s': s, 'datum': dag, 'typ': 'H', 'V': 1e-4, 'nara': True, 'fall21': (g.uniform(size=len(dag)) < p).astype(float), 'p21': p, 'p21utm': p, 'bas21': .04})
        for h in (1, 5, 21):
            t['Y%d' % h] = np.clip(f * g.gamma(4, .25, len(dag)), 1e-2, 100)
            for k, sd in (('motor', .2), ('fryst', .5), ('utm', .05), ('logHAR', .5)): t[k + str(h)] = br(sd)
        R.append(t)
    return pd.concat(R, ignore_index=True)
def bygg(S, brus, utan=(), andrad=(), skala=1.0, trasig=(), utan_kvitto=(), drive=None):
    """Ett paket per månad den 3:e, med de kolumner som manad.sh sparar. Facit saknas för fönster som inte är slut. drive: (skapad, ändrad) per månad, annars klockan 07.45."""
    M = UT + '/paket'; shutil.rmtree(M, ignore_errors=True); os.makedirs(M); g = np.random.default_rng(5); spar = {}; D = []
    for k in [pd.Timestamp(a, m, 3) for a in (2027, 2028, 2029) for m in range(1, 13) if (2027, 1) < (a, m) <= (2029, 2)]:
        n = k.strftime('%Y-%m')
        if n in utan: continue
        q = S[S.datum < k].copy(); rest = np.array([np.busday_count(d, k.date()) for d in q.datum.dt.date]) - 1          # handelsdagar som hunnit gå efter signaldagen
        for h in (1, 5, 21): q.loc[rest < h, 'Y%d' % h] = np.nan
        q.loc[rest < 21, 'fall21'] = np.nan; gc = [c for c in q if c.startswith(('motor', 'fryst', 'utm', 'logHAR')) or c in ('p21', 'p21utm')]; q[gc] = q[gc].values * np.exp(g.normal(0, brus, (len(q), len(gc)))) if brus else q[gc].values
        q['V'] = q.V * skala; q[[c for c in gc if c not in ('p21', 'p21utm')] + ['Y1', 'Y5', 'Y21']] /= skala; spar[n] = q; b = io.BytesIO(); fil = '%s/%s_0736_UTC_CLAUDE-CODE_h_lar_framat_1_manad.tar.gz' % (M, k.strftime('%Y%m%d'))
        with tarfile.open(fil, 'w:gz') as t:
            for namn, d in (('ut/poang.json', json.dumps({'korning': k.strftime('%Y-%m-%d 07:36 UTC'), 'saknas': []}).encode()), ('ut/gissningar.csv.gz', None)):
                if d is None: q.to_csv(b, index=False, compression='gzip'); d = b.getvalue()
                i = tarfile.TarInfo(namn); i.size = len(d); t.addfile(i, io.BytesIO(d))
        if n in trasig: open(fil, 'wb').write(b'inte ett paket')
        kl = (drive or {}).get(n, ('07:45', '07:45')); D.append(dict(fil=os.path.basename(fil), drive_id='x', skapad=k.strftime('%Y-%m-%dT') + kl[0] + ':00.5Z', andrad=k.strftime('%Y-%m-%dT') + kl[1] + ':00Z', byte=os.path.getsize(fil)))
        h = hashlib.sha256(open(fil, 'rb').read()).hexdigest()
        if n not in utan_kvitto: json.dump({'paket': {os.path.basename(fil): {'sha256': h if n not in andrad else '0' * 64}}}, open(fil.replace('_manad.tar.gz', '_kvitto.json'), 'w'))
    if drive is not None: pd.DataFrame(D).to_csv(M + '/drive.csv', index=False)
    return spar
def kor(S, ar='2028'):
    shutil.rmtree(UT + '/ut', ignore_errors=True); S.to_csv(UT + '/slut.csv.gz', index=False); r = subprocess.run([sys.executable, '-I', '-W', 'ignore', HAR + '/forst_sparade.py', UT + '/paket', UT + '/slut.csv.gz', PY, K1, KF, UT + '/ut', ar], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-1500:]; return json.load(open(UT + '/ut/liggare.json')), pd.read_csv(UT + '/ut/liggare.csv.gz', parse_dates=['datum']) if os.path.exists(UT + '/ut/liggare.csv.gz') else None
os.makedirs(UT, exist_ok=True); S = varld()
bygg(S, 0); u, L = kor(S); kolla('utan skillnader: samma domar och ingen rörelse', u['samma_domar'] and all(v['mest'] == 0 for v in u['flyttat_sig'].values()), {k: v['DOM'] for k, v in u['dom, först sparade']['huvud'].items()}); kolla('inga luckor', u['manader_utan_anvandbart_paket'] == [] and u['rader_som_aldrig_sparades'] == 0, 'rader %d' % u['rader_i_slutfilen'])
a = u['dom, slutfilen']; b = u['dom, först sparade']; kolla('exakt samma tal i båda', all(abs(a['huvud'][k][z] - b['huvud'][k][z]) < 1e-9 for k in a['huvud'] for z in ('effekt', 'lo', 'hi', 'p')))
x = L.set_index(['s', 'datum']); kl = lambda s, d: tuple(x.loc[(s, pd.Timestamp(d)), 'klass%d' % h] for h in (1, 5, 21))
kolla('dagen före körningen, USA: före facit', kl('_GSPC', '2027-02-02') == ('före',) * 3, kl('_GSPC', '2027-02-02')); kolla('dagen före körningen, Japan: börsen hade redan öppnat', kl('_N225', '2027-02-02') == ('pågående',) * 3, kl('_N225', '2027-02-02')); kolla('en vecka före körningen', kl('_GSPC', '2027-01-25') == ('efter', 'efter', 'pågående'), kl('_GSPC', '2027-01-25')); kolla('Europa öppnar efter körningen', kl('_GDAXI', '2027-02-02') == ('före',) * 3)
kolla('fredag före en körning på en lördag: före facit även i Asien', kl('_N225', '2027-04-02') == ('före',) * 3, '3 april 2027 är en lördag')
sp = bygg(S, .1, utan=('2027-08',), andrad=('2028-03',), skala=1.3); u, L = kor(S); x = L.set_index(['s', 'datum']); kolla('missad månad och ändrat paket syns som luckor', u['manader_utan_anvandbart_paket'] == ['2027-08', '2028-03'], u['oanvandbara_paket']); kolla('ändrat paket används inte', list(u['oanvandbara_paket'].values()) == ['stämmer inte med kvittot'] and not x.fil.str.startswith('20280303').any()); kolla('utan Drives klocka är ingen gissning belagd', not L.belagd.any() and all(v['gissningar'] == 0 for k, v in u['klasser'].items() if 'belagd' in k))
f = lambda n, s, d, c: float(sp[n].set_index(['s', 'datum']).loc[(s, pd.Timestamp(d)), c]); kolla('den först sparade gissningen gäller', all(abs(x.loc[(s, pd.Timestamp(d)), c] - f(n, s, d, c)) < 1e-9 for n, s, d, c in (('2027-02', '_GSPC', '2027-01-15', 'motor5'), ('2027-09', '_HSI', '2027-07-15', 'p21'), ('2028-04', '_N225', '2028-02-15', 'utm21'), ('2028-06', '_GDAXI', '2028-05-15', 'motor1'))))
kolla('rörelsen mäts rätt trots annan skala', abs(u['flyttat_sig']['motor5']['medel'] - 100 * .1 / 2 * np.sqrt(2 / np.pi)) < .3, u['flyttat_sig']['motor5']); kolla('klasserna täcker allt', all(sum(u['klasser']['%d dagar, %s' % (h, k)]['gissningar'] for k in ('före', 'pågående', 'efter')) == len(S) for h in (1, 5, 21)), {k: v['gissningar'] for k, v in u['klasser'].items()})
bygg(S, 0, trasig=('2027-04', '2028-05'), andrad=('2028-05',), utan_kvitto=('2027-09',), drive={'2027-02': ('07:45', '07:45'), '2027-03': ('22:00', '22:00'), '2027-06': ('07:45', '22:00')}); u, L = kor(S); x = L.set_index(['s', 'datum']); bel = lambda d: (x.loc[('_GSPC', pd.Timestamp(d)), 'klass1'], bool(x.loc[('_GSPC', pd.Timestamp(d)), 'belagd']))
kolla('trasigt paket stoppar inte körningen', u['oanvandbara_paket'] == {'20270403_0736_UTC_CLAUDE-CODE_h_lar_framat_1_manad.tar.gz': 'går inte att läsa (ReadError)', '20280503_0736_UTC_CLAUDE-CODE_h_lar_framat_1_manad.tar.gz': 'stämmer inte med kvittot'} and u['samma_domar'] is True); kolla('nästa månads paket fyller luckan', x.loc[('_GSPC', pd.Timestamp('2027-03-15')), 'fil'].startswith('20270503'))
kolla('sparad i Drive före öppningen: belagd', bel('2027-02-02') == ('före', True)); kolla('sparad i Drive efter öppningen: före, men inte belagd', bel('2027-03-02') == ('före', False)); kolla('ändrad i Drive efter öppningen: inte belagd', bel('2027-06-02') == ('före', False)); kolla('utan kvitto: används men är inte belagd', bel('2027-09-02') == ('före', False))
kolla('antalet belagda är en del av före', all(u['klasser']['%d dagar, före och belagd' % h]['gissningar'] == int((L.belagd & (L['klass%d' % h] == 'före')).sum()) < u['klasser']['%d dagar, före' % h]['gissningar'] for h in (1, 5, 21)), (u['klasser']['1 dagar, före och belagd']['gissningar'], u['klasser']['1 dagar, före']['gissningar']))
alla = ['%d-%02d' % (a, m) for a in (2027, 2028, 2029) for m in range(1, 13)]; bygg(S, 0, andrad=alla); u, L = kor(S); kolla('inget paket går att använda: ej bedömbar, låsta domen räknas ändå', u['samma_domar'].startswith('EJ BEDÖMBAR') and L is None and u['rader_som_aldrig_sparades'] == len(S) and u['dom, slutfilen']['huvud']['F1']['DOM'] == 'STÖD', '%d oanvändbara' % len(u['oanvandbara_paket'])); bygg(S, 0, trasig=alla); u, L = kor(S); kolla('alla paket trasiga: ej bedömbar', u['samma_domar'].startswith('EJ BEDÖMBAR') and set(u['oanvandbara_paket'].values()) == {'går inte att läsa (ReadError)'})
S2 = varld('2027-12-31'); bygg(S2, 0); u, _ = kor(S2, '2027'); kolla('2027 prövas bara utmanaren', 'huvud' not in u['dom, först sparade'] and u['samma_domar'], 'tar över: %s' % u['dom, först sparade']['utmanaren']['gissningar']['TAR_OVER'])
print('KLART fel:', fel); sys.exit(1 if fel else 0)
