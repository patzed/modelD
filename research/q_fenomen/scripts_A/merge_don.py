import csv, sys, datetime as dt
red, web, out = sys.argv[1:4]
W={r["UrlName"]:r["web_timestamp"] for r in csv.DictReader(open(web))}
rows=list(csv.DictReader(open(red))); n=0
for r in rows:
    t=W.get(r["UrlName"])
    if t and not t.startswith(("NA","ERR")):
        d=dt.datetime.strptime(t,"%d %B %Y").date().isoformat()
        r["date_reconstructed"]=d; r["date_source"]="who_web_timestamp"; n+=1
rows.sort(key=lambda r:r["date_reconstructed"])
with open(out,"w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
import collections; print(n, collections.Counter(r["date_source"] for r in rows)); print(sorted(collections.Counter(r["date_reconstructed"][:4] for r in rows).items())[-8:])
print([ (r["date_reconstructed"],r["Title"][:40]) for r in rows if r["UrlName"] in W and W[r["UrlName"]].startswith(("NA","ERR"))])
