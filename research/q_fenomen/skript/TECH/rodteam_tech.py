# Rödteam TECH: läckage-, PIT-, cirkularitets- och dubbelräkningskontroller. Inga tester mot krisfönster/avkastning.
import sys, numpy as np, pandas as pd
D='/home/user/modelD/research/q_fenomen/data/TECH/'
def fred(i):
    s=pd.read_csv(D+'fred/'+i+'.csv',index_col=0,parse_dates=True).iloc[:,0]
    return pd.to_numeric(s,errors='coerce').dropna()
def ann(s,how='mean'): return getattr(s.groupby(s.index.year),how)()
chat=pd.read_csv(D+'chat/historical-adoption-of-technology.csv',low_memory=False)
us=chat[chat.country_name=='United States'].copy(); us=us.apply(lambda c: pd.to_numeric(c,errors='coerce') if c.name not in ('country_name','year') else c); us['year']=us.year.astype(str).str[:4].astype(int); us=us.set_index('year')
P=lambda *a: print(*a)
P('=== 1. Järnväg: överlevnadsurval A02F2A (byggda, i drift 1880) vs A02082 (Poor 1912 ökning) vs CHAT railline-diff')
a=ann(fred('A02F2AUSA374NNBR'),'sum'); b=ann(fred('A02082USA374NNBR'),'sum')
rl=us['railline'].dropna(); drl=rl.diff()
df=pd.concat([a.rename('built'),b.rename('poor'),rl.rename('chat_km'),(drl/1.609).rename('chat_dmil')],axis=1)
P(df.loc[1865:1885].round(0).to_string())
for lo,hi in [(1831,1869),(1870,1879),(1880,1911)]:
    x=df.loc[lo:hi]; P(f'{lo}-{hi}: sum built={x.built.sum():.0f} poor={x.poor.sum():.0f} ratio={x.built.sum()/x.poor.sum():.3f}  corr(levels)={x.built.corr(x.poor):.3f}  corr(chat_dmil,built)={x.chat_dmil.corr(x.built):.3f} corr(chat_dmil,poor)={x.chat_dmil.corr(x.poor):.3f}')
# CHAT km vs kumulativ Poor
cp=b.cumsum(); x=pd.concat([rl,cp],axis=1).dropna(); P('CHAT railline km / kumulativ Poor-mil (urval):'); P((x.iloc[:,0]/x.iloc[:,1]).loc[[1835,1850,1870,1880,1890,1900,1910]].round(3).to_string())
P('\n=== 2. CHAT: radiodatafel och teknikurval')
r=us['radio'].dropna(); P('radio, år med värde före 1938:', len(r.loc[:1937]), 'varav >0:', int((r.loc[:1937]>0).sum()), ' första >0:', r[r>0].index.min()); P(r.loc[1920:1945].to_string())
for c in ['elecprod','telephone','vehicle_car','tv','computer','internetuser','railline','cellphone']:
    s=us[c].dropna(); miss=[y for y in range(s.index.min(),s.index.max()+1) if y not in s.index]
    P(f'{c:13s} {s.index.min()}-{s.index.max()} n={len(s)} saknade år={miss[:20]}')
P('\n=== 3. Delat underlag: CHAT elecprod vs NBER M01128 (kWh), CHAT vehicle_car vs NBER bilproduktion')
el=ann(fred('M01128USM247NNBR'),'sum'); x=pd.concat([us['elecprod'],el],axis=1).dropna(); x.columns=['chat','nber']
P(x.assign(ratio=x.chat/x.nber).round(3).to_string()); P('corr nivå',x.corr().iloc[0,1].round(4),' corr dlog', np.log(x).diff().corr().iloc[0,1].round(4))
car=ann(fred('M0107AUSM543NNBR'),'sum'); x=pd.concat([us['vehicle_car'],car],axis=1).dropna(); x.columns=['chat_stock','prod']
x['dstock']=x.chat_stock.diff(); P('corr(dstock CHAT, NBER produktion) 1914-1941:', x.loc[1914:1941][['dstock','prod']].corr().iloc[0,1].round(3))
P('\n=== 4. BEA vs G.17 vs konjunktur (år-över-år, kvartal)')
q=lambda s: s.resample('QS').mean()
Y=fred('Y034RA3Q086SBEA'); Yn=fred('Y034RC1Q027SBEA'); E=fred('Y033RC1Q027SBEA'); G=fred('GDP'); A679=fred('A679RC1Q027SBEA')
H=q(fred('IPHITEK2S')); S=q(fred('IPG3344S')); I=q(fred('INDPRO')); M=q(fred('PRMFGCONS'))
yoy=lambda s: np.log(s).diff(4)
T=pd.concat({'Y034real':yoy(Y),'Y034nom':yoy(Yn),'HITEK':yoy(H),'SEMI':yoy(S),'INDPRO':yoy(I),'GDPnom':yoy(G),'PRMFG':yoy(M),
 'Y034/GDP':yoy(Yn/G),'Y034/utrust':yoy(Yn/E),'HITEK/INDPRO':yoy(H/I),'PRMFG/GDP':yoy(M/G)},axis=1)
