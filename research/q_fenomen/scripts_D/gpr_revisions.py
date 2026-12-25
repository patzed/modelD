"""Jämför tidig GPR-vintage med aktuell fil: revideringsstorlek. python3 -I gpr_revisions.py old_m cur_m old_d1 old_d2 cur_d"""
import sys, pandas as pd, numpy as np
om, cm, od1, od2, cd = sys.argv[1:6]
o = pd.read_excel(om); c = pd.read_excel(cm)
for col in ['GPRH', 'GPR', 'GPRHA', 'GPRHT']:
    j = o[['month', col]].merge(c[['month', col]], on='month', suffixes=('_old', '_cur')).dropna()
    r = (j[col+'_cur'] / j[col+'_old'] - 1)
    print(f"{col}: n={len(j)} last_old={o.loc[o[col].notna(),'month'].max().date()} corr={j[col+'_old'].corr(j[col+'_cur']):.4f} "
          f"median|rel rev|={r.abs().median():.4f} p95={r.abs().quantile(.95):.4f} max={r.abs().max():.3f}")
    # where are big revisions
    big = j.loc[r.abs() > 0.05, 'month']
    print("   months with >5% revision:", len(big), "first", big.min(), "last", big.max())
for od in (od1, od2):
    o = pd.read_excel(od); c2 = pd.read_excel(cd)
    j = o[['DAY', 'GPRD']].merge(c2[['DAY', 'GPRD']], on='DAY', suffixes=('_old', '_cur'))
    r = (j['GPRD_cur'] / j['GPRD_old'] - 1)
    print(f"{od.split('/')[-1]}: last={o['DAY'].max()} n={len(j)} corr={j.GPRD_old.corr(j.GPRD_cur):.4f} median|rev|={r.abs().median():.4f} p95={r.abs().quantile(.95):.4f}")
    print("   last 10 days old vs cur:"); print(j.tail(10).to_string(index=False))
