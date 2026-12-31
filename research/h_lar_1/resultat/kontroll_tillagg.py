"""Tillägg till kontroll.py: varför falldagarna för SPY skilde (360 mot 355). python3 -I kontroll_tillagg.py <SPY.json> <tabell.pkl> <pylib>"""
import sys; sys.path.insert(0, sys.argv[3])
import json, datetime as dt, pandas as pd
r = json.load(open(sys.argv[1]))['chart']['result'][0]; q = r['indicators']['quote'][0]; a = r['indicators']['adjclose'][0]['adjclose']; u = []
for i, t in enumerate(r['timestamp']):
    d = (dt.datetime(1970, 1, 1) + dt.timedelta(seconds=t + r['meta']['gmtoffset'])).date()
    if q['close'][i] and d.weekday() < 5 and d <= dt.date(2026, 12, 30): k = a[i] / q['close'][i]; u.append((pd.Timestamp(d), q['low'][i], q['close'][i], q['low'][i] * k, a[i]))
T = pd.read_pickle(sys.argv[2]); t = T[(T.s == 'SPY') & (T.datum >= '2005-01-01')].set_index('datum').fall21.dropna(); f = lambda l, c: {u[k][0]: min(x[l] for x in u[k + 1:k + 22]) / u[k][c] - 1 <= -0.10 for k in range(len(u) - 21)}; raa, just = f(1, 2), f(3, 4)
print('motorn', int(t.sum()), '| råa kurser', sum(raa[d] for d in t.index), '| kurser med utdelning', sum(just[d] for d in t.index), '| dagar som skiljer mot motorn med utdelning', sum(bool(just[d]) != bool(t[d]) for d in t.index))
