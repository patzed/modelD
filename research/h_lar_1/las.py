"""Låser H-LAR-1: sha256 på regler, kod, panel och varje rådatafil. python3 -I las.py <kodmapp> <datamapp> <panel.pkl>      skriver MANIFEST_SHA256.txt i kodmappen"""
import sys, os, hashlib, datetime as dt
K, D, P = sys.argv[1:4]; sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest(); KOD = ['FORREG_H_LAR_1.md', 'hamta_yahoo.py', 'hamta_yahoo2.py', 'hamta_risklab.py', 'bygg_panel.py', 'lar.py', 'kor.py', 'rivaler.py', 'doma.py', 'kontroll.py', 'sjalvtest.py', 'tid.py', 'las.py', 'kor_allt.sh']
rad = ['# Låst ' + dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), '# Regler och kod'] + ['%s  %s' % (sha(f'{K}/{f}'), f) for f in KOD if os.path.exists(f'{K}/{f}')]
rad += ['# Panelen (delas inte, den innehåller Risk Labs mått)', '%s  panel.pkl' % sha(P), '# Rådata (delas inte)']
for r, _, fs in sorted(os.walk(D)):
    for f in sorted(fs):
        g = os.path.join(r, f); n = os.path.relpath(g, D)
        if n.startswith(('yahoo/', 'risklab/', 'french/')) or n in ('exit/exitlager_8_3/ut/dag.csv.gz',) or n.endswith(('realized_library.rda', 'nasdaq.rda', 'ftse100.rda')): rad.append('%s  data/%s' % (sha(g), n))
open(K + '/MANIFEST_SHA256.txt', 'w').write('\n'.join(rad) + '\n'); print(len(rad), 'rader', sha(K + '/MANIFEST_SHA256.txt')); print('\n'.join(rad[:20]))
