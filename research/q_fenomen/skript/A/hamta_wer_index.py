"""Hämtar metadataindex för WHO Weekly Epidemiological Record ur IRIS (DSpace 7 REST). python3 -I hamta_wer_index.py <utkatalog>"""
import sys, json, time, csv, urllib.request, urllib.parse
out = sys.argv[1]; Q = urllib.parse.quote('"Relevé épidémiologique hebdomadaire"')
rows, page = [], 0
while True:
    url = f"https://iris.who.int/server/api/discover/search/objects?query={Q}&size=100&page={page}&sort=dc.date.issued,ASC"
    for f in range(5):
        try: d = json.load(urllib.request.urlopen(url, timeout=60)); break
        except Exception as e: time.sleep(5 * (f + 1))
    else: print("gav upp sida", page); break
    s = d["_embedded"]["searchResult"]; objs = s["_embedded"]["objects"]
    for o in objs:
        io = o["_embedded"]["indexableObject"]; m = io["metadata"]; g = lambda k: "; ".join(x["value"] for x in m.get(k, []))
        rows.append(dict(handle=io["handle"], titel=io["name"], ar=g("dc.date.issued"), volym=g("dc.relation.volume"), nummer=g("dc.relation.issue"),
                         tidskrift=g("dc.relation.ispartofjournal"), sidor=g("dc.format.extent"), amne=g("dc.subject")[:300]))
    page += 1
    if page >= s["page"]["totalPages"]: break
    time.sleep(0.3)
with open(out + "/wer_index.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "rader")
