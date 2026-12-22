"""Rödteam D, del 1: GPR-egenskaper (event-kolumn, normering, cirkularitet mot D-listan). Inga test av D.
python3 -I rodteam_D_1.py <data/D-katalog>"""
import sys, pandas as pd, numpy as np, datetime as dt
P = sys.argv[1]
D_ON = pd.to_datetime(["1950-06-26","1962-10-23","1973-10-08","1973-10-17","1979-11-05","1990-08-02","2001-09-17","2003-03-20","2014-03-03","2022-02-24","2023-10-09"])
D_OFF = pd.to_datetime(["1953-07-27","1962-10-29","1973-10-22","1991-01-17"])
d = pd.read_excel(f"{P}/data_gpr_daily_recent.xls"); d['date'] = pd.to_datetime(d['date'])
print("dagkolumner:", list(d.columns)); print("event-rader:"); print(d.loc[d.event.notna() & (d.event.astype(str).str.strip()!=''), ['date','GPRD','event']].to_string(index=False))
print("var_name/label unika:", d.var_name.dropna().unique()[:20], d.var_label.dropna().unique()[:20])
print("GPRD medel 1985-2019:", d.loc[d.date<'2020', 'GPRD'].mean().round(2), " ACT:", d.loc[d.date<'2020','GPRD_ACT'].mean().round(2), " THR:", d.loc[d.date<'2020','GPRD_THREAT'].mean().round(2))
print("N10D min/median/max:", d.N10D.min(), d.N10D.median(), d.N10D.max())
def after(dates, ev, k=30):
    return np.array([((x - ev[ev <= x]).days.min() if (ev <= x).any() else 9999) <= k for x in dates])
def before(dates, ev, k=30):
    return np.array([((ev[ev >= x] - x).days.min() if (ev >= x).any() else 9999) <= k for x in dates])
def episodes(dates, gap=30):
    dates = sorted(dates); eps=[]; 
    for x in dates:
        if eps and (x - eps[-1][-1]).days <= gap: eps[-1].append(x)
        else: eps.append([x])
    return eps
def dactive(x):  # D aktiv (score>=5 %) enl. states_v1-regeln
    last = D_ON[D_ON <= x]
    if not len(last): return False
    l = last.max()
    if ((D_OFF > l) & (D_OFF <= x)).any(): return False
    return (x - l).days <= 121
for col in ['GPRD','GPRD_ACT','GPRD_THREAT']:
    for q in (0.99, 0.995):
        for per, s in (("1985-2026 helt urval", d), ):
            thr = s[col].quantile(q); top = s.loc[s[col] > thr, 'date']
            a = after(top, D_ON); b = before(top, D_ON)
            eps = episodes(list(top))
            epa = [after(pd.DatetimeIndex(e), D_ON).any() or before(pd.DatetimeIndex(e), D_ON).any() for e in eps]
            print(f"\n{col} > p{q*100:.1f} ({per}, tröskel {thr:.0f}): {len(top)} dagar; inom 30 d EFTER D-datum: {a.sum()} ({a.mean():.0%}); inom 30 d FÖRE: {b.sum()}; D aktiv: {np.mean([dactive(x) for x in top]):.0%}")
            print(f"  episoder (gap>30 d): {len(eps)}; med D-datum inom ±30 d: {sum(epa)}")
            for e, f in zip(eps, epa):
                pk = s.loc[s.date.isin(e)].sort_values(col).iloc[-1]
                print(f"   {e[0].date()}..{e[-1].date()} n={len(e):3d} topp {pk.date.date()} {pk[col]:.0f} {'D' if f else '-'}")
# expanderande percentil (PIT-säker rank, minst 3 års historik)
s = d.set_index('date')['GPRD_ACT']
vals = s.values; pct = np.full(len(vals), np.nan)
for i in range(365*3, len(vals)):
    pct[i] = (vals[:i] < vals[i]).mean()
d['ACT_exp_pct'] = pct
top = d.loc[d.ACT_exp_pct > 0.99, 'date']
a = after(top, D_ON); print(f"\nGPRD_ACT expanderande percentil >0,99 (från 1988): {len(top)} dagar; inom 30 d efter D-datum {a.mean():.0%}; episoder {len(episodes(list(top)))}")
full = d.GPRD_ACT.rank(pct=True); both = d.ACT_exp_pct.notna()
print("rangkorr helt-urval-percentil vs expanderande:", np.corrcoef(full[both], d.ACT_exp_pct[both])[0,1].round(3))
for x in ['1990-08-02','1991-01-17','2001-09-11','2001-09-17','2003-03-20','2014-03-03','2022-02-24','2023-10-09']:
    r = d.loc[d.date==x].iloc[0]; print(f"  {x}: GPRD={r.GPRD:.0f} ACT={r.GPRD_ACT:.0f} THR={r.GPRD_THREAT:.0f} helturval-pct={full[d.date==x].iloc[0]:.3f} exp-pct={r.ACT_exp_pct:.3f}")
# månad: GPRH 1900-
m = pd.read_excel(f"{P}/data_gpr_export.xls"); m['month']=pd.to_datetime(m['month'])
print("\nmånadskolumner (urval):", [c for c in m.columns if not c.startswith('GPRC')][:40])
for col in ['GPRH','SHARE_GPRH','GPRHA','GPRHT']:
    for start in ('1900','1950'):
        s = m.loc[(m.month>=start)&m[col].notna()]
        thr = s[col].quantile(0.99); top = s.loc[s[col]>thr,'month']
        # månad räknas som "efter D-datum" om ett D-datum ligger i samma månad eller månaden före
        def nearD(mo): return any((x.to_period('M')==mo.to_period('M')) or (x.to_period('M')==(mo.to_period('M')-1)) for x in D_ON)
        f = [nearD(x) for x in top]
        print(f"{col} > p99 från {start} (n_top={len(top)}): i D-månad eller månaden efter: {sum(f)} ({np.mean(f):.0%}); topmånader: {', '.join(str(x.to_period('M'))+('*' if g else '') for x,g in zip(top,f))}")
# D-datum: GPRH-percentil inom 1950- för D-månaden
s = m.loc[m.month>='1950']; r = s.SHARE_GPRH.rank(pct=True)
print("\nSHARE_GPRH percentil (1950-) i D-månader:", {str(x.to_period('M')): round(float(r[s.month==x.to_period('M').to_timestamp()].iloc[0]),3) for x in D_ON})
# korrelation SHARE_GPRH vs GPRH (normering linjär?)
j = m[['GPRH','SHARE_GPRH']].dropna(); print("GPRH/SHARE_GPRH kvot min/max:", (j.GPRH/j.SHARE_GPRH).min().round(3), (j.GPRH/j.SHARE_GPRH).max().round(3))
print("N3H (artikelantal) 1900, 1950, 2000, 2025 median:", [m.loc[m.month.dt.year==y,'N3H'].median() for y in (1900,1950,2000,2025)])
