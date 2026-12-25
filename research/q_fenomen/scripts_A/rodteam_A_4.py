"""Rödteam A, del 4: specificitet i veckovis dödlighet (STMF-spegel). Ingen jämförelse mot A_fysisk.
Per land: dödsfall vecka (Sex=b, summa över åldrar), kvot mot median av samma ISO-vecka föregående 5 år.
Räknar per år antal länder med minst 3 veckor över 1,25 -> visar falska positiva utanför pandemier."""
import csv, sys, glob, os, collections, statistics as st
d=sys.argv[1]
hits=collections.defaultdict(list); cover=collections.Counter()
for p in sorted(glob.glob(d+"/stmf_mirror_2021/*stmf.csv")):
    c=os.path.basename(p)[:-8]; W=collections.defaultdict(float)
    rows=[{k.strip():(v or "").strip() for k,v in r.items() if k} for r in csv.DictReader(open(p,encoding="utf-8-sig"))]
    sx="b" if any(r["Sex"]=="b" for r in rows) else None
    for r in rows:
        if (r["Sex"]==sx if sx else r["Sex"] in ("m","f")) and r["Week"].isdigit() and r["Year"].isdigit() and r["Deaths"] not in ("","NA","."):
            W[(int(r["Year"]),int(r["Week"]))]+=float(r["Deaths"])
    ys=sorted({y for y,_ in W})
    for y in ys:
        if not all(any((k,w) in W for w in range(1,53)) for k in range(y-5,y)): continue
        cover[y]+=1; n=0
        for w in range(1,53):
            base=[W[(k,w)] for k in range(y-5,y) if (k,w) in W]
            if (y,w) in W and len(base)==5 and W[(y,w)]>1.25*st.median(base): n+=1
        if n>=3: hits[y].append((c,n))
for y in sorted(cover): print(y,"länder med baslinje:",cover[y],"| länder med >=3 veckor >1,25:",len(hits[y]),sorted(hits[y],key=lambda x:-x[1])[:8])
