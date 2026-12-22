import sys, pandas as pd
d = pd.read_excel(sys.argv[1]); m = pd.read_excel(sys.argv[2])
e = d[d['event'].notna()][['DAY','event']]
print("daily events n=", len(e)); print(e.to_string()[:3000])
print(d[['var_name','var_label']].dropna().to_string())
print(m[['var_name','var_label']].dropna().to_string()[:6000] if 'var_name' in m else [c for c in m.columns][-10:])
# missing values in GPRH
print("GPRH NaN:", m['GPRH'].isna().sum(), "GPR NaN:", m['GPR'].isna().sum(), "GPR first:", m.loc[m['GPR'].notna(),'month'].min())
print("GPRH last:", m.loc[m['GPRH'].notna(),'month'].max())
print("GPRD NaN:", d['GPRD'].isna().sum())