for lo,hi in [('1948','2026'),('1968','1999'),('2000','2026')]:
    P(f'-- yoy-korrelationer {lo}-{hi}'); P(T.loc[lo:hi].corr().loc[['Y034real','Y034nom','HITEK','SEMI','PRMFG','Y034/GDP','Y034/utrust','HITEK/INDPRO','PRMFG/GDP'],['INDPRO','GDPnom','Y034real','HITEK']].round(2).to_string())
# Nivå-andelar mot konjunktur: andel GDP vs INDPRO yoy
P('\n=== 5. Föreslagen regel (kvintil av egen expanderande yoy-historia + nivå>=95% av tidigare max), aktiveringsgrad och överlapp med allmän högkonjunktur')
def rule(s,lag,minobs=20):
    g=np.log(s).diff(lag); out=pd.Series(np.nan,index=s.index)
    for k,t in enumerate(s.index):
        gh=g.loc[:t].dropna()
        if len(gh)<minobs: continue
        q80=gh.quantile(0.8); prevmax=s.loc[:t].iloc[:-1].max() if k>0 else np.nan
        out[t]=float(g[t]>=q80 and s[t]>=0.95*prevmax)
    return out
Iy=yoy(I); Itop=pd.Series(np.nan,index=Iy.index)
for t in Iy.dropna().index:
    h=Iy.loc[:t].dropna(); Itop[t]=float(Iy[t]>=h.quantile(0.6)) if len(h)>=20 else np.nan
for name,s in [('Y034real',Y),('Y034/GDP (nom)',Yn/G),('Y034/utrustning',Yn/E),('HITEK',H),('HITEK/INDPRO',H/I),('SEMI',S),('PRMFG',M.dropna()),('PRMFG/GDP',(M/G).dropna()),('INDPRO (kontroll)',I)]:
    f=rule(s.dropna(),4); z=pd.concat([f,Itop],axis=1).dropna(); z.columns=['f','ib']
    rate=f.dropna().mean(); p_ib=z.ib[z.f==1].mean() if (z.f==1).any() else np.nan
    P(f'{name:18s} n={f.notna().sum():3d} aktiv={rate:.2f}  P(INDPRO-yoy>=egen 60-pct | aktiv)={p_ib:.2f}  basnivå={z.ib.mean():.2f}  phi={z.f.corr(z.ib):.2f}')
# vilka år aktiv för huvudkandidaterna
for name,s in [('Y034real',Y),('Y034/utrustning',Yn/E),('HITEK/INDPRO',H/I)]:
    f=rule(s.dropna(),4); yrs=sorted(set(f[f==1].index.year)); P(name,'aktiva år:',yrs)
P('\n=== 6. Hedonik: realt Y034 vs nominellt, HITEK real tillväxt')
P('median yoy Y034real-Y034nom 1985-2005:', round((T.Y034real-T.Y034nom).loc['1985':'2005'].median(),3), ' HITEK medel yoy 1990-2005', round(T.HITEK.loc['1990':'2005'].mean(),3))
P('HITEK andel av INDPRO, nivå index (1967=1):'); hr=(H/I); hr=hr/hr.dropna().iloc[0]; P(hr.resample('YS').mean().loc[['1970','1980','1990','2000','2005','2010','2020','2026']].round(2).to_string())
P('\n=== 7. Järnväg/telefon (år) vs allmän aktivitet')
ga=ann(fred('GDPA'),'mean'); ind_a=ann(I,'mean')
tel=ann(fred('A0234BUSA398NNBR'),'sum'); x=pd.concat([np.log(tel).diff(),np.log(ind_a).diff()],axis=1).dropna(); P('AT&T bygginvestering dlog vs INDPRO dlog 1920-36 corr:', x.corr().iloc[0,1].round(2), 'n=',len(x))
x=pd.concat([np.log(car).diff(),np.log(ind_a).diff()],axis=1).dropna(); P('Bilproduktion dlog vs INDPRO dlog 1920-41 corr:', x.corr().iloc[0,1].round(2), 'n=',len(x))
x=pd.concat([np.log(el).diff(),np.log(ind_a).diff()],axis=1).dropna(); P('Elproduktion dlog vs INDPRO dlog 1920-38 corr:', x.corr().iloc[0,1].round(2), 'n=',len(x))
elm=fred('M01128USM247NNBR'); carm=fred('M0107AUSM543NNBR'); Im=fred('INDPRO')
for nm,s in [('el',elm),('bil',carm)]:
    x=pd.concat([np.log(s).diff(12),np.log(Im).diff(12)],axis=1).dropna(); P(f'{nm} månad yoy vs INDPRO yoy corr: {x.corr().iloc[0,1]:.2f} n={len(x)}')
