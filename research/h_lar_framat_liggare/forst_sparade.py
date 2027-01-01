"""Liggaren för H-LAR-FRAMAT-1, version 1.1: jämför de först sparade gissningarna med slutfilen. Ändrar inte den låsta domen.
python3 -I forst_sparade.py <mapp med alla månadspaket och kvitton> <slutlig gissningar.csv.gz> <pylib> <h_lar_1> <h_lar_framat_1> <utmapp> <sista året 2027 eller 2028>
I mappen ligger också drive.csv (fil,drive_id,skapad,andrad,byte), skriven från en ny listning av Drive-mappen. Den är den yttre klockan."""
import os, sys; MAPP, SLUTFIL, PY, K1, KF, UT, AR = [os.path.abspath(x) if i < 6 else x for i, x in enumerate(sys.argv[1:8])]; sys.path[:0] = [K1, PY]
import glob, hashlib, io, json, subprocess, tarfile, zoneinfo, numpy as np, pandas as pd, lar, doma
os.makedirs(UT, exist_ok=True); GISS = ['p21', 'p21utm', 'bas21'] + [g + str(h) for g in ('motor', 'fryst', 'utm', 'logHAR') for h in lar.H]; FORST = ['typ', 'V', 'nara'] + GISS
OPPNAR = {'America/New_York 09:30': '_GSPC _NDX _IXIC _DJI _RUT', 'America/Toronto 09:30': '_GSPTSE', 'America/Sao_Paulo 10:00': '_BVSP', 'America/Mexico_City 08:30': '_MXX', 'Europe/London 08:00': '_FTSE', 'Europe/Helsinki 10:00': '_OMXH25', 'Europe/Paris 09:00': '_GDAXI _FCHI _SSMI _AEX _IBEX _STOXX50E _BFX _ATX FTSEMIB.MI _OMX _OMXSPI _OMXC25',
          'Asia/Tokyo 09:00': '_N225', 'Asia/Hong_Kong 09:30': '_HSI', 'Asia/Seoul 09:00': '_KS11', 'Australia/Sydney 10:00': '_AXJO _AORD', 'Asia/Kolkata 09:15': '_BSESN _NSEI', 'Asia/Singapore 09:00': '_STI', 'Asia/Taipei 09:00': '_TWII', 'Asia/Shanghai 09:30': '000001.SS'}
OPPNAR = {s: k.split() for k, v in OPPNAR.items() for s in v.split()}

def nasta_oppning(s, d):
    """När nästa vardag öppnar. Är den en helgdag öppnar börsen senare än så: då räknas gissningen hellre som för sen än som för tidig."""
    z, kl = OPPNAR[s]; n = d + pd.offsets.BDay(1); return pd.Timestamp('%s %s' % (str(n)[:10], kl)).tz_localize(zoneinfo.ZoneInfo(z)).tz_convert('UTC')
def paket():
    """Alla månadspaket i tidsordning. Hashen prövas innan paketet läses. Ett paket som inte går att använda står kvar i listan med skälet."""
    R, bok, drive = [], {}, {}
    if os.path.exists(MAPP + '/drive.csv'):                         # yttre klockan: när filen senast ändrades enligt Drive
        D = pd.read_csv(MAPP + '/drive.csv'); D['klocka'] = D[['skapad', 'andrad']].apply(lambda k: pd.to_datetime(k, utc=True, format='ISO8601')).max(axis=1); drive = D.groupby(['fil', 'byte']).klocka.min().to_dict()
    for q in sorted(glob.glob(MAPP + '/*_kvitto.json')):
        try: bok |= {a.split('_UTC_')[0]: h['sha256'] for a, h in json.load(open(q, encoding='utf-8'))['paket'].items() if a.endswith('_manad.tar.gz')}
        except Exception as e: print('   kvittot går inte att läsa:', os.path.basename(q), type(e).__name__)
    for f in sorted(glob.glob(MAPP + '/*_h_lar_framat_1_*.tar.gz')):
        if f.endswith('_femminuter.tar.gz'): continue
        n = os.path.basename(f); b = open(f, 'rb').read(); h = bok.get(n.split('_UTC_')[0]); r = dict(fil=n, kvitto='saknas' if h is None else 'stämmer' if h == hashlib.sha256(b).hexdigest() else 'STÄMMER INTE', skal='', korning=None, drive=drive.get((n, len(b))), saknade=[], g=None); R.append(r)
        if r['kvitto'] == 'STÄMMER INTE': r['skal'] = 'stämmer inte med kvittot'; continue
        try: t = tarfile.open(fileobj=io.BytesIO(b)); p = json.load(t.extractfile('ut/poang.json')); g = pd.read_csv(io.BytesIO(t.extractfile('ut/gissningar.csv.gz').read()), compression='gzip', parse_dates=['datum']); r.update(korning=pd.Timestamp(p['korning'].replace(' UTC', ''), tz='UTC'), saknade=p['saknas'], g=g)
        except Exception as e: r['skal'] = 'går inte att läsa (%s)' % type(e).__name__
    return R
def liggare(R):
    """Först sparade gissningen per index och dag, med klass per horisont: före facit, medan facit pågick eller efter att facit fanns. Klassen bygger på motorns egen klocka.
    belagd: även Drives klocka ligger före nästa öppning, och paketet stämmer med sitt kvitto."""
    A = [r['g'].assign(korning=r['korning'], fil=r['fil'], yttre=r.get('drive') if r['kvitto'] == 'stämmer' else None) for r in R if r['kvitto'] != 'STÄMMER INTE' and r['g'] is not None and len(r['g'])]
    if not A: return pd.DataFrame()
    L = pd.concat(A).sort_values('korning', kind='stable').drop_duplicates(['s', 'datum']).reset_index(drop=True); opp = pd.Series([nasta_oppning(s, d) for s, d in zip(L.s, L.datum)]); sen = (L.korning >= opp).values
    L['belagd'] = ~sen & (pd.to_datetime(L.yttre, utc=True) < opp).values
    for h in lar.H: L['klass%d' % h] = np.where(~sen, 'före', np.where(L['Y%d' % h].isna(), 'pågående', 'efter'))
    return L
