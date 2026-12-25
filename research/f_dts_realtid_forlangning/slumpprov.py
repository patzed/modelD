"""Hur ofta ger det förlängda provet STÖDD när dokumenten inte har något med tullinbetalningarna att göra? HIGH-perioderna dras med samma takt och längd som 2012-05..2025-10 (3 starter på 162 månader, längder 18, 1 och 7).
Dokumentserien är den riktiga, klippt i slumpade block om 12-48 månader så att den behåller sina vågor men tappar sambandet. Stoppet är det låsta: första februari från 2031 med minst 3 perioder och 36 månader, här högst till 2080.
Känd begränsning: tre längder är ett litet underlag. python3 -I slumpprov.py <fr_presdoc> <fr_ustr> <antal> <frö>"""
import sys, numpy as np, pandas as pd
f1, f2, N, fro = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); r = np.random.default_rng(fro)
fr = pd.concat([pd.read_csv(f) for f in (f1, f2)]).drop_duplicates('document_number'); per = pd.to_datetime(fr.publication_date).dt.to_period('M').value_counts(); C = per.reindex(pd.period_range('1995-01', '2026-11', freq='M'), fill_value=0).values
def auc(R, a): n = a.sum(); m = len(a) - n; return (R[a].sum() - n * (n + 1) / 2) / (n * m)
ut = []; langd = []
for _ in range(N):
    T = 12 * 53 + 1; a = np.zeros(T, bool); t = 0
    while t < T:                                                     # väntetid till nästa start, samma medeltakt som historiken
        t += int(r.geometric(3 / 136)) ; d = int(r.choice([18, 1, 7])); a[t:t + d] = True; t += d + 1
    st = np.flatnonzero(a & ~np.r_[False, a[:-1]]); slut = next((n for n in range(49, T + 1, 12) if (st < n).sum() >= 3), None)
    if (st < 37).sum() >= 3 or slut is None: continue                 # v1.1 gav redan en dom, eller aldrig tre perioder
    x = np.empty(0)
    while len(x) < slut + 5: b = int(r.integers(12, 49)); s = int(r.integers(0, len(C) - b)); x = np.r_[x, C[s:s + b]]
    x = np.convolve(x[:slut + 5], np.ones(6), 'valid'); A = a[:slut]; R = pd.Series(x).rank().values; o = auc(R, A); sims = np.array([auc(R, np.roll(A, k)) for k in range(3, slut - 2)]); p = (1 + (sims >= o).sum()) / (1 + len(sims)); ut.append((o, p)); langd.append(slut)
o, p = np.array(ut).T; L = np.array(langd); print(len(o), 'genomförda prov | STÖDD av slump', round(100 * np.mean((o >= .7) & (p <= .05)), 1), '% | p <= 0,05:', round(100 * np.mean(p <= .05), 1), '% | EJ STÖDD', round(100 * np.mean((o < .6) | (p > .1)), 1), '% | medianår för stopp', 2027 + int(np.median(L)) // 12, '| korta prov (till 2035):', round(100 * np.mean(((o >= .7) & (p <= .05))[L <= 97]), 1), '%', (L <= 97).sum())
