"""Rödteam D, del 3: när skrevs GPRD-historiken om, och ändras rangordningen? Första-release-kvoter.
python3 -I rodteam_D_3.py <vintagekatalog> <data/D-katalog>"""
import sys, glob, re, pandas as pd, numpy as np
V, P = sys.argv[1:3]
def load(f, cols=('DAY','GPRD','GPRD_ACT','GPRD_THREAT','N10D')):
    x = pd.read_excel(f, usecols=list(cols)); x = x[pd.to_numeric(x.DAY, errors='coerce').notna()]
    x['t'] = pd.to_datetime(pd.to_numeric(x.DAY).astype('int64').astype(str), format='%Y%m%d'); return x.set_index('t')
cur = load(f"{P}/data_gpr_daily_recent.xls")
files = sorted(glob.glob(f"{V}/data_gpr_daily_recent_*.xls"))
prev = None
for f in files:
    x = load(f); h = x.loc['1985':'2019']
    j = h.join(cur, rsuffix='_c', how='inner')
    m = float((j.GPRD_ACT_c/j.GPRD_ACT-1).abs().median())
    sig = (round(m,4), round(float(h.GPRD.mean()),2), round(float(h.N10D.mean()),1))
    if sig != prev:
        rc = j.GPRD_ACT.rank().corr(j.GPRD_ACT_c.rank())
        top_o = set(j.index[j.GPRD_ACT > j.GPRD_ACT.quantile(.99)]); top_c = set(j.index[j.GPRD_ACT_c > j.GPRD_ACT_c.quantile(.99)])
        print(f"{f[-12:-4]}: 1985-2019 median|rev| ACT mot aktuell {sig[0]}, medel GPRD {sig[1]}, medel N10D {sig[2]}, rangkorr {rc:.3f}, p99-dagar gemensamma {len(top_o&top_c)}/{len(top_c)}")
        prev = sig
# första release kvoter (utan NaN/0)
first = {}
for f in files:
    vd = pd.Timestamp(re.search(r'_(\d{8})\.xls', f).group(1)); x = load(f)
    for t, r in x.loc[x.index > x.index.max() - pd.Timedelta(days=10)].iterrows():
        first.setdefault(t, (vd, r.GPRD_ACT, r.GPRD, r.N10D))
F = pd.DataFrame.from_dict(first, orient='index', columns=['vint','ACT','GPRD','N10D']).loc['2022-02-24':]
F = F.join(cur[['GPRD_ACT','GPRD','N10D']].rename(columns=lambda c: c+'_c'))
bad = F[(F.ACT.isna()) | (F.ACT == 0) | (F.N10D.isna()) | (F.N10D < 100)]
print(f"\nförsta release 2022-02-24..: n={len(F)}, saknade/noll/N10D<100: {len(bad)}; exempel:\n{bad.head(10)[['vint','ACT','N10D','GPRD_ACT_c','N10D_c']].to_string()}")
ok = F.drop(bad.index); q = ok.GPRD_ACT_c/ok.ACT; qn = ok.N10D_c/ok.N10D
print(f"kvot aktuell/första ACT: median {q.median():.3f} p10 {q.quantile(.1):.3f} p90 {q.quantile(.9):.3f}; N10D aktuell/första median {qn.median():.3f} p10 {qn.quantile(.1):.3f}")
