# Beskrivande jämförelse (ej förregistrerad): 50/50 aktier/10-års stat med olika ombalansering. Användning: python jamforelse_5050_ombalansering.py <ff3_daily.csv> <DGS10.csv> <ut.json>
import sys,pandas as pd,numpy as np,json
sys.path.insert(0,'/home/user/modelD/research/murmuration')
from run_murmuration import read_french_daily
ff=read_french_daily(sys.argv[1])
y=pd.read_csv(sys.argv[2]); y.columns=['d','y']; y['d']=pd.to_datetime(y.d); y['y']=pd.to_numeric(y.y,errors='coerce'); y=y.set_index('d').y.dropna()/100
def mdur(r,n=10):
    c=r/2; D=sum(k/2*c*(1+c)**(-k) for k in range(1,2*n+1))+n*(1+c)**(-2*n); return D/(1+c)
def series(start):
    idx=ff.index.intersection(y.index); idx=idx[idx>=pd.Timestamp(start)]
    eq=(ff['Mkt-RF']+ff['RF']).reindex(idx).values.copy(); yy=y.reindex(idx).values
    bd=np.zeros(len(idx))
    for i in range(1,len(idx)):
        dy=yy[i]-yy[i-1]; md=mdur(yy[i-1]); dt=(idx[i]-idx[i-1]).days/365.25
        bd[i]=yy[i-1]*dt-md*dy+0.5*md*md*dy*dy
    eq[0]=0; return idx,eq,bd
def run(S,w=0.5,band=None,cal=None,cost=0.001):
    dates,eq,bd=S; yrs=(dates[-1]-dates[0]).days/365.25
    E,B=w,1-w; vals=[1.0]; trades=0
    for i in range(1,len(dates)):
        E*=1+eq[i]; B*=1+bd[i]; V=E+B; reb=False
        if band is not None and abs(E/V-w)>=band: reb=True
        if cal=='M' and dates[i].month!=dates[i-1].month: reb=True
        if cal=='Y' and dates[i].year!=dates[i-1].year: reb=True
        if reb and w not in (0,1):
            V*=1-cost*abs(E/V-w); E,B=w*V,(1-w)*V; trades+=1
        vals.append(E+B)
    v=np.array(vals); s=pd.Series(v,index=dates); ann=s.resample('YE').last().pct_change().dropna()
    g=lambda yr: f"{ann[ann.index.year==yr].iloc[0]:.1%}" if (ann.index.year==yr).any() else '-'
    return dict(cagr=f"{v[-1]**(1/yrs)-1:.2%}",maxdd=f"{(v/np.maximum.accumulate(v)-1).min():.1%}",vol=f"{np.std(np.diff(np.log(v)))*np.sqrt(252):.1%}",
                worst_yr=f"{ann.idxmin().year} {ann.min():.1%}",y1974=g(1974),y2008=g(2008),y2022=g(2022),trades=trades)
out={}
for start in ['1962-01-03','1973-01-02']:
    S=series(start); print('Från',S[0][0].date(),'till',S[0][-1].date())
    res={'100 % aktier':run(S,1),'100 % 10-års stat':run(S,0),'50/50 aldrig':run(S,.5),'50/50 band 10 pp':run(S,.5,band=.10),'50/50 band 5 pp':run(S,.5,band=.05),
         '50/50 månadsvis':run(S,.5,cal='M'),'50/50 årsvis':run(S,.5,cal='Y'),'60/40 band 10 pp':run(S,.6,band=.10)}
    for k,v in res.items(): print(f"  {k:20s}",v)
    out[start]=res
json.dump(out,open(sys.argv[3],'w'),ensure_ascii=False,indent=1)
b=json.load(open('/home/user/modelD/lib/backtest.json'))
for k in ['D','SPX','6040']:
    v=np.array(b[k]); m=b['months']; s=pd.Series(v,index=pd.PeriodIndex(m,freq='M')); ann=s.groupby(s.index.year).last()/s.groupby(s.index.year).last().shift(1)-1
    print('backtest',k,'maxDD %.1f%%'%(100*(v/np.maximum.accumulate(v)-1).min()),'1974 %.1f%% 2008 %.1f%% 2022 %.1f%%'%(100*ann[1974],100*ann[2008],100*ann[2022]), 'start',m[0],'slut',m[-1])
