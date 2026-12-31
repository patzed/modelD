"""Sparar femminuterskurser för börsindexen. Yahoo behåller bara 60 dagar, så det här körs varje månad och läggs till det gamla.
python3 -I hamta_5m.py <mapp>      skriver <mapp>/fem_<datum>.csv.gz (index, tid i UTC, stängning) och <mapp>/rv5_<datum>.csv (daglig varians)"""
import sys, json, time, math, gzip, os, urllib.request, urllib.parse, datetime as dt, concurrent.futures as cf
INDEX = '^GSPC ^NDX ^IXIC ^DJI ^RUT ^GDAXI ^FTSE ^FCHI ^SSMI ^AEX ^IBEX ^STOXX50E ^BFX ^ATX FTSEMIB.MI ^OMX ^OMXSPI ^OMXC25 ^OMXH25 ^N225 ^HSI ^KS11 ^AXJO ^AORD ^BSESN ^NSEI ^STI ^TWII 000001.SS ^GSPTSE ^BVSP ^MXX ^VIX'.split()
def h(s):
    u = 'https://query1.finance.yahoo.com/v8/finance/chart/%s?interval=5m&range=60d' % urllib.parse.quote(s)
    for k in range(4):
        try:
            r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; research-script)'}), timeout=60).read())['chart']['result'][0]
            return s, r['meta'].get('gmtoffset', 0), [(t, c) for t, c in zip(r.get('timestamp', []), r['indicators']['quote'][0].get('close', [])) if c]
        except Exception as e: fel = repr(e)[:100]; time.sleep(2 * (k + 1))
    return s, 0, fel
if __name__ == '__main__':
    ut = sys.argv[1]; os.makedirs(ut, exist_ok=True); idag = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%d'); rv = []
    with cf.ThreadPoolExecutor(3) as ex, gzip.open(f'{ut}/fem_{idag}.csv.gz', 'wt') as f:
        f.write('index,utc,kurs\n')
        for s, off, rad in ex.map(h, INDEX):
            if isinstance(rad, str): print('SAKNAS', s, rad); continue
            dag = {}
            for t, c in rad: f.write(f'{s},{t},{c:.6g}\n'); dag.setdefault((dt.datetime(1970, 1, 1) + dt.timedelta(seconds=t + off)).date(), []).append(c)
            for d, x in sorted(dag.items()):
                if len(x) >= 30: rv.append(f"{s},{d},{sum(math.log(b / a) ** 2 for a, b in zip(x, x[1:])):.6e},{len(x)}")
            print(s, len(rad), 'kurser', len(dag), 'dagar')
    open(f'{ut}/rv5_{idag}.csv', 'w').write('index,datum,rv5,antal\n' + '\n'.join(rv) + '\n'); print('dagsmått', len(rv))
