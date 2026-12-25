"""Inspektera nedladdade D-filer (kolumner, första/sista datum, frekvens). Kör: python3 -I inspect_D.py <data/D>"""
import sys, os, hashlib, zipfile
import pandas as pd
D = sys.argv[1]

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def summarize(name, df, datecol):
    d = pd.to_datetime(df[datecol], errors='coerce')
    print(f"  rows={len(df)} first={d.min()} last={d.max()} NaT={d.isna().sum()}")
    if d.notna().sum() > 2:
        print(f"  median step days={d.dropna().sort_values().diff().dt.days.median()}")

for fn in sorted(os.listdir(D)):
    p = os.path.join(D, fn)
    if os.path.isdir(p):
        continue
    print(f"=== {fn}  sha256={sha(p)}  bytes={os.path.getsize(p)}")
    try:
        if fn.endswith('.csv'):
            df = pd.read_csv(p); print("  cols:", list(df.columns)); summarize(fn, df, df.columns[0])
        elif fn.endswith('.xls') or fn.endswith('.xlsx'):
            x = pd.ExcelFile(p)
            for s in x.sheet_names:
                df = x.parse(s)
                print(f"  sheet={s} shape={df.shape}")
                print("  cols:", [str(c) for c in df.columns][:60])
                dc = [c for c in df.columns if str(c).lower() in ('date', 'month', 'day', 'month_')]
                if dc:
                    summarize(fn, df, dc[0])
                print(df.head(3).to_string()[:1500]); print(df.tail(3).to_string()[:1500])
        elif fn.endswith('.zip'):
            with zipfile.ZipFile(p) as z:
                for i in z.infolist()[:40]:
                    print("  ", i.filename, i.file_size)
    except Exception as e:
        print("  ERROR", e)
