"""Dagskurser med oppning, hogsta, lagsta, stangning fran Yahoo Finance. Korning: python3 -I hamta_yahoo.py <utmapp>"""
import sys, json, time, urllib.request, urllib.parse, pathlib, concurrent.futures as cf
UT = pathlib.Path(sys.argv[1]); UT.mkdir(parents=True, exist_ok=True)
SYM = sys.argv[2].split(",") if len(sys.argv) > 2 else """^GSPC ^NDX ^IXIC ^DJI ^RUT ^VIX SPY QQQ ^OMX ^OMXSPI ^GDAXI ^FTSE ^FCHI ^SSMI ^AEX ^IBEX ^STOXX50E ^BFX ^ATX FTSEMIB.MI
^OMXC25 ^OMXH25 ^OSEAX ^N225 ^HSI ^KS11 ^AXJO ^AORD ^BSESN ^NSEI ^STI ^TWII 000001.SS ^GSPTSE ^BVSP ^MXX ^MERV ^VXN ^VIX3M ^VVIX ^SKEW IVE""".split()
def h(s):
    u = 'https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=-2208988800&period2=%d&interval=1d&events=div%%2Csplits' % (urllib.parse.quote(s), int(time.time()))
    for k in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; research-script)'}), timeout=60).read()
            d = json.loads(r); res = d['chart']['result'][0]; n = len(res.get('timestamp', []))
            (UT / (s.replace('^', '_') + '.json')).write_bytes(r); return s, n, res['meta'].get('exchangeTimezoneName')
        except Exception as e:
            fel = repr(e)[:120]; time.sleep(2 * (k + 1))
    return s, 0, fel
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(h, SYM): print(*r)
