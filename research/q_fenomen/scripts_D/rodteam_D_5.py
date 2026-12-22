"""Rödteam D, del 5: överlapp mellan GPR-toppdagar och F-aktiva dagar (dubbelräkning), states_v1.csv. python3 -I rodteam_D_5.py <q_fenomen>"""
import sys, pandas as pd
Q = sys.argv[1]
s = pd.read_csv(f"{Q}/data/states_v1.csv", parse_dates=['datum']).set_index('datum')
d = pd.read_excel(f"{Q}/data/D/data_gpr_daily_recent.xls"); d['date'] = pd.to_datetime(d.date); d = d.set_index('date')
F = pd.to_numeric(s.F, errors='coerce') > 0; Dd = pd.to_numeric(s.D, errors='coerce') > 0
base = F.loc['1985':'2026-12-21'].mean()
print(f"F aktiv andel dagar 1985-2026: {base:.3f}; D aktiv: {Dd.loc['1985':'2026-12-21'].mean():.3f}; D och F samtidigt: {(F&Dd).loc['1985':].sum()} dagar")
for c in ('GPRD','GPRD_ACT','GPRD_THREAT'):
    top = d.index[d[c] > d[c].quantile(.99)]
    print(f"{c} p99: {len(top)} dagar, varav F aktiv {F.reindex(top).sum()} ({F.reindex(top).mean():.1%}): {[str(x.date()) for x in top if F.get(x, False)]}")
