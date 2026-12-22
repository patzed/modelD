"""Rödteam D, del 2: PIT/revideringar i GPRD-vintages (dag) och GPR-exportvintages (månad).
python3 -I rodteam_D_2.py <vintagekatalog (uppackade tar.xz)> <data/D-katalog>"""
import sys, glob, os, re, pandas as pd, numpy as np
V, P = sys.argv[1:3]
def T(c):
    if np.issubdtype(c.dtype, np.datetime64): return pd.to_datetime(c)
    return pd.to_datetime(pd.to_numeric(c).astype('int64').astype(str), format='%Y%m%d')
cur = pd.read_excel(f"{P}/data_gpr_daily_recent.xls"); cur['t'] = T(cur.DAY)
cur = cur.set_index('t')
files = sorted(glob.glob(f"{V}/data_gpr_daily_recent_*.xls"))
print("dagvintages (xls):", len(files), os.path.basename(files[0]), "..", os.path.basename(files[-1]))
rows = []; first = {}; vinfo=[]
for f in files:
    vd = pd.Timestamp(re.search(r'_(\d{8})\.xls', f).group(1))
    try: x = pd.read_excel(f, usecols=['DAY','N10D','GPRD','GPRD_ACT','GPRD_THREAT'])
    except Exception as e: print("fel", f, e); continue
    x = x[pd.to_numeric(x.DAY, errors='coerce').notna() | (x.DAY.dtype.kind=='M')]
    x['t'] = T(x.DAY); x = x.set_index('t')
    last = x.index.max(); vinfo.append((vd, last, len(x)))
    tail = x.loc[x.index > last - pd.Timedelta(days=60)]
    for t, r in tail.iterrows():
        if t in cur.index:
            for c in ('GPRD','GPRD_ACT','GPRD_THREAT'):
                rows.append((vd, t, (vd - t).days, (last - t).days, c, r[c], cur.at[t, c]))
        for c in ('GPRD','GPRD_ACT','GPRD_THREAT','N10D'):
            first.setdefault((t, c), (vd, r[c]))
vi = pd.DataFrame(vinfo, columns=['vintage','last','n'])
print("lag vintage-datum minus sista obs (dagar):", vi.assign(l=(vi.vintage-vi['last']).dt.days).l.value_counts().sort_index().to_dict())
gaps = vi.vintage.diff().dt.days; print("dagar mellan vintages: median", gaps.median(), "max", gaps.max(), "vid", vi.vintage[gaps.idxmax()].date() if gaps.notna().any() else None)
R = pd.DataFrame(rows, columns=['vint','t','age_v','age_last','col','old','cur'])
R['rel'] = R.cur/R.old - 1
print("\nRelativ revidering (aktuell/vintage-1) efter ålder från sista obs i vintagen (0=sista dagen):")
for c in ('GPRD','GPRD_ACT','GPRD_THREAT'):
    g = R[R.col==c].groupby('age_last').rel
    t = pd.DataFrame({'median': g.median(), 'p10': g.quantile(.1), 'p90': g.quantile(.9), 'med|rel|': g.apply(lambda s: s.abs().median()), 'n': g.size()})
    print(c); print(t.loc[[0,1,2,3,4,5,6,7,10,14,21,30,45,59]].round(3).to_string())
# första-release-serie
F = pd.DataFrame([(t,c,v[0],v[1]) for (t,c),v in first.items()], columns=['t','col','vint','first'])
F = F[F.col=='GPRD_ACT'].set_index('t').sort_index(); F = F[F.index >= '2022-02-24']
F['cur'] = cur.loc[F.index, 'GPRD_ACT']
print(f"\nFörsta release vs aktuell, GPRD_ACT, {F.index.min().date()}..{F.index.max().date()} (n={len(F)}): median kvot {np.median(F.cur/F['first']):.3f}, p10 {np.quantile(F.cur/F['first'],.1):.3f}, p90 {np.quantile(F.cur/F['first'],.9):.3f}")
# expanderande percentil: historia (aktuell fil före vintagens slut) vs PIT (vintagens egen historik) -- approx: rank av första-release mot historik i samma vintage
hist = cur['GPRD_ACT']
def exp_pct(val, t, series): 
    h = series[series.index < t]; return (h.values < val).mean()
F['pct_first'] = [exp_pct(v, t, hist) for t, v in zip(F.index, F['first'])]
F['pct_cur'] = [exp_pct(v, t, hist) for t, v in zip(F.index, F['cur'])]
for q in (0.95, 0.99):
    a, b = F.pct_first > q, F.pct_cur > q
    print(f"  över p{int(q*100)} (expanderande): första release {a.sum()} dagar, aktuell {b.sum()}, båda {(a&b).sum()}")
print("  största skillnader i expanderande percentil (först - aktuell):")
F['d'] = F.pct_first - F.pct_cur; print(F.reindex(F.d.abs().sort_values(ascending=False).index).head(8)[['vint','first','cur','pct_first','pct_cur']].round(3).to_string())
# Historiska omräkningar: jämför tidig vintage med aktuell på hela överlappet
for f in [files[0]] + [x for x in files if re.search(r'2024012|2024020|2024021', x)][:3] + [files[-1]]:
    x = pd.read_excel(f, usecols=['DAY','GPRD','GPRD_ACT']); x = x[pd.to_numeric(x.DAY, errors='coerce').notna()]; x['t']=T(x.DAY); x=x.set_index('t')
    j = x.join(cur[['GPRD','GPRD_ACT']], rsuffix='_c', how='inner'); j = j[j.index < x.index.max() - pd.Timedelta(days=60)]
    r = (j.GPRD_ACT_c/j.GPRD_ACT - 1).abs()
    seg = {p: round(float(r[(j.index>=a)&(j.index<b)].median()),4) for p,(a,b) in {'1985-2019':('1985','2020'),'2020':('2020','2021'),'2021-':('2021','2030')}.items() if ((j.index>=a)&(j.index<b)).any()}
    print(f"  {os.path.basename(f)}: median |rev| ACT per period (ålder>60 d) {seg}; max {r.max():.3f}")
# Månad
mf = sorted(glob.glob(f"{V}/data_gpr_export_*.xls")); mc = pd.read_excel(f"{P}/data_gpr_export.xls"); mc['month']=pd.to_datetime(mc.month); mc=mc.set_index('month')
print("\nmånadsvintages:", len(mf))
out=[]
for f in mf:
    x = pd.read_excel(f); x['month']=pd.to_datetime(x.month); x=x.set_index('month')
    for col in ('GPRH','SHARE_GPRH','GPR','GPRHA','GPRHT'):
        if col not in x: continue
        s = x[col].dropna(); lm = s.index.max()
        for k in range(0,4):
            m = lm - pd.DateOffset(months=k)
            if m in mc.index and m in s.index: out.append((os.path.basename(f), col, k, s[m], mc.at[m,col]))
    # historik
    if f in (mf[0], mf[len(mf)//2]):
        for col in ('SHARE_GPRH','GPRH'):
            j = x[[col]].join(mc[[col]], rsuffix='_c', how='inner').dropna(); j=j[j.index<'2020']
            print(f"  {os.path.basename(f)} {col} 1900-2019 max|rel rev| {((j[col+'_c']/j[col])-1).abs().max():.4f}")
O = pd.DataFrame(out, columns=['f','col','k','old','cur']); O['rel']=O.cur/O.old-1
print(O.groupby(['col','k']).rel.agg(['median', lambda s: s.abs().median(), lambda s: s.abs().quantile(.9), 'size']).round(3).to_string())
