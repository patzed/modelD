import csv,sys,os,hashlib
d=sys.argv[1]
for f in sorted(os.listdir(d)):
    if not f.endswith('.csv'): continue
    p=os.path.join(d,f); rows=list(csv.reader(open(p)))[1:]
    v=[r for r in rows if r[1] not in ('','.')]
    h=hashlib.sha256(open(p,'rb').read()).hexdigest()
    print(f"{f[:-4]}\t{v[0][0]}\t{v[-1][0]}\t{len(v)}\t{len(rows)-len(v)}\t{h}")
