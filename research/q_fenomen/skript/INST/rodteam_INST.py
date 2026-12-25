"""Rödteam INST (2026-12-22). Försöker fälla INST-A..D och Federal Register-volym. Inga tester av state mot
fenomenmått, inga krisfönster, inga börskurser. Indata: data/INST (+ data/INST/rodteam_fred, FRED nedladdat
2026-12-22, nuvarande vintage). python3 -I rodteam_INST.py"""
import csv, json, re, bisect, collections, datetime as dt, statistics as st
D = '/home/user/modelD/research/q_fenomen/data/INST/'
F = D + 'rodteam_fred/'
iso = dt.date.fromisoformat
def hdr(s): print('\n=== ' + s)

# ---------- 1. INST-B: veckodag per decennium + ±1-dagskänslighet
hdr('1 INST-B veckodag per decennium (alla Bank Rate-ändringar 1833-1971)')
B = list(csv.DictReader(open(D + 'derived_INST_B_boe_bankrate_changes_1833_1971.csv')))
dec = collections.defaultdict(collections.Counter)
for x in B: dec[iso(x['date']).year // 10 * 10][iso(x['date']).strftime('%a')] += 1
for k in sorted(dec):
    n = sum(dec[k].values()); print(k, n, 'Thu-andel %.2f' % (dec[k]['Thu'] / n), dict(dec[k]))
Boff = [iso(x['date']) for x in B if x['off_thursday'] == '1' and x['date'] >= '1870']
print('INST-B 1870-1971 off-Thursday:', len(Boff))
# hur många off-Thursday blir torsdag (eller tvärtom) vid ±1 dag
thu = [iso(x['date']) for x in B if x['off_thursday'] == '0' and x['date'] >= '1870']
print('off-Thu som är fre (decision torsdag + 1 dag?):', sum(d.weekday() == 4 for d in Boff),
      '| off-Thu som är ons (torsdag - 1):', sum(d.weekday() == 2 for d in Boff),
      '| torsdagsändringar totalt:', len(thu))
per = collections.Counter(d.year // 10 * 10 for d in Boff); print('off-Thu per decennium:', dict(sorted(per.items())))

# ---------- 2. INST-A: tröskel-, kategori- och klockslagskänslighet
hdr('2 INST-A känslighet')
P = []
for x in json.load(open(D + 'fed_press_all.json', encoding='utf-8-sig')):
    if 'd' not in x: continue
    p = x['d'].split(); day = dt.datetime.strptime(p[0], '%m/%d/%Y').date()
    t = dt.datetime.strptime(' '.join(p[1:]), '%I:%M:%S %p').time() if len(p) > 1 else None
    P.append((day, t, x['pt'], x['t']))
def instA(cut_eve, cut_morn, cats):
    return sorted({d for d, t, c, _ in P if (cats is None or c in cats) and
                   (d.weekday() >= 5 or (t is not None and (t >= cut_eve or t < cut_morn)))})
base = instA(dt.time(18), dt.time(8), {'Monetary Policy'})
print('bas (18/08, MP): unika dagar', len(base))
for e, m in [(17, 8), (18, 9), (19, 8), (16, 8), (18, 7)]:
    s = instA(dt.time(e), dt.time(m), {'Monetary Policy'})
    print('kväll %02d / morgon %02d: %d dagar, +%s -%s' % (e, m, len(s), [str(d) for d in sorted(set(s) - set(base))][:12],
          [str(d) for d in sorted(set(base) - set(s))]))
alla = instA(dt.time(18), dt.time(8), None)
print('alla kategorier 18/08: %d dagar (MP-filter ger %d)' % (len(alla), len(base)))
print('MP 08:00-08:59 vardag (missas av <08:00):')
for d, t, c, ti in sorted(P, key=lambda z: (z[0], z[1] or dt.time(0))):
    if c == 'Monetary Policy' and t and dt.time(8) <= t < dt.time(9) and d.weekday() < 5: print('  ', d, t, ti[:80])
nt = [(d, ti) for d, t, c, ti in P if t is None]
print('poster utan klockslag: %d (%s..%s); MP vardag utan klockslag: %d' % (
    len(nt), min(nt)[0], max(nt)[0], sum(1 for d, t, c, ti in P if t is None and c == 'Monetary Policy' and d.weekday() < 5)))
kw = re.compile(r'intermeeting|liquidity|initiative|measures|central banks announce|reduction', re.I)
print('MP vardag utan klockslag, titlar som tyder på extraordinär akt (endast illustration, ej regel):')
for d, t, c, ti in sorted(P, key=lambda z: (z[0], z[1] or dt.time(0))):
    if t is None and c == 'Monetary Policy' and d.weekday() < 5 and kw.search(ti): print('  ', d, ti[:90])
print('dagar 2006-2026 med minst en MP-post:', len({d for d, t, c, _ in P if c == 'Monetary Policy'}))

# ---------- 3. INST-C: möteskalender och datumkonvention
hdr('3 INST-C')
M = {m: i for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
                                  'September', 'October', 'November', 'December'], 1)}
