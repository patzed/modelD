"""Hämtar visat datum (span.timestamp) från who.int item-sidor för DON där API-datum kan vara migreringsdatum."""
import csv, sys, re, time, urllib.request
src, out = sys.argv[1], sys.argv[2]
rows=list(csv.DictReader(open(src)))
todo=[r for r in rows if not r["date_source"].startswith("urlname")]
res={}
for r in todo:
    u="https://www.who.int/emergencies/disease-outbreak-news/item/"+r["UrlName"]
    try:
        h=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0 (research-client)"}),timeout=60).read().decode("utf8","replace")
        m=re.search(r'class="timestamp">\s*(\d{1,2} [A-Z][a-z]+ \d{4})\s*<',h); res[r["UrlName"]]=m.group(1) if m else "NA"
    except Exception as e: res[r["UrlName"]]="ERR "+str(e)[:40]
    time.sleep(0.15)
with open(out,"w",newline="") as f:
    w=csv.writer(f); w.writerow(["UrlName","web_timestamp"]); [w.writerow([k,v]) for k,v in res.items()]
print(len(res), sum(v.startswith(("NA","ERR")) for v in res.values()))
