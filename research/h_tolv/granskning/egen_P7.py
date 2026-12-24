"""Egen omräkning av P7/P7N ur BLS egna månadsserier, skriven innan granskarens fil eller skript öppnats. Körs: python3 -I egen_P7.py
Samma formel som i rapporten: arbetsviktad befolkning i fem åldersgrupper. Tillväxt på tolv månader, med vikterna = andelen som arbetade under de tolv månader som slutar i basmånaden, minus snittet av de 120 senaste tillväxttalen (minst 90).
Bara standardbiblioteket. Serier (tusental): 16-19 LNU00000012/LNU02000012, 20-24 LNU00000036/LNU02000036, 25-54 LNU00000060/LNU02000060, 55+ LNU00024230/LNU02024230.
55-64 finns inte som BLS-serie hos FRED. Därför används OECD:s kopia av samma BLS-tal (LFWA55TTUSM647N/LFEM55TTUSM647N, från 1955). 65+ = 55+ minus 55-64."""
import csv, pathlib, calendar
HAR = pathlib.Path(__file__).resolve().parent; RAW = HAR / 'raw'
nr = lambda d: int(d[:4]) * 12 + int(d[5:7]) - 1
namn = lambda k: f'{k // 12}-{k % 12 + 1:02d}'


def serie(s, delare=1.):
    with open(RAW / f'{s}.csv', newline='') as f: rad = list(csv.reader(f))[1:]
    return {nr(a): float(b) / delare for a, b in rad if b not in ('', '.')}


def grupper(p):
    """p = '0' befolkning, '2' sysselsatta. Ger {månad: [fem grupper]} för månader där alla grupper finns."""
    a, b, c, d = (serie(f'LNU0{p}{x}') for x in ('000012', '000036', '000060', '024230')); e = serie('LFWA55TTUSM647N' if p == '0' else 'LFEM55TTUSM647N', 1000.)
    return {k: [a[k], b[k], c[k], e[k], d[k] - e[k]] for k in sorted(set(a) & set(b) & set(c) & set(d) & set(e))}


def tillvaxt(N, E, k):
    b = k - 12; m = range(b - 11, b + 1)
    if k not in N or b not in N or any(j not in N or j not in E for j in m): return None
    q = [sum(E[j][i] for j in m) / sum(N[j][i] for j in m) for i in range(5)]
    return 100 * (sum(q[i] * N[k][i] for i in range(5)) / sum(q[i] * N[b][i] for i in range(5)) - 1)


def avvikelse(G, k):
    v = [G[j] for j in range(k - 119, k + 1) if G.get(j) is not None]
    return None if G.get(k) is None or len(v) < 90 else G[k] - sum(v) / len(v)


def main():
    N, E = grupper('0'), grupper('2'); G = {k: tillvaxt(N, E, k) for k in N}; ut = []
    for k in range(nr('1969-12'), nr('1989-12') + 1):
        a = avvikelse(G, k); slut = f'{namn(k)}-{calendar.monthrange(k // 12, k % 12 + 1)[1]:02d}'; f = f'{namn(k + 1)}-12'
        ut += [('P7', f, round(max(a, 0.), 4), slut, round(G[k], 6)), ('P7N', f, round(max(-a, 0.), 4), slut, round(G[k], 6))]
    ut.sort()
    with open(HAR / 'egen_P7_1970_1990.csv', 'w', newline='') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(('axel', 'fran', 'dos', 'period_slut', 'tillvaxt')); w.writerows(ut)
    print('första gemensamma månad', namn(min(N)), '| rader', len(ut), ut[0][:4], ut[-1][:4])
    for x in ('P7', 'P7N'):
        d = [r for r in ut if r[0] == x]; m = max(d, key=lambda r: r[2]); s = sorted(r[2] for r in d); print(x, 'median', s[len(s) // 2], 'andel över noll', round(sum(r[2] > 0 for r in d) / len(d), 3), 'max', m[2], m[1])


if __name__ == '__main__': main()
