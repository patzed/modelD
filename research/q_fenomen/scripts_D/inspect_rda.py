import sys, os, pyreadr, hashlib
for p in sys.argv[1:]:
    r = pyreadr.read_r(p)
    for k, df in r.items():
        print("===", os.path.basename(p), k, df.shape, hashlib.sha256(open(p,'rb').read()).hexdigest())
        print("cols:", list(df.columns))
        print(df.head(3).to_string()[:1200]); print(df.tail(3).to_string()[:1200])
        for c in df.columns:
            if 'year' in c.lower() or c.lower() in ('styear','endyear','year'):
                print(f"  {c}: min={df[c].min()} max={df[c].max()}")
