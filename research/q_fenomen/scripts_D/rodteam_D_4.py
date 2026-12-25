"""Rödteam D, del 4: övriga kandidater (UCDP, COW-MID, COW-war, FR EO, EPUNATSEC, NVIX) och dubbelräkning mot F.
python3 -I rodteam_D_4.py <q_fenomen-katalog>"""
import sys, json, re, pandas as pd, numpy as np, pyreadr
Q = sys.argv[1]; D = f"{Q}/data/D"; PS = f"{D}/peacesciencer"
D_ON = pd.to_datetime(["1950-06-26","1962-10-23","1973-10-08","1973-10-17","1979-11-05","1990-08-02","2001-09-17","2003-03-20","2014-03-03","2022-02-24","2023-10-09"])
F_ON = pd.to_datetime(["2018-03-01","2018-03-22","2018-06-15","2018-09-17","2019-05-06","2019-08-01","2019-08-23","2025-04-03"])
# UCDP
u = list(pyreadr.read_r(f"{PS}/ucdp_acd.rda").values())[0]
print("UCDP rader", len(u), "år", u.year.min(), u.year.max(), "kolumner", list(u.columns))
print("type_of_conflict:", u.type_of_conflict.value_counts().to_dict(), " start_prec:", u.start_prec.value_counts().to_dict())
it = u[u.type_of_conflict.astype(str).isin(['2','2.0'])].copy()
it['sd2'] = pd.to_datetime(it.start_date2); ep = it.drop_duplicates(['conflict_id','sd2']).sort_values('sd2')
ep = ep[ep.sd2 >= '1950']
print(f"interstate-episoder (start_date2>=1950): {len(ep)}; precision (start_prec2): {ep.start_prec2.value_counts().to_dict()}")
print("  ", ', '.join(f"{r.sd2.date()}({int(r.gwno_a) if str(r.gwno_a).isdigit() else r.gwno_a}-{r.gwno_b})" for r in ep.itertuples()))
print("  episoder per decennium:", (ep.sd2.dt.year//10*10).value_counts().sort_index().to_dict())
# COW-MID
for nm in ('cow_mid_disps','gml_mid_disps'):
    m = list(pyreadr.read_r(f"{PS}/{nm}.rda").values())[0]
    print(f"\n{nm}: n={len(m)} år {m.styear.min()}-{m.styear.max()}; stmon saknas/-9: {((m.stmon.isna())|(m.stmon<1)).sum()}; hostlev: {m.hostlev.value_counts().sort_index().to_dict()}")
    h = m[m.hostlev>=4]; print("  hostlev>=4 per 20-årsperiod:", (h.styear//20*20).value_counts().sort_index().to_dict())
    h5 = m[m.hostlev==5]; print("  hostlev==5 per 20-årsperiod:", (h5.styear//20*20).value_counts().sort_index().to_dict())
    m['ym'] = m.styear*12 + m.stmon - 1; per = m[m.styear>=1950].groupby('ym').size()
    print("  andel månader 1950-2014 med >=1 ny tvist (alla hostlev):", round(len(per)/((2014-1950+1)*12),3), "; med hostlev>=4:", round(m[(m.styear>=1950)&(m.hostlev>=4)].ym.nunique()/((2014-1950+1)*12),3))
w = list(pyreadr.read_r(f"{PS}/cow_war_inter.rda").values())[0]; print("\ncow_war_inter kolumner", list(w.columns), "år", w.year.min(), w.year.max())
on = w[w.cowinteronset==1].year.unique(); print("  onset-år >=1870:", sorted(int(x) for x in on if x>=1870))
# FR EO
for fn in ('FR_EO_national_emergency.json','FR_EO_all.json'):
    j = json.load(open(f"{D}/{fn}")); r = pd.DataFrame(j['results']); r['pub']=pd.to_datetime(r.publication_date); r['sig']=pd.to_datetime(r.signing_date)
    print(f"\n{fn}: n={len(r)}, hämtad {j['retrieved_utc']}, count {j['count']}")
    if 'national' in fn:
        tar = r.title.str.contains(r'[Tt]ariff|[Dd]ut(y|ies)|[Tt]rade|[Rr]eciprocal|[Ii]mport', regex=True)
        print("  titlar med tull/handel/import:", tar.sum(), "; per år:", r[tar].pub.dt.year.value_counts().sort_index().to_dict())
        print("  2025-2026 national emergency-EO: totalt", (r.pub.dt.year>=2025).sum(), "varav tull/handel", (tar & (r.pub.dt.year>=2025)).sum())
        near = r[[((x - F_ON).days.to_series().between(-7, 30)).any() for x in r.pub]]
        print("  EO publicerade -7..+30 d kring F-datum:", len(near)); print(near[['pub','title']].to_string(index=False)[:2500])
        neard = r[[((x - D_ON).days.to_series().between(-7, 30)).any() for x in r.pub]]
        print("  EO publicerade -7..+30 d kring D-datum (1994-):", len(neard)); print(neard[['pub','title']].to_string(index=False)[:1500])
        print("  per år:", r.pub.dt.year.value_counts().sort_index().to_dict())
# EPU
def fred(p, nm):
    x = pd.read_csv(p); x.columns=['d',nm]; x['d']=pd.to_datetime(x.d); x[nm]=pd.to_numeric(x[nm], errors='coerce'); return x.set_index('d')
e = fred(f"{D}/FRED_EPUNATSEC.csv",'NATSEC').join(fred(f"{D}/FRED_USEPUINDXM.csv",'EPU')).join(fred(f"{Q}/data/F/EPUTRADE.csv",'TRADE'))
g = pd.read_excel(f"{D}/data_gpr_export.xls"); g['month']=pd.to_datetime(g.month); g=g.set_index('month')[['GPR','GPRA','GPRT','GPRH']]
E = e.join(g).dropna()
print("\nSpearman 1985-:", E.corr(method='spearman').round(2).loc[['NATSEC','EPU','TRADE'], ['NATSEC','EPU','TRADE','GPR','GPRA','GPRT','GPRH']].to_string())
for col in ('NATSEC',):
    s = E[col]; top = s[s > s.quantile(.97)].index
    print("  EPUNATSEC topp 3 %-månader:", ', '.join(str(x.to_period('M')) for x in top))
    s2 = E.GPR; top2 = s2[s2 > s2.quantile(.97)].index
    print("  GPR (månad) topp 3 %-månader:", ', '.join(str(x.to_period('M')) for x in top2), "; gemensamma:", len(set(top)&set(top2)))
    s3 = E.TRADE; top3 = s3[s3 > s3.quantile(.97)].index; print("  EPUTRADE topp 3 % gemensamma med EPUNATSEC:", len(set(top)&set(top3)), [str(x.to_period('M')) for x in set(top)&set(top3)])
# GPR: överlapp med handel? andel GPR-topp-månader 2018-19, 2025 (F-perioder)
print("\nGPR-månader 2018-2019/2025 över p90 (1985-):", [str(x.to_period('M')) for x in E.index[(E.GPR>E.GPR.quantile(.9)) & (E.index.year.isin([2018,2019,2025]))]])
# NVIX War
n = pd.read_excel(f"{D}/nvix_and_categories_timeseries_mar2016.xlsx"); print("\nNVIX kolumner", list(n.columns), n.iloc[:,0].min(), n.iloc[:,0].max())