def meetings(include_unsched):
    out = set()
    for y, k, h in list(csv.reader(open(D + 'derived_fomc_events_1936_2020.csv')))[1:]:
        if k != 'Meeting': continue
        if not include_unsched and re.search(r'unscheduled|cancelled', h, re.I): continue
        mon = None
        for a, b in re.findall(r'(January|February|March|April|May|June|July|August|September|October|November|December)|(\d{1,2})', h.split(' - ')[0]):
            if a: mon = M[a]
            elif mon:
                try: out.add(dt.date(int(y), mon, int(b)))
                except ValueError: pass
    return out
C = list(csv.DictReader(open(D + 'derived_INST_C_fed_target_changes_1994_2020.csv')))
ms = meetings(False)
for x in C:
    dd = iso(x['date']); alt = int(not any(dd - dt.timedelta(k) in ms for k in (0, 1)))
    if alt != int(x['intermeeting']): print('  avvikelse om oplanerade möten INTE räknas som ordinarie:', x['date'], 'orig', x['intermeeting'], '-> ', alt)
print('INST-C original intermeeting:', [x['date'] for x in C if x['intermeeting'] == '1'])
print('Oplanerade/inställda möten i underlaget:', [h for y, k, h in list(csv.reader(open(D + 'derived_fomc_events_1936_2020.csv')))[1:] if re.search('unscheduled|cancelled', h, re.I)])
A_days = set(base); Cint = [iso(x['date']) for x in C if x['intermeeting'] == '1']
print('INST-C-händelser som också är INST-A-dag (±1):', [str(d) for d in Cint if any(d + dt.timedelta(k) in A_days for k in (-1, 0, 1))])

# ---------- 4. INST-D: veckodag, steg, PIT
hdr('4 INST-D')
W = list(csv.DictReader(open(D + 'derived_boe_issue_dept_weekly.csv')))
print('veckodag Bank Return-datum <1940:', collections.Counter(iso(x['date']).strftime('%a') for x in W if x['date'] < '1940'))
Dd = [iso(x['week_date']) for x in csv.DictReader(open(D + 'derived_INST_D_boe_fiduciary_steps_1844_1939.csv'))]
print('INST-D steg:', len(Dd), 'varav >=1870:', sum(d.year >= 1870 for d in Dd))
# tröskelkänslighet
fi = [(x['date'], round(float(x['fiduciary_issue']), 1)) for x in W if x['fiduciary_issue'] and x['date'] < '1940']
for th in (0.005, 0.01, 0.02, 0.05):
    n = sum(1 for i in range(1, len(fi)) if abs(fi[i][1] / fi[i - 1][1] - 1) >= th)
    print('  tröskel %.3f -> %d steg' % (th, n))

# ---------- 5. INST-B mot INST-D: samtidighet och basfrekvens (ingen slutsatstest, bara möjlig N)
hdr('5 INST-B vs INST-D samtidighet 1870-1939')
Bo = [d for d in Boff if d.year < 1940]; Do = [d for d in Dd if d.year >= 1870]
span = (dt.date(1939, 12, 31) - dt.date(1870, 1, 1)).days
for w in (28, 56, 91):
    hit = sum(any(abs((b - x).days) <= w for x in Do) for b in Bo)
    exp = len(Bo) * min(1, len(Do) * (2 * w + 1) / span)
    print('  fönster ±%d d: %d av %d INST-B-träffar har ett INST-D-steg nära (slump ~%.1f)' % (w, hit, len(Bo), exp))

# ---------- 6. Federal Register: säsong, politisk cykel, trend
hdr('6 Federal Register RULE (Fed+Treasury+FDIC+OCC)')
fr = collections.Counter()
for a in ('federal-reserve-system', 'treasury-department', 'federal-deposit-insurance-corporation', 'comptroller-of-the-currency'):
    for k, v in json.load(open(D + 'fr_daily_%s_RULE.json' % a)).items(): fr[iso(k)] += v['count']
days = sorted(fr); tot = sum(fr.values())
mon = collections.Counter(); yr = collections.Counter()
for d in days: mon[d.month] += fr[d]; yr[d.year] += fr[d]
print('andel per månad:', {m: round(mon[m] / tot, 3) for m in range(1, 13)})
print('veckodag:', {k: v for k, v in sorted(collections.Counter({d.strftime('%a'): 0 for d in days}).items())},
      dict(collections.Counter(d.strftime('%a') for d in days for _ in range(fr[d]))))
print('per år:', dict(sorted(yr.items())))
trans = {2001, 2009, 2017, 2021, 2025}
def nj(y):  # nov-jan kring makttillträde y
    return sum(fr[d] for d in days if (d.year == y - 1 and d.month in (11, 12)) or (d.year == y and d.month == 1))
