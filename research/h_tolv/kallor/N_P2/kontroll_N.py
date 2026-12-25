# Kontroll av N-dosens antaganden. Bara källornas egna datum, inget utfall (BNP, börs, kriser) används.
# 1) Stämmer "avslöjandeår = sista felredovisade räkenskapsåret + 1"? Mot 8-K punkt 4.02 (bara träffar som verkligen har koden 4.02).
# 2) Till vilket avslöjandeår är listan i praktiken komplett? Mot fördröjningen från avslöjandeår till SEC:s beslut (AAER-datum).
import os, json, pandas as pd, numpy as np
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'raw')
j=pd.read_csv(os.path.join(B,'github','jarfraud_AAER_firm_year.csv')); j.columns=[c.strip() for c in j.columns]
fall=j.groupby(['CIK','P_AAER']).YEARA.max().reset_index(name='s')
rader=[]; fel=0; ok=0
for l in open(os.path.join(B,'edgar','A_402_alla.jsonl')):
    r=json.loads(l); t=r['traffar']; akta=[x for x in t if '4.02' in (x['items'] or [])]
    if t and len(akta)<0.5*len(t): fel+=1
    else: ok+=1
    rader+=[(int(c),x['fil']) for x in akta for c in (x['cik'] or [])]
print('EDGAR-månader med rätt kod:',ok,'månader där servern svarade med andra koder:',fel)
e=pd.DataFrame(rader,columns=['CIK','dat']).drop_duplicates(); e['dat']=pd.to_datetime(e.dat)
n=fall[(fall.s>=2004)&(fall.s<=2010)]; m=n.merge(e,on='CIK'); m['d']=(m.dat-pd.to_datetime(m.s.astype(str)+'-12-31')).dt.days/365.25
d=m[(m.d>-1.01)&(m.d<4)].groupby(['CIK','P_AAER']).d.min()
print('1) fall med sista felredovisade år 2004-2010:',len(n),'varav med äkta 4.02 i närheten:',len(d),'| median år efter sista felredovisade årets slut:',round(d.median(),2),'| nästa kalenderår:',round(((d>0)&(d<=1)).mean(),2),'samma år:',round((d<=0).mean(),2),'senare:',round((d>1).mean(),2))
a=pd.read_csv(os.path.join(B,'farr_aaer_dates.csv')); a['nr']=a.aaer_num.str.extract(r'(\d+)').astype(float); a['dat']=pd.to_datetime(a.aaer_date,errors='coerce')
k=a.dropna(subset=['dat','nr']).drop_duplicates('nr').set_index('nr').dat; fall['aaer']=fall.P_AAER.map(k)
g=fall[(fall.s>=1998)&(fall.s<=2008)&fall.aaer.notna()]; lagg=(g.aaer-pd.to_datetime((g.s+1).astype(str)+'-01-01')).dt.days/365.25
q95=lagg.quantile(.95); print('2) fall 1998-2008 med datum:',len(g),'| fördröjning från avslöjandeårets början till AAER: median',round(lagg.median(),2),'år, 95 %-kvantil',round(q95,2),'år')
SLUT=pd.Timestamp('2016-09-30')   # så långt är databasen fullständig enligt listans egen README; därefter handplockade fall
fore=((fall.aaer>SLUT-pd.DateOffset(months=27))&(fall.aaer<=SLUT)).sum(); efter=(fall.aaer>SLUT).sum()
a_fore=((k>SLUT-pd.DateOffset(months=27))&(k<=SLUT)).sum(); a_efter=((k>SLUT)&(k<='2018-12-31')).sum()
print('   fall i listan på 27 månader före och efter 2016-09-30:',fore,efter,'| alla SEC-beslut samma tider:',a_fore,a_efter,'| andel:',round(fore/a_fore,2),round(efter/a_efter,2))
print('   komplett till minst 95 % för avslöjandeår till och med',int(np.floor(2016.75-q95)),'| handplockade fall som ingår i dosen:',int(((fall.aaer>SLUT)&(fall.s+1<=2011)).sum()))
