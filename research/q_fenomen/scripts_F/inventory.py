"""Inventering: sha256, kolumner, första/sista datum, antal rader, tomma värden, luckor i datumföljd."""
import hashlib, csv, sys, os, datetime
D=sys.argv[1]
for fn in sorted(os.listdir(D)):
    p=os.path.join(D,fn); h=hashlib.sha256(open(p,'rb').read()).hexdigest()
    if not fn.endswith('.csv'):
        print(f"{fn}\t{h}"); continue
    rows=list(csv.reader(open(p,newline='')))
    hdr=rows[0]; body=rows[1:]
    dcol=1 if fn.startswith('fr_') else 0
    dates=[r[dcol] for r in body]
    empty=sum(1 for r in body for x in r[1:2] if x in ('','.')) if not fn.startswith('fr_') else 0
    # luckor för FRED-serier: hopp större än normalsteget
    gaps=[]
    if not fn.startswith(('fr_','usitc_')):
        ds=[datetime.date.fromisoformat(x) for x in dates]
        steps=[(b-a).days for a,b in zip(ds,ds[1:])]
        if steps:
            med=sorted(steps)[len(steps)//2]
            gaps=[(str(a),str(b)) for a,b,s in zip(ds,ds[1:],steps) if s>med*1.6]
    print(f"{fn}\t{h}\tcols={hdr}\tn={len(body)}\t{dates[0]}..{dates[-1]}\ttomma={empty}\tluckor={gaps[:5]}{'...' if len(gaps)>5 else ''} (antal {len(gaps)})")
