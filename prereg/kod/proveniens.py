# Proveniensundersökning 1973–79 (beskrivande, ingen dom). Kör: python3 -I proveniens.py <scratchpad>
import json,sys
S=sys.argv[1]
J=json.load(open(S+'/lakning_res.json'));P=json.load(open(S+'/prov.json'))
BT=json.load(open('/home/user/modelD/lib/backtest.json'))
BM=J['BM'];res=J['res'];sig=P['sig'];ret=P['ret']
A=['EQ','BOND','CREDIT','GOLD','CASH']
def key(al):return (tuple(sorted(al['w'].items())),al['lev'])
def short(al):return '+'.join(sorted(al['w']))+('' if al['lev']==1 else ' ×1,5')
def stratret(alloc_list,months_):
    out=[];prev={}
    for al,m in zip(alloc_list,months_):
        w=al['w'];lev=al['lev'];to=sum(abs(w.get(a,0)-prev.get(a,0)) for a in A)/2
        tb=ret[m]['CASH']*1200
        out.append(lev*sum(x*ret[m][a] for a,x in w.items())-(lev-1)*(tb/1200+0.01/12)-0.001*to*lev);prev=w
    return out
def lev(r):
    v=[1.0]
    for x in r:v.append(v[-1]*(1+x))
    return v
def cagr(r):v=lev(r);return v[-1]**(12/len(r))-1
def w36(r):v=lev(r);return min(v[i+36]/v[i]-1 for i in range(len(v)-36))
def es12(r):
    v=lev(r);s=sorted(v[i+12]/v[i]-1 for i in range(len(v)-12));n=max(1,int(len(s)*0.05));return sum(s[:n])/n
def maxdd(v):
    pk=v[0];d=0
    for x in v:pk=max(pk,x);d=min(d,x/pk-1)
    return d
# krasch-fönster exakt som eval.py
spx=J['spx'];SV=lev(spx)
CR=[('1973–74','1973-01','1975-06'),('1987','1987-01','1988-06'),('2000–02','2000-01','2003-06'),('2007–09','2007-01','2009-12'),('2020','2019-12','2020-12')]
W=[]
for n,a,b in CR:
    i=BM.index(a);j=BM.index(b)+1;seg=range(i,j+1);p=max(seg[:-1],key=lambda t:SV[t]);t=min(range(p,j+1),key=lambda t:SV[t]);W.append((n,p,t))
def crash(r):v=lev(r);return {n:maxdd(v[p:t+1]) for n,p,t in W}
j24=BM.index('2024-12')+1
oldR=[BT['D'][i]/(BT['D'][i-1] if i else 1)-1 for i in range(len(BM))]
oldAl=[BT['alloc'][m] for m in BM]
H=res['H']
hyb=stratret(oldAl,BM)   # gamla allokeringar, dagens avkastningsserier
def row(lbl,r):
    r=r[:j24];c=crash(r)
    return f"| {lbl} | {cagr(r)*100:.2f} | {w36(r)*100:.1f} | {es12(r)*100:.1f} | "+' | '.join(f"{c[n]*100:.1f}" for n,_,_ in W)+' |'
print('## A. Nyckeltal 1973–2024\n')
print('| Serie | CAGR % | worst36 % | es12 % | '+' | '.join(n for n,_,_ in W)+' |');print('|'+'---|'*9)
print(row('H, dagens data (domens kontroll)',H['r']))
print(row('backtest.json (gammal dataversion)',oldR))
print(row('Gamla allokeringar, dagens avkastningar',hyb))
print(row('V1, dagens data',res['V1']['r']));print(row('V2, dagens data',res['V2']['r']))
# B. avvikande månader
print('\n## B. Månader där H (dagens data) och backtest.json har olika allokering\n')
print('| Månad | backtest.json | H i dag | Fas (datamånad) | Flaggor i dag | Förväntad avkastning i dag, rangordnad | Marginal 2:a–3:e (pp) |');print('|---|---|---|---|---|---|---|')
diff=[i for i,m in enumerate(BM) if key(oldAl[i])!=key(H['al'][i])]
for i in diff:
    m=BM[i];s=sig[m];rk=s['rank'];er=s['er']
    marg=er[rk[1]]-er[rk[2]] if len(rk)>2 else float('nan')
    fl=','.join(a for a in A if s['flag'][a]) or '–'
    print(f"| {m} | {short(oldAl[i])} | {short(H['al'][i])} | {s['phase']} | {fl} | "+', '.join(f"{a} {er[a]:.2f}" for a in rk)+f" | {marg:.2f} |")
