"""Låser H-LAR-2: sha256 på regler, kod och de råfiler som används. python3 -I las2.py <h_lar_2> <yahoo_extra> <panel.pkl> <utmapp H-LAR-1>      skriver MANIFEST_SHA256.txt"""
import sys, os, hashlib, datetime as dt
K, X, P, U = sys.argv[1:5]; sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest(); KOD = ['FORREG_H_LAR_2.md', 'ny.py', 'doma2.py', 'kontroll2.py', 'sjalvtest2.py', 'las2.py', 'kor2.sh']
KALLOR = '_TNX _IRX IEF HYG LQD EMB DX-Y.NYB JPY=X AUDJPY=X CL=F GC=F HG=F _VIX3M _VIX9D _VVIX _SKEW _MOVE _OVX _VXN _VIX'.split()
rad = ['# Låst ' + dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), '# Regler och kod'] + ['%s  %s' % (sha(f'{K}/{f}'), f) for f in KOD]
rad += ['# Från H-LAR-1 (delas inte)'] + ['%s  %s' % (sha(f), n) for f, n in [(P, 'panel.pkl')] + [(f'{U}/{n}', 'h_lar_1/' + n) for n in ('tabell.pkl', 'motor-HV.npz', 'fall-HV.npz')]]
rad += ['# Nya råfiler från Yahoo (delas inte)'] + ['%s  yahoo_extra/%s.json' % (sha(f'{X}/{s}.json'), s) for s in KALLOR]
open(K + '/MANIFEST_SHA256.txt', 'w').write('\n'.join(rad) + '\n'); print(len(rad), 'rader', sha(K + '/MANIFEST_SHA256.txt'))
