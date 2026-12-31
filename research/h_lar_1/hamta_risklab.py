"""Hämtar daglig realiserad volatilitet (QMLE på alla affärer) från Risk Lab, Chicago Booth.
Villkor på sidan: bara forskning, inte investering eller kommersiellt bruk. Därför bara till provet.
En fråga i taget med paus. Hoppar över det som redan är hämtat."""
import json, os, sys, time, urllib.request
UA = {'User-Agent': 'Mozilla/5.0 (compatible; research-script)'}
BAS = 'https://dachxiu.chicagobooth.edu/'
ut = sys.argv[1]; onskade = sys.argv[2].split(',')
def las(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(BAS + u, headers=UA), timeout=60).read().decode('utf-8', 'replace')
        except Exception as e:
            fel = e; time.sleep(3 * (k + 1))
    raise fel
for s in onskade:
    mal = os.path.join(ut, s + '.txt')
    if os.path.exists(mal) and os.path.getsize(mal) > 1000: continue
    if s.startswith('F_'): t = las('data.php?ticker=%s&ft=1' % s[2:]); pn = s[2:]
    else:
        tr = [x for x in json.loads(las('symbol.php?s=' + s)) if x[1] == s]
        bra = [x for x in tr if any(o in x[2].upper() for o in ('ISHARES', 'SPDR', 'INVESCO', 'POWERSHARES', 'QQQ'))] or tr
        if not bra: print(s, 'hittades inte'); continue
        if len(bra) > 1: print(s, 'flera träffar', bra)
        t = None
        for x in bra:
            time.sleep(1); y = las('data.php?ticker=' + x[0])
            if t is None or len(y) > len(t): t, pn = y, x[0]
    r = t.split('\n')
    if len(r) < 10: print(s, 'ej tillgänglig', t[:80].replace('\n', ' ')); continue
    open(mal, 'w', encoding='utf-8').write(t); print(s, pn, r[0], r[2][:40], 'rader', len(r) - 6, 'första', r[6][:9 + 12], 'sista', [z for z in r if z.strip()][-1][:21]); time.sleep(1.2)