P('\n=== 8. HATCH återanvänder CHAT?')
h=pd.read_csv(D+'hatch/hatch_v1.5.csv',low_memory=False); hu=h[h['Country Name']=='United States']
P(hu['Data Source'].value_counts().head(10).to_string())
P('\n=== 9. Patent')
for i in ['PATENTALLALLUTILITY','PATENTUSALLTOTAL']:
    s=fred(i); P(i,s.index.year.min(),s.index.year.max(),len(s))
P('\n=== 10. Tillägg')
def flowrule(s,minobs=20):
    out=pd.Series(np.nan,index=s.index)
    for k,t in enumerate(s.index):
        h=s.loc[:t]
        if len(h)<minobs: continue
        out[t]=float(s[t]>=h.quantile(0.8) and s[t]>=0.95*h.iloc[:-1].max())
    return out
fa=flowrule(a.loc[1830:1911]); fb=flowrule(b.loc[1831:1911])
z=pd.concat([fa,fb],axis=1).dropna(); z.columns=['built','poor']
P('Järnväg flödesregel aktiva år built:',list(z.index[z.built==1]),' poor:',list(z.index[z.poor==1]),' oenighet 1870-79:',list(z.loc[1870:1879].index[z.loc[1870:1879].built!=z.loc[1870:1879].poor]))
# partiell korrelation Y034real ~ HITEK | INDPRO
x=T[['Y034real','HITEK','INDPRO']].dropna()
def res(y,xx): b=np.polyfit(xx,y,1); return y-np.polyval(b,xx)
P('partiell corr(Y034real,HITEK | INDPRO) 1968-2026:', round(np.corrcoef(res(x.Y034real,x.INDPRO),res(x.HITEK,x.INDPRO))[0,1],2), ' rå:',round(x.Y034real.corr(x.HITEK),2))
x=T[['Y034/utrust','HITEK/INDPRO']].dropna(); P('corr(Y034/utrust yoy, HITEK/INDPRO yoy):', round(x.corr().iloc[0,1],2))
for lo,hi in [('1968','1999'),('2000','2026')]:
    x=T[['Y034real','HITEK']].loc[lo:hi].dropna(); P(f'corr Y034real-HITEK {lo}-{hi}: {x.corr().iloc[0,1]:.2f}')
fH=rule(H.dropna(),4); P('HITEK aktiv efter 2004:', int(fH.loc['2005':].sum()), 'av', int(fH.loc['2005':].notna().sum()), ' HITEK yoy medel 2005-26:', round(T.HITEK.loc['2005':].mean(),3), ' 80-pct expanderande vid 2026Q3:', round(T.HITEK.loc[:'2026-07'].dropna().quantile(.8),3), ' senaste yoy:', round(T.HITEK.dropna().iloc[-1],3))
# rullande 20-års fönster som alternativ
def rule_roll(s,lag,win):
    g=np.log(s).diff(lag); out=pd.Series(np.nan,index=s.index)
    for k,t in enumerate(s.index):
        gh=g.loc[:t].dropna().iloc[-win:]
        if len(gh)<win: continue
        out[t]=float(g[t]>=gh.quantile(0.8) and s[t]>=0.95*s.loc[:t].iloc[:-1].max())
    return out
fr=rule_roll(H.dropna(),4,80); P('HITEK rullande 20 år aktiva år:',sorted(set(fr[fr==1].index.year)))
fm=rule(M.dropna(),4); P('PRMFG aktiva år:',sorted(set(fm[fm==1].index.year)))
fY=rule(Yn.dropna()/G,4); P('Y034/GDP aktiva år:',sorted(set(fY[fY==1].index.year)))
for t in ['Microcomputers','Household Internet','Smartphone','Social media']:
    sub=hu[hu['Technology Name'].astype(str).str.contains(t,case=False)]
    yrs=[c for c in h.columns if c.isdigit()]
    for _,r_ in sub.iterrows():
        v=pd.to_numeric(r_[yrs],errors='coerce').dropna(); P(f'HATCH {r_["Technology Name"][:30]} | {r_["Data Source"]} | n={len(v)} {v.index.min()}-{v.index.max()}')
