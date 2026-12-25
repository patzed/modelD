# Bygger beskrivande händelselistor (inga tester) för INST-kandidaterna. Endast data/INST som indata.
import csv, json, re, datetime as dt
D='/home/user/modelD/research/q_fenomen/data/INST/'
def w(name, hdr, rows):
    with open(D+name,'w',newline='') as f:
        c=csv.writer(f); c.writerow(hdr); c.writerows(rows)
    print(name, len(rows))
# INST-A: Fed pressmeddelanden (Monetary Policy) publicerade lördag/söndag eller kl >=18 / <08 ET, 2006-
d=[x for x in json.load(open(D+'fed_press_all.json',encoding='utf-8-sig')) if 'd' in x]
rows=[]
for x in d:
    p=x['d'].split(); day=dt.datetime.strptime(p[0],'%m/%d/%Y').date()
    t=dt.datetime.strptime(' '.join(p[1:]),'%I:%M:%S %p').time() if len(p)>1 else None
    wk=day.weekday()>=5; off=t is not None and (t>=dt.time(18,0) or t<dt.time(8,0))
    if x['pt']=='Monetary Policy' and (wk or off):
        rows.append((day.isoformat(), t.isoformat() if t else '', int(wk), int(off), x['t'], x['l']))
w('derived_INST_A_fed_offhours_mp_releases.csv',['date','time_ET','weekend','offhours','title','link'],sorted(rows))
# INST-B: Bank Rate-ändringar som inte skedde på en torsdag (ordinarie Court-dag), 1833-1971
r=list(csv.DictReader(open(D+'derived_boe_bankrate_daily_1833_2017.csv')))
rows=[]
for i in range(1,len(r)):
    if r[i]['bank_rate']!=r[i-1]['bank_rate']:
        day=dt.date.fromisoformat(r[i]['date'])
        if day.year<1972: rows.append((day.isoformat(), day.strftime('%a'), r[i-1]['bank_rate'], r[i]['bank_rate'], int(day.weekday()!=3)))
w('derived_INST_B_boe_bankrate_changes_1833_1971.csv',['date','weekday','from','to','off_thursday'],rows)
# INST-C: ändring i Fed funds-mål utanför FOMC-mötesdag (+1 dag), 1994-02-04..2020 (PIT: målet offentliggjordes från feb 1994)
M={m:i for i,m in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'],1)}
meet=set()
for y,k,h in list(csv.reader(open(D+'derived_fomc_events_1936_2020.csv')))[1:]:
    if k!='Meeting': continue
    mon=None
    for a,b in re.findall(r'(January|February|March|April|May|June|July|August|September|October|November|December)|(\d{1,2})',h.split(' - ')[0]):
        if a: mon=M[a]
        elif mon:
            try: meet.add(dt.date(int(y),mon,int(b)))
            except ValueError: pass
def series(f):
    out=[]
    for a,b in list(csv.reader(open(D+f)))[1:]:
        if b not in ('','.'): out.append((dt.date.fromisoformat(a),float(b)))
    return out
s=[x for x in series('fred_DFEDTAR.csv') if x[0]>=dt.date(1994,2,1)]+[x for x in series('fred_DFEDTARU.csv') if x[0]<=dt.date(2020,12,31)]
rows=[]
for i in range(1,len(s)):
    if s[i][1]!=s[i-1][1] and s[i][0]!=dt.date(2008,12,16):
        dd=s[i][0]; sched=any((dd-dt.timedelta(days=k)) in meet for k in (0,1))
        rows.append((dd.isoformat(), s[i-1][1], s[i][1], int(not sched)))
w('derived_INST_C_fed_target_changes_1994_2020.csv',['date','from','to','intermeeting'],rows)
# INST-D: steg i BoE Issue Department fiduciary issue (>=1 % efter avrundning till 0,1 mn pund), 1844-1939
r=list(csv.DictReader(open(D+'derived_boe_issue_dept_weekly.csv')))
fi=[(x['date'],round(float(x['fiduciary_issue']),1)) for x in r if x['fiduciary_issue']]
rows=[(fi[i][0],fi[i-1][1],fi[i][1]) for i in range(1,len(fi)) if fi[i][0]<'1940' and abs(fi[i][1]/fi[i-1][1]-1)>=0.01]
w('derived_INST_D_boe_fiduciary_steps_1844_1939.csv',['week_date','from_mn_gbp','to_mn_gbp'],rows)
