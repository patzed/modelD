import json,random
J=json.load(open('/tmp/claude-0/s/614994498332/scratchpad/fin_res.json'))
BM=J['BM'];spx=J['spx']
def sl(a,b): i=BM.index(a);j=BM.index(b)+1;return i,j
def lev(r):
    v=[1.0]
    for x in r: v.append(v[-1]*(1+x))
    return v
def cagr(r): v=lev(r);return v[-1]**(12/len(r))-1
def es12(r):
    v=lev(r);s=sorted(v[i+12]/v[i]-1 for i in range(len(v)-12));n=max(1,int(len(s)*0.05));return sum(s[:n])/n if s else float('nan')
def w36(r):
    v=lev(r);return min((v[i+36]/v[i]-1 for i in range(len(v)-36)),default=float('nan'))
def maxdd(v):
    pk=v[0];d=0
    for x in v: pk=max(pk,x);d=min(d,x/pk-1)
    return d
CR=[('1973–74','1973-01','1975-06'),('1987','1987-01','1988-06'),('2000–02','2000-01','2003-06'),('2007–09','2007-01','2009-12'),('2020','2019-12','2020-12')]
SV=lev(spx)
def windows():
    out=[]
    for n,a,b in CR:
        i,j=sl(a,b);seg=range(i,j+1)  # nivåindex i..j (v[i]=start av månad a)
        p=max(seg[:-1],key=lambda t:SV[t]);t=min(range(p,j+1),key=lambda t:SV[t]);out.append((n,p,t))
    return out
W=windows()
def crash(r,i0):
    v=lev(r);res={}
    for n,p,t in W:
        if p>=i0 and t-i0<len(v): res[n]=maxdd(v[p-i0:t-i0+1])
    return res
def boot(rH,rV,months,seed=20261213,N=5000):
    yrs=sorted(set(m[:4] for m in months));by={y:[i for i,m in enumerate(months) if m[:4]==y] for y in yrs}
    rnd=random.Random(seed);le=0;ds=[]
    for _ in range(N):
        idx=[i for y in (rnd.choice(yrs) for _ in yrs) for i in by[y]]
        d=cagr([rV[i] for i in idx])-cagr([rH[i] for i in idx]);ds.append(d);le+=d<=0
    ds.sort();return le/N,ds[int(.05*N)],ds[int(.95*N)]
def period(a,b,label,verdict=True):
    i,j=sl(a,b);ms=BM[i:j];R={k:J['res'][k]['r'][i:j] for k in ['H','V3','V4']}
    print(f'\n=== {label}: {a} – {b} ({j-i} mån) ===')
    st={k:dict(cagr=cagr(R[k]),w36=w36(R[k]),es12=es12(R[k]),cr=crash(R[k],i)) for k in R}
    s=spx[i:j];print(f"S&P 500: CAGR {cagr(s)*100:.2f} %, worst36 {w36(s)*100:.1f} %, es12 {es12(s)*100:.1f} %")
    for k in R: print(f"{k:3}: CAGR {st[k]['cagr']*100:6.2f} %  worst36 {st[k]['w36']*100:6.1f} %  es12 {st[k]['es12']*100:6.1f} %", ('  krascher: '+', '.join(f'{n} {x*100:.1f}' for n,x in st[k]['cr'].items())) if st[k]['cr'] else '')
    pv={}
    for k in ['V3','V4']:
        p,lo,hi=boot(R['H'],R[k],ms);pv[k]=p
        dc=(st[k]['cagr']-st['H']['cagr'])*100;dw=(st[k]['w36']-st['H']['w36'])*100;de=(st[k]['es12']-st['H']['es12'])*100
        crw=max(((st['H']['cr'][n]-st[k]['cr'][n])*100 for n in st[k]['cr']),default=0) if st[k]['cr'] else None
        print(f"{k} mot H: ΔCAGR {dc:+.2f} pp/år (90 % intervall {lo*100:+.2f}; {hi*100:+.2f}), p {p:.4f}, Δworst36 {dw:+.1f} pp, Δes12 {de:+.1f} pp" + (f", största krasch-försämring {crw:+.1f} pp" if crw is not None else ''))
        st[k]['d']=(dc,dw,de,crw)
    if verdict:
        # Holm över familjen V1–V4; V1 och V2 med kända p-värden (RESULTAT_lakning_2026-12-09.md)
        fam={'V1':0.5990,'V2':0.0764,'V3':pv['V3'],'V4':pv['V4']}
        order=sorted(fam,key=lambda k:fam[k]);gates=[0.0125,0.05/3,0.025,0.05];stop=False;passed={}
        for g,k in zip(gates,order):
            ok=(not stop) and fam[k]<=g
            if not ok: stop=True
            passed[k]=(ok,g)
        print('Holm-ordning: '+', '.join(f"{k} p {fam[k]:.4f} mot {passed[k][1]:.4f} {'klarar' if passed[k][0] else 'klarar ej'}" for k in order))
        for k in ['V3','V4']:
            dc,dw,de,crw=st[k]['d']
            prot=dw>=-2.0 and de>=-1.0 and (crw is None or crw<=3.0)
            ok,g=passed[k]
            dom='stöds ej' if (dc<=0 or not prot) else ('stöds' if ok and dc>=0.20 else 'oavgjort')
            print(f"DOM {k}: {dom}  (Holm-gräns {g:.4f}, p {pv[k]:.4f}, skydd {'håller' if prot else 'bryts'})")
