"""Hämtar hela WHO Disease Outbreak News (OData) -> data/A/who_don_raw.json + who_don_index.csv"""
import json, csv, sys, time, urllib.request, os
out = sys.argv[1]
base = "https://www.who.int/api/news/diseaseoutbreaknews?$select=Id,Title,PublicationDate,PublicationDateAndTime,DateCreated,LastModified,UrlName,DonId,Summary,Overview&$orderby=PublicationDate%20asc&$top=100&$skip="
rows=[]; skip=0
while True:
    req=urllib.request.Request(base+str(skip), headers={"User-Agent":"Mozilla/5.0 (research-client)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        v=json.load(r)["value"]
    if not v: break
    rows+=v; skip+=100; time.sleep(0.3)
json.dump(rows, open(os.path.join(out,"who_don_raw.json"),"w"), ensure_ascii=False)
with open(os.path.join(out,"who_don_index.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["PublicationDate","DateCreated","LastModified","UrlName","DonId","Title"])
    for x in rows: w.writerow([x["PublicationDate"],x["DateCreated"],x["LastModified"],x["UrlName"],x["DonId"],x["Title"]])
print(len(rows))
