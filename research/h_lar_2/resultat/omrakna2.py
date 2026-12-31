"""H-LAR-2: räknar om båda domarna från dagsvärdena, utan rådata. Kräver bara numpy.   python3 omrakna2.py   (kör i paketets mapp)
dagsvarden2.csv.gz: per prov och datum, summan över marknaderna av den relativa skillnaden mot kontrollen och antalet marknader."""
import csv, gzip, json, numpy as np
MINST, BLOCK, D = .01, {'N1': (63, 252), 'N2': (126, 252)}, {}
for r in csv.DictReader(gzip.open('dagsvarden2.csv.gz', 'rt', encoding='utf-8')): D.setdefault(r['prov'], []).append((r['datum'], float(r['summa']), float(r['antal'])))
def boot(S, n, block, b=10000, seed=1):
    m = len(S); block = min(block, max(1, m // 4)); k = int(np.ceil(m / block)); g = np.random.default_rng(seed); i = g.integers(0, m, (b, k)); c = [np.concatenate([[0], np.cumsum(np.concatenate([x, x[:block]]))]) for x in (S, n)]
    st = (c[0][i + block] - c[0][i]).sum(1) / (c[1][i + block] - c[1][i]).sum(1); med = S.sum() / n.sum(); return (*np.percentile(st, [2.5, 97.5]), (1 + (st - med >= med).sum()) / (b + 1))
R = {}
for p, x in sorted(D.items()):
    x.sort(); d = np.array([a for a, _, _ in x]); S, n = np.array([b for _, b, _ in x]), np.array([c for _, _, c in x]); z = [boot(S, n, k) for k in BLOCK[p]]; s = d >= '2022-07-01'; R[p] = dict(effekt=S.sum() / n.sum(), lo=min(a[0] for a in z), hi=max(a[1] for a in z), p=max(a[2] for a in z), sista=S[s].sum() / n[s].sum())
m = 0.0; dom = json.load(open('dom2.json'))['huvud']; fel = 0
for i, p in enumerate(sorted(R, key=lambda q: R[q]['p'])): m = max(m, min(1.0, (len(R) - i) * R[p]['p'])); R[p]['p_holm'] = m
for p, r in R.items():
    r['DOM'] = 'STÖD' if r['p_holm'] < .05 and r['effekt'] >= MINST and r['sista'] > 0 else 'EJ STÖD' if r['hi'] < MINST or r['effekt'] <= 0 else 'OAVGJORT'
    ok = r['DOM'] == dom[p]['DOM'] and all(abs(r[k] - dom[p][k]) < 2e-4 for k in ('effekt', 'lo', 'hi', 'sista')) and all(abs(r[k] - dom[p][k]) < 2e-3 for k in ('p', 'p_holm')); fel += not ok; print('OK ' if ok else 'FEL', p, '%.4f [%.4f, %.4f] p %.4f Holm %.4f sista %.4f' % tuple(r[k] for k in ('effekt', 'lo', 'hi', 'p', 'p_holm', 'sista')), r['DOM'])
print('fel:', fel)
