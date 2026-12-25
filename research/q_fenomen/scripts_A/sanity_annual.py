"""Sanitetskontroll (inte test): årlig råa dödstal Norge (HMD) och US influensa+pneumoni (NCHS), kvot mot föregående 5 års median."""
import sys, statistics as st, csv, collections
d=sys.argv[1]
def rd(p):
    out=collections.defaultdict(float)
    for line in open(p).read().splitlines()[3:]:
        f=line.split()
        if len(f)==5: out[int(f[0])]+=float(f[4])
    return out
D=rd(d+"/hmd_norway/Deaths_1x1.txt"); P=rd(d+"/hmd_norway/Population.txt")
cdr={y:1000*D[y]/P[y] for y in D if P.get(y)}
ys=sorted(cdr); r={y:cdr[y]/st.median([cdr[k] for k in range(y-5,y)]) for y in ys if y-5 in cdr}
print("Norge CDR år med kvot>=1.08:", [(y,round(r[y],3)) for y in sorted(r) if r[y]>=1.08])
print("Norge pandemiår:", [(y,round(r.get(y,0),3)) for y in (1889,1890,1891,1918,1919,1957,1958,1968,1969,2020,2021,2022)])
U={int(x["year"]):float(x["age_adjusted_death_rate_per_100000"]) for x in csv.DictReader(open(d+"/us_hist_mortality/major-causes.csv")) if x["cause"]=="Influenza and Pneumonia" and x["age_adjusted_death_rate_per_100000"]}
ru={y:U[y]/st.median([U[k] for k in range(y-5,y)]) for y in sorted(U) if all(k in U for k in range(y-5,y))}
print("US I&P kvot>=1.15:", [(y,round(ru[y],2)) for y in sorted(ru) if ru[y]>=1.15]); print("US år", min(U), max(U))
