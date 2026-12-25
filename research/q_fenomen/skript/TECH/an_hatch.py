import csv,sys
r=csv.reader(open(sys.argv[1])); h=next(r); yrs=h[9:]
rows=[x for x in r if x[3]=='United States']
print(len(rows),'US rows')
for x in rows:
    v=[(yrs[i],x[9+i]) for i in range(len(yrs)) if x[9+i]!='']
    if v: print(f"{x[4][:30]:30s}|{x[5][:28]:28s}|{x[6][:22]:22s}|{x[7][:18]:18s}| {v[0][0]}-{v[-1][0]} n={len(v)}")