# C. avkastningsbidrag per månad 1973–79: gamla minus hybrid (= avkastningsserier), hybrid minus H (= allokering)
print('\n## C. Uppdelning av skillnaden i ackumulerad avkastning, 1973-01 till 1979-12\n')
i0=0;i1=BM.index('1979-12')+1
import math
L=lambda r:math.prod(1+x for x in r)
o,h,c=L(oldR[i0:i1]),L(hyb[i0:i1]),L(H['r'][i0:i1])
print(f"- backtest.json: {(o-1)*100:+.1f} %\n- Gamla allokeringar, dagens avkastningar: {(h-1)*100:+.1f} %\n- H, dagens data: {(c-1)*100:+.1f} %")
print(f"- Allokeringseffekt (H i dag mot gamla allokeringar, samma avkastningar): {(c/h-1)*100:+.1f} %")
print(f"- Avkastningsserieeffekt (samma allokeringar, gammal mot dagens avkastning): {(o/h-1)*100:+.1f} %")
big=sorted(((abs(oldR[i]-hyb[i]),BM[i],oldR[i],hyb[i],short(oldAl[i])) for i in range(i0,i1)),reverse=True)[:8]
print('\nStörsta månadsavvikelserna mellan gammal avkastning och dagens avkastning med samma allokering:\n')
print('| Månad | Allokering | backtest.json % | Dagens serier % | Skillnad pp |');print('|---|---|---|---|---|')
for d,m,a,b,s in big:print(f"| {m} | {s} | {a*100:.2f} | {b*100:.2f} | {(a-b)*100:+.2f} |")
# D. var skiljer V1/V2 från H 1973–79, och är det samma månader som B?
print('\n## D. Månader 1973–79 där V1 eller V2 har en annan allokering än H (dagens data)\n')
print('| Månad | H | V1 | V2 | backtest.json | Fas H / V2 (datamånad) | I lista B |');print('|---|---|---|---|---|---|---|')
for i in range(i0,i1):
    m=BM[i];a,b,c=H['al'][i],res['V1']['al'][i],res['V2']['al'][i]
    if key(a)!=key(b) or key(a)!=key(c):
        dm=sig[m]['dataMonth']
        print(f"| {m} | {short(a)} | {short(b)} | {short(c)} | {short(oldAl[i])} | {res['H']['ph'][dm]} / {res['V2']['ph'][dm]} | {'ja' if i in diff else 'nej'} |")
# E. Approximation: V på gammal dataversion = gammal avkastning där V och H (i dag) har samma allokering, annars V:s avkastning i dag
print('\n## E. Approximation: V1 och V2 på den gamla dataversionen\n')
print('Där V har samma allokering som H i dag används backtest.json:s avkastning; annars V:s egen avkastning med dagens serier.\n')
print('| Serie | CAGR % | worst36 % | es12 % | '+' | '.join(n for n,_,_ in W)+' |');print('|'+'---|'*9)
print(row('H, gammal dataversion (backtest.json)',oldR))
for v in ['V1','V2']:
    ap=[oldR[i] if key(res[v]['al'][i])==key(H['al'][i]) else res[v]['r'][i] for i in range(len(BM))]
    print(row(f'{v}, approximation gammal version',ap))
# F. guld
print('\n## F. Guldserien 1971–1980 (eco3min), för jämförelse mot källa\n')
g=P['gold'];print(', '.join(f"{m} {g[m]}" for m in sorted(g) if m[5:] in ('01','07')))
