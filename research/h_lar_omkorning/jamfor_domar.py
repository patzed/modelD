"""Jämför domarna i två körningar. python3 -I jamfor_domar.py <låst dom.json> <ny dom.json> <låst dom2.json> <ny dom2.json>. Slutkod 1 om någon dom skiljer."""
import json, sys
las = lambda p: json.load(open(p, encoding='utf-8'))['huvud']; andrade = storst = 0
print('%-4s %-9s %-34s %-9s %-34s %s' % ('', 'låst', '', 'ny', '', 'samma dom'))
for a, b in ((las(sys.argv[1]), las(sys.argv[2])), (las(sys.argv[3]), las(sys.argv[4]))):
    for k in a:
        r = lambda v: '%+.2f %% [%+.2f, %+.2f] Holm %.4f' % (100 * v['effekt'], 100 * v['lo'], 100 * v['hi'], v['p_holm']); lika = a[k]['DOM'] == b[k]['DOM']; andrade += not lika; storst = max(storst, abs(a[k]['effekt'] - b[k]['effekt']))
        print('%-4s %-9s %-34s %-9s %-34s %s' % (k, a[k]['DOM'], r(a[k]), b[k]['DOM'], r(b[k]), 'ja' if lika else 'NEJ'))
print('ändrade domar: %d, största skillnad i effekt: %.2f procentenheter' % (andrade, 100 * storst)); sys.exit(1 if andrade else 0)
