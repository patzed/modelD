import csv,sys,collections
f=sys.argv[1]
r=csv.DictReader(open(f))
cols=r.fieldnames[2:]
cov=collections.defaultdict(list)
for row in r:
    if row['country_name']!='United States': continue
    y=int(row['year'][:4])
    for c in cols:
        if row[c] not in ('',None): cov[c].append(y)
for c in cols:
    if cov[c]:
        ys=sorted(cov[c]); 
        n1870=sum(1 for y in ys if y<=1913)
        print(f"{c:28s} {ys[0]}-{ys[-1]} n={len(ys)} gaps={ (ys[-1]-ys[0]+1)-len(ys)}")