period('1973-01','2024-12','DOMPERIOD')
period('1980-01','2024-12','Robusthet',verdict=False)
period('1973-01','1997-12','Delperiod',verdict=False)
period('1998-01','2024-12','Delperiod',verdict=False)
period('2025-01',BM[-1],'Efterhand, ingen dom',verdict=False)
# sekundärt
for k in ['H','V2','V3','V4']:
    ph=J['res'][k]['ph'];ms=[m for m in sorted(ph) if '1973-01'<=m<='2024-12']
    n=sum(ph[m]=='Spricka' for m in ms);ep=sum(1 for a,b in zip(ms,ms[1:]) if ph[b]=='Spricka' and ph[a]!='Spricka')
    eq=sum(1 for m in BM if m<='2024-12' and 'EQ' in J['res'][k]['al'][BM.index(m)]['w'])
    print(f"{k}: mån i Spricka 1973–2024 {n}, episoder {ep}, mån med aktievikt {eq} av {BM.index('2024-12')+1}")
# när kommer aktier tillbaka i nuvarande episod
for k in ['H','V2','V3','V4']:
    al=J['res'][k]['al'];back=[BM[i] for i in range(BM.index('2025-05'),len(BM)) if 'EQ' in al[i]['w']]
    print(k,'aktier tillbaka efter maj 2025:',back[0] if back else 'aldrig', ' antal mån med aktier 2025-05–',BM[-1],':',len(back))

# episoder där V3 eller V4 läker vid annan tidpunkt än H och V2
ev=J['ev'];Y=J['Y']
def hm(rule):return {e['start']:e for e in ev[rule] if 'start' in e}
E={r:hm(r) for r in ['H','V2','V3','V4']}
print('\nEpisoder där V3 eller V4 läker annorlunda än både H och V2 (datamånader):')
print('start | H | V2 | V3 | V4 | Y−Y0 när V2 läker')
for s in sorted(set(E['V3'])|set(E['V4'])):
    h=E['H'].get(s,{}).get('heal','–');v2=E['V2'].get(s,{}).get('heal','–');v3=E['V3'].get(s,{}).get('heal','–');v4=E['V4'].get(s,{}).get('heal','–')
    if (v3 not in (h,v2)) or (v4 not in (h,v2)):
        y=(Y[v2]-E['V2'][s]['Y0']) if s in E['V2'] and v2!='–' else float('nan')
        print(f"{s} | {h} | {v2} | {v3}{' ('+E['V3'][s]['via']+')' if s in E['V3'] else ''} | {v4}{' ('+E['V4'][s]['via']+')' if s in E['V4'] else ''} | {y:+.2f}")
print('\nV2-läkningar via spreadvillkoret, 1955–: start, läkning, Y−Y0 (positiv = villkoret Y ≤ Y0 binder)')
for e in ev['V2']:
    if e.get('via')=='V2': print(e['start'],e['heal'],f"{Y[e['heal']]-e['Y0']:+.2f}")
print('\nV4: sprickor som V3 hade startat men V4 inte startar (första blockerade datamånad per period):')
bl=[e['blockerad'] for e in ev['V4'] if 'blockerad' in e];print(len(bl),'blockerade månader:',', '.join(bl))
# tillagt efter körningen (beskrivande): månader i domperioden där V3 och V2 har olika allokering
print('\nV2≠V3 allokering, domperiod:',[m for i,m in enumerate(BM) if m<='2024-12' and J['res']['V2']['al'][i]!=J['res']['V3']['al'][i]])