tr = [nj(y) for y in sorted(trans)]; ot = [nj(y) for y in range(1995, 2027) if y not in trans]
print('nov-jan kring presidentskifte (snitt) %.0f vs övriga år %.0f' % (st.mean(tr), st.mean(ot)), tr)
nz = [fr[d] for d in days if d.weekday() < 5]
print('vardagar: andel med 0 dokument %.2f, p90 %s, p99 %s, max %s' % (sum(v == 0 for v in nz) / len(nz),
      sorted(nz)[int(.9 * len(nz))], sorted(nz)[int(.99 * len(nz))], max(nz)))
em = json.load(open(D + 'fr_daily_fed_emergency.json'))
print('Fed RULE med term emergency: totalt', sum(v['count'] for v in em.values()))

# ---------- 7. Dubbelräkning mot kredit/likviditet (BAA10Y daglig, NFCI veckovis, nuvarande vintage)
hdr('7 Överlapp med stress (percentil i hela urvalet, värde före händelsedagen)')
def ser(f):
    o = []
    for a, b in list(csv.reader(open(F + f)))[1:]:
        if b not in ('', '.'): o.append((iso(a), float(b)))
    return o
for name, s, lagd in (('BAA10Y', ser('BAA10Y.csv'), 1), ('NFCI', ser('NFCI.csv'), 7)):
    ds = [x[0] for x in s]; vals = sorted(x[1] for x in s if x[0] >= dt.date(1994, 1, 1))
    def pct(d):
        i = bisect.bisect_left(ds, d - dt.timedelta(lagd - 1 if lagd > 1 else 0)) - 1
        v = s[i][1]; return bisect.bisect_left(vals, v) / len(vals)
    for lab, ev in (('INST-A', base), ('INST-C mellanmöte', Cint)):
        ev = [d for d in ev if d >= dt.date(1994, 2, 1)]
        p = [pct(d) for d in ev]
        print('  %s %s: n=%d, andel >=p80 %.2f, >=p90 %.2f (bas 0.20/0.10), median %.2f' % (
            name, lab, len(p), sum(x >= .8 for x in p) / len(p), sum(x >= .9 for x in p) / len(p), st.median(p)))
    # andel dagar 1994-2026 med >=p90 som täcks av INST-A/C-statet (2^(-d/28), >=0.05 => ~121 dagar)
    evs = sorted(set(base) | set(Cint))
    hi = [x[0] for x in s if x[0] >= dt.date(2006, 1, 3) and bisect.bisect_left(vals, x[1]) / len(vals) >= .9]
    cov = sum(any(0 <= (h - e).days <= 121 for e in evs) for h in hi)
    print('  %s: dagar/veckor >=p90 2006-2026: %d, varav inom 121 d efter INST-A/C-händelse: %.2f' % (name, len(hi), cov / max(1, len(hi))))

# UK 1870-1914: guldreservens förändring (Issue Dept, veckovis) före INST-B-händelser
hdr('7b INST-B mot guldflöde 1870-1913 (Issue Dept coin_bullion, 4 veckors %-förändring, senaste Bank Return före händelsen)')
g = [(iso(x['date']), float(x['coin_bullion_total'])) for x in W if x['coin_bullion_total'] and '1866' <= x['date'] < '1914']
gd = [x[0] for x in g]
ch = {g[i][0]: g[i][1] / g[i - 4][1] - 1 for i in range(4, len(g))}
allc = sorted(ch.values())
def gp(d):
    i = bisect.bisect_left(gd, d) - 1
    while g[i][0] not in ch: i -= 1
    return bisect.bisect_left(allc, ch[g[i][0]]) / len(allc)
for lab, ev in (('off-Thursday', [d for d in Boff if d.year < 1914]), ('torsdag, höjning', [iso(x['date']) for x in B if x['off_thursday'] == '0' and '1870' <= x['date'] < '1914' and float(x['to']) > float(x['from'])]), ('off-Thursday, höjning', [iso(x['date']) for x in B if x['off_thursday'] == '1' and '1870' <= x['date'] < '1914' and float(x['to']) > float(x['from'])])):
    p = [gp(d) for d in ev]
    print('  %s: n=%d, median percentil guldförändring %.2f, andel <=p20 (kraftigt guldutflöde) %.2f' % (lab, len(p), st.median(p), sum(x <= .2 for x in p) / len(p)))
print('  delperioder (bara höjningar):')
for a, b in (('1870', '1880'), ('1880', '1914')):
    for off in ('0', '1'):
        ev = [iso(x['date']) for x in B if x['off_thursday'] == off and a <= x['date'] < b and float(x['to']) > float(x['from'])]
        p = [gp(d) for d in ev]
        print('   %s-%s %s n=%d median %.2f andel<=p20 %.2f' % (a, b, 'off-Thu' if off == '1' else 'torsdag', len(p), st.median(p), sum(x <= .2 for x in p) / len(p)))
