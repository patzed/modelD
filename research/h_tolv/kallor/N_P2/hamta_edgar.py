# OBS: ska inte köras igen utan beslut. sec.gov svarade 403 den 24 december 2026. I 40 av 167 månader svarade servern dessutom med fel punktkod, så varje månad måste kontrolleras mot items=4.02.
# Hämtar träffar från SEC:s fulltextsökning (efts.sec.gov) månad för månad. En rad per dokument, sparas i raw/edgar/.
import subprocess, json, time, urllib.parse, sys, os, calendar, datetime as dt
BAS=os.path.dirname(os.path.abspath(__file__)); UT=os.path.join(BAS,'raw','edgar'); os.makedirs(UT,exist_ok=True)
UA='Mozilla/5.0 (compatible; research-script)'
FRAGOR={ 'A_402_alla':(dict(q='',forms='8-K',items='4.02'),(2004,8)),
         'B_402_bedrageri':(dict(q='fraud* OR irregularit*',forms='8-K',items='4.02'),(2004,8)),
         'C_402_utredning':(dict(q='investigat*',forms='8-K',items='4.02'),(2004,8)),
         'F_acc_irregularities':(dict(q='"accounting irregularities"',forms='8-K'),(2001,1)) }
def get(params):
    url='https://efts.sec.gov/LATEST/search-index?'+urllib.parse.urlencode(params)
    for i in range(6):
        r=subprocess.run(['curl','-s','-m','90','-A',UA,'-w','\n%{http_code}',url],capture_output=True,text=True).stdout
        body,code=r.rsplit('\n',1)
        if code=='403': print('403: stoppar',flush=True); sys.exit(1)
        if code=='200':
            try:
                d=json.loads(body)
                if 'hits' in d: return d,url
            except Exception: pass
        time.sleep(2+2*i)
    return None,url
slut=dt.date(2026,12,24)
val=sys.argv[1:] or list(FRAGOR)
for namn in val:
    p0,(y,m)=FRAGOR[namn]; fil=os.path.join(UT,namn+'.jsonl')
    klara=set()
    if os.path.exists(fil):
        for rad in open(fil): klara.add(json.loads(rad)['_manad'])
    with open(fil,'a') as f:
        while (y,m)<=(slut.year,slut.month):
            mm=f'{y}-{m:02d}'
            if mm not in klara:
                a=f'{mm}-01'; b=min(dt.date(y,m,calendar.monthrange(y,m)[1]),slut).isoformat()
                rader=[];fr=0
                while True:
                    d,url=get(dict(p0,dateRange='custom',startdt=a,enddt=b,**{'from':fr})); time.sleep(0.3)
                    if d is None: print('misslyckades',namn,mm,flush=True); rader=None; break
                    h=d['hits']['hits']; tot=d['hits']['total']['value']
                    rader+=h; fr+=100
                    if fr>=tot or not h or fr>=9900: break
                if rader is not None:
                    f.write(json.dumps({'_manad':mm,'_total':tot,'_antal':len(rader),'_hamtad':dt.datetime.now(dt.timezone.utc).isoformat()[:19],'_url':url,
                        'traffar':[dict(id=x['_id'],cik=x['_source'].get('ciks'),namn=x['_source'].get('display_names'),fil=x['_source'].get('file_date'),form=x['_source'].get('form'),typ=x['_source'].get('file_type'),sic=x['_source'].get('sics'),adsh=x['_source'].get('adsh'),items=x['_source'].get('items'),period=x['_source'].get('period_ending')) for x in rader]})+'\n'); f.flush()
            m+=1
            if m>12: y+=1; m=1
    print(namn,'klar',flush=True)
