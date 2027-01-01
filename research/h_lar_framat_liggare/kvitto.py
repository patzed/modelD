"""Liggaren för H-LAR-FRAMAT-1, version 1.1: körs direkt efter manad.sh. Packar råkurserna och skriver ett kvitto med tid och hashar.
python3 -I kvitto.py <arbetsmapp från manad.sh>
Ger <namn>_kurser.tar.xz (hela hämtningen från Yahoo, delas inte öppet), samma fil i två delar (.del1 och .del2) och <namn>_kvitto.json i arbetsmappen."""
import datetime as dt, glob, gzip, hashlib, io, json, os, subprocess, sys, tarfile
A = os.path.abspath(sys.argv[1]); HAR = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(HAR, '..', 'h_lar_framat_1'); sha = lambda b: hashlib.sha256(b).hexdigest(); las = lambda p: open(p, 'rb').read(); utc = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
M = glob.glob(A + '/*_h_lar_framat_1_manad.tar.gz'); assert len(M) == 1, 'arbetsmappen ska ha precis ett månadspaket, inte %d' % len(M); N = M[0][:-len('_manad.tar.gz')]
Y = sorted(glob.glob(A + '/data/yahoo/*.json')); serier = {}
with tarfile.open(N + '_kurser.tar.xz', 'w:xz') as t:              # samma innehåll ger samma hash: inga klockslag eller användarnamn i paketet
    for p in Y:
        b = las(p); i = tarfile.TarInfo('yahoo/' + os.path.basename(p)); i.size = len(b); t.addfile(i, io.BytesIO(b)); r = json.loads(b)['chart']['result'][0]['timestamp']; serier[os.path.basename(p)[:-5]] = {'dagar': len(r), 'sista': utc(r[-1])[:10], 'sha256': sha(b)}
b = las(N + '_kurser.tar.xz'); m = (len(b) + 1) // 2
for i, d in ((1, b[:m]), (2, b[m:])): open(N + '_kurser.tar.xz.del%d' % i, 'wb').write(d)          # kopplingen till Drive tar högst 7,5 MB per fil
p = json.load(open(A + '/ut/poang.json', encoding='utf-8')); g = gzip.decompress(las(A + '/ut/gissningar.csv.gz')).decode().splitlines(); dagar = sorted(x.split(',')[1][:10] for x in g[1:])
try: kod = subprocess.run(['git', '-C', HAR, 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()
except Exception: kod = None
ut = {'korning': p['korning'], 'kvittot_skrivet': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'), 'sista_dag': p['sista_dag'], 'hamtat': [utc(min(map(os.path.getmtime, Y))), utc(max(map(os.path.getmtime, Y)))], 'saknade_serier': p['saknas'], 'antal_serier': len(Y), 'gissningar': {'rader': len(g) - 1, 'forsta': dagar[0] if dagar else None, 'sista': dagar[-1] if dagar else None}, 'kod': {'commit': kod, 'manifest_sha256': sha(las(K + '/MANIFEST_SHA256.txt'))},
      'paket': {os.path.basename(f): {'byte': os.path.getsize(f), 'sha256': sha(las(f))} for f in sorted(glob.glob(N + '_*.tar.*'))}, 'innehall_sha256': {f: sha(las(A + '/ut/' + f)) for f in ('gissningar.csv.gz', 'nu.csv', 'poang.json')}, 'serier': serier}
json.dump(ut, open(N + '_kvitto.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(json.dumps({k: v for k, v in ut.items() if k != 'serier'}, ensure_ascii=False, indent=1)); print(sha(las(N + '_kvitto.json')), os.path.basename(N) + '_kvitto.json')
