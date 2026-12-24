# Täckning och storlek per dag 1970-01-01 till 2026-12-24 (det enda som får tittas på före låsningen). Körs: python3 -I tackning.py
import os
import pandas as pd
BAS = os.path.dirname(os.path.abspath(__file__))
dagar = pd.date_range('1970-01-01', '2026-12-24')
for fil, alder in (('dos_N.csv', 366), ('dos_P2.csv', 430)):
    d = pd.read_csv(os.path.join(BAS, fil)); d['fran'] = pd.to_datetime(d.fran)
    for axel, g in d.groupby('axel'):
        g = g.sort_values('fran').set_index('fran'); s = g.dos.reindex(g.index.union(dagar))
        senast = pd.Series(g.index, index=g.index).reindex(s.index).ffill(); varde = g.dos.reindex(senast.dropna()).set_axis(senast.dropna().index)
        varde = varde.where((varde.index - pd.DatetimeIndex(senast.dropna())).days <= alder).reindex(dagar)
        m = varde.dropna(); maxdag = m.idxmax()
        print(f'{axel}: från {m.index[0].date()} till {m.index[-1].date()} | mätta dagar {len(m)} av {len(dagar)} ({len(m) / len(dagar):.1%}) | median {m.median()} | över noll {(m > 0).mean():.1%} av mätta dagar'
              f' | min {m.min()} max {m.max()} från {maxdag.date()} | senaste dagen: {varde.iloc[-1]}')