def doms(namn, fil):
    q = subprocess.run([sys.executable, '-I', '-W', 'ignore', KF + '/dom_framat.py', fil, PY, K1, UT + '/dom_tmp.json', AR], capture_output=True, text=True); print('== låsta domprogrammet på ' + namn); print(q.stdout.strip() or q.stderr.strip()[-600:]); return json.load(open(UT + '/dom_tmp.json')) if q.returncode == 0 else 'gick inte att köra: ' + q.stderr.strip()[-200:]
def spara(ut): json.dump(ut, open(UT + '/liggare.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str); print('== övrigt'); print(json.dumps({k: x for k, x in ut.items() if not k.startswith('dom,') and k != 'paket'}, ensure_ascii=False, indent=1, default=str))
if __name__ == '__main__':
    R = paket(); print('%d paket' % len(R)); [print('  ', r['fil'], '| kvitto', r['kvitto'], '|', r['skal'] or 'rader %d' % len(r['g']), '| saknade serier', len(r['saknade']), '| Drive', r['drive'] or 'okänt') for r in R]
    S = pd.read_csv(SLUTFIL, parse_dates=['datum']); S = S[S.datum <= AR + '-12-31']; L = liggare(R); man = {r['korning'].strftime('%Y-%m') for r in R if not r['skal']}; vantat = pd.period_range('2027-02', '%d-01' % (int(AR) + 1), freq='M').strftime('%Y-%m')
    ut = {'paket': [{k: str(x) for k, x in r.items() if k != 'g'} | {'rader': 0 if r['g'] is None else len(r['g'])} for r in R], 'oanvandbara_paket': {r['fil']: r['skal'] for r in R if r['skal']}, 'manader_utan_anvandbart_paket': [x for x in vantat if x not in man], 'rader_i_slutfilen': len(S), 'dom, slutfilen': doms('slutfilen', SLUTFIL)}
    m = S.merge(L[['s', 'datum', 'korning', 'fil', 'belagd'] + ['klass%d' % h for h in lar.H] + FORST], on=['s', 'datum'], how='left', suffixes=('', '_f')) if len(L) else S.assign(korning=pd.NaT); har = m.korning.notna().values; ut['rader_som_aldrig_sparades'] = int((~har).sum())
    if not har.any(): ut['dom, först sparade'] = ut['samma_domar'] = 'EJ BEDÖMBAR: inga sparade gissningar gick att använda'; print(ut['samma_domar']); spara(ut); sys.exit(0)
    v = m[har].reset_index(drop=True); alder = (v.korning.dt.tz_localize(None) - v.datum).dt.days; ut['dagar_fran_signal_till_sparad'] = {'median': float(alder.median()), 'mest': int(alder.max())}
    F = v[['s', 'datum', 'fall21']].copy()                          # samma facit som slutdomen, först sparade gissningar
    for c in FORST: F[c] = v[c + '_f']
    for h in lar.H: F['Y%d' % h] = v['Y%d' % h] * v.V / v.V_f
    F.to_csv(UT + '/forst_sparade.csv.gz', index=False); L.to_csv(UT + '/liggare.csv.gz', index=False)
    ut['dom, först sparade'] = doms('först sparade', UT + '/forst_sparade.csv.gz')
    a, b = ut['dom, slutfilen'], ut['dom, först sparade']
    ut['samma_domar'] = 'EJ BEDÖMBAR' if not (isinstance(a, dict) and isinstance(b, dict)) else all(a['huvud'][k]['DOM'] == b['huvud'][k]['DOM'] for k in a.get('huvud', {})) and a['utmanaren']['gissningar']['TAR_OVER'] == b['utmanaren']['gissningar']['TAR_OVER']
    ut['klasser'] = {}
    for h in lar.H:                                                 # effekt per klass och horisont, utan dom
        for k in ('före', 'före och belagd', 'pågående', 'efter'):
            i = (v['klass%d' % h] == k.split()[0]).values & (v.belagd.values.astype(bool) | ('belagd' not in k)) & np.isfinite(F['Y%d' % h].values); e = lambda x, y: float(1 - doma.qlike(F['Y%d' % h].values[i], F[x + str(h)].values[i]).mean() / doma.qlike(F['Y%d' % h].values[i], F[y + str(h)].values[i]).mean()) if i.sum() else None
            ut['klasser']['%d dagar, %s' % (h, k)] = {'gissningar': int(i.sum()), 'dagar': int(v.datum[i].nunique()), 'motor mot fryst': e('motor', 'fryst'), 'motor mot logHAR': e('motor', 'logHAR'), 'utmanaren mot motor': e('utm', 'motor')}
    dr = {}
    for c in GISS:                                                  # hur mycket gissningen har flyttat sig: procentenheter för sannolikheter, procent av rörelsen för övriga
        x, y = v[c + '_f'].values.astype(float), v[c].values.astype(float); d = 100 * np.abs(x - y) if c in ('p21', 'p21utm', 'bas21') else 100 * np.abs(np.sqrt(x * v.V_f.values / (y * v.V.values)) - 1); d = d[np.isfinite(d)]
        if len(d): dr[c] = {'medel': round(float(d.mean()), 3), '95 %': round(float(np.quantile(d, .95)), 3), 'mest': round(float(d.max()), 3)}
    ut['flyttat_sig'] = dr; spara(ut)
