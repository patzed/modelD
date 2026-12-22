"""Rödteam A, del 1: DON-datumrekonstruktion. Stickprov 20 (seed 20261222) + 10 web-timestamp-rader; jämför
URL-datum/rekonstruerat datum mot sidans span.timestamp och första datum i Overview. Skriver till stdout."""
import csv, sys, re, json, random, time, urllib.request, html, datetime as dt, collections
d=sys.argv[1]
F=list(csv.DictReader(open(d+"/who_don_final.csv")))
R={x["UrlName"]:x for x in json.load(open(d+"/who_don_raw.json"))}
M={m:i for i,m in enumerate(["january","february","march","april","may","june","july","august","september","october","november","december"],1)}
def page(u):
    url="https://www.who.int/emergencies/disease-outbreak-news/item/"+u
    try:
        h=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (research-client)"}),timeout=60).read().decode("utf8","replace")
        m=re.search(r'class="timestamp">\s*(\d{1,2} [A-Z][a-z]+ \d{4})\s*<',h)
        return dt.datetime.strptime(m.group(1),"%d %B %Y").date().isoformat() if m else "NA"
    except Exception as e: return "ERR "+str(e)[:30]
def textdates(u):
    ov=html.unescape(re.sub("<[^>]+>"," ",(R[u].get("Overview") or "")+" "+(R[u].get("Summary") or "")))
    out=[]
    for m in re.finditer(r"\b(\d{1,2})\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})\b",ov):
        try: out.append(dt.date(int(m.group(3)),M[m.group(2).lower()],int(m.group(1))).isoformat())
        except: pass
    return out
random.seed(20261222)
url_rows=[r for r in F if r["date_source"].startswith("urlname")]
web_rows=[r for r in F if r["date_source"]=="who_web_timestamp"]
S=random.sample(url_rows,20)+random.sample(web_rows,10)
print("rad|källa|rekonstruerat|sidans_datum|max_textdatum|titel")
for r in S:
    p=page(r["UrlName"]); td=textdates(r["UrlName"]); mx=max(td) if td else "-"
    flag="OK" if p==r["date_reconstructed"] else "AVVIK"
    if mx!="-" and mx>r["date_reconstructed"]: flag+=" TEXT_EFTER"
    print(flag,"|",r["date_source"],"|",r["date_reconstructed"],"|",p,"|",mx,"|",r["UrlName"],"|",r["Title"][:50]); time.sleep(0.2)
# Hela arkivet: textdatum senare än rekonstruerat publiceringsdatum (efterhandsläckage i reviderad text)
late=[]
for r in F:
    td=[t for t in textdates(r["UrlName"]) if t>r["date_reconstructed"]]
    if td: late.append((r["date_reconstructed"],max(td),(dt.date.fromisoformat(max(td))-dt.date.fromisoformat(r["date_reconstructed"])).days,r["UrlName"],r["Title"][:50]))
print("\nPoster med datum i text senare än publiceringsdatum:",len(late),"av",len(F))
big=[x for x in late if x[2]>2]
print(" varav >2 dagar senare:",len(big))
for x in sorted(big,key=lambda x:-x[2])[:25]: print("  ",x)
# Web-timestamp-rader: år per källa och misstänkta migreringsdatum
print("\nweb_timestamp-rader per år:",sorted(collections.Counter(r["date_reconstructed"][:4] for r in web_rows).items()))
susp=[r for r in web_rows if r["date_reconstructed"]==r["api_publicationdate"] and r["date_reconstructed"][:4] in("2021","2024")]
print("web-datum == API-datum i 2021/2024 (möjlig migrering kvar):",len(susp))
for r in susp[:15]:
    td=textdates(r["UrlName"]); print("  ",r["date_reconstructed"],r["UrlName"],r["DonId"],"min/max text:",(min(td),max(td)) if td else "-",r["Title"][:45])
# DonId-år mot datum
mm=[(r["date_reconstructed"],r["DonId"],r["UrlName"]) for r in F if re.match(r"\d{4}",r["DonId"] or "") and r["DonId"][:4]!=r["date_reconstructed"][:4]]
print("\nDonId-år != datum-år:",len(mm)); [print("  ",x) for x in mm]
