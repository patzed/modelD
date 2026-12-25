# Engångssteg: läser RData (kräver pyreadr) och skriver små csv-filer i raw/. Ändrar ingenting i V-Dem-mappen.
import os, pyreadr, pandas as pd
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'raw')
v=list(pyreadr.read_r('/home/user/vdeminstitute/vdemdata/data/vdem.RData').values())[0]; v['year']=v.year.astype(int)
u=v[(v.country_text_id=='USA')&(v.year>=1960)][['year','v2x_polyarchy','v2x_polyarchy_codelow','v2x_polyarchy_codehigh','v2x_libdem','v2x_rule','e_fh_rol','e_wbgi_rle']]
u.to_csv(os.path.join(B,'vdem16_usa_urval.csv'),index=False)
v[v.year>=1955][['country_text_id','year','v2x_polyarchy','v2x_regime']].sort_values(['country_text_id','year']).to_csv(os.path.join(B,'vdem16_polyarchy_alla_lander.csv'),index=False)
a=list(pyreadr.read_r(os.path.join(B,'github','farr_aaer_dates.RData')).values())[0]; a['aaer_desc']=a.aaer_desc.str.replace('\n',' | ',regex=False); a.to_csv(os.path.join(B,'farr_aaer_dates.csv'),index=False)
print(u.shape,a.shape)
