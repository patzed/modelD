# Hämtar ett förutbestämt stickprov av utgåvor av Employment Situation på FRASER, 10 sekunder mellan anropen (robots.txt).
import re, subprocess, time, pathlib
d = pathlib.Path(__file__).resolve().parent / 'raw/kal/fraser'
alla = {}
for f in sorted(d.glob('es_*.html')):
    for m in re.finditer(r'/title/employment-situation-144/((january|february|march|april|may|june|july|august|september|october|november|december)-(\d{4})-(\d+))', f.read_text('utf8', 'replace')):
        alla.setdefault((int(m[3]), m[2]), m[1])
val = [(1969, 'december'), (1970, 'june'), (1972, 'december'), (1974, 'august'), (1976, 'march'), (1977, 'december'), (1979, 'october'), (1981, 'december'), (1983, 'may'), (1985, 'november'),
       (1986, 'december'), (1988, 'july'), (1990, 'december'), (1992, 'september'), (1995, 'december'), (1997, 'february'), (1999, 'december'), (2002, 'december'), (2004, 'april'), (2007, 'december'),
       (2010, 'june'), (2013, 'september'), (2013, 'october'), (2013, 'december'), (2016, 'october'), (2018, 'december'), (2021, 'december'), (2024, 'may')]
for k in val:
    if k not in alla: print('saknas', k, flush=True); continue
    ut = d / f'it_{k[0]}_{k[1]}.html'
    if not ut.exists():
        time.sleep(10)
        subprocess.run(['curl', '-sS', '-m', '90', '--http1.1', '-L', '-o', str(ut), f'https://fraser.stlouisfed.org/title/employment-situation-144/{alla[k]}'])
    t = ut.read_text('utf8', 'replace') if ut.exists() else ''
    m = re.search(r'name="DC.date" content="([^"]*)"', t); print(k, m[1] if m else None, flush=True)
print('klart', len(alla), flush=True)
