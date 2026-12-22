"""Extraherar daterade länkar (news/item/DD-MM-YYYY-...) från WHO IHR-kommittésidor -> ihr_ec_statements.csv"""
import re, html, glob, os, sys, csv
d, out = sys.argv[1], sys.argv[2]
rows=set()
for p in sorted(glob.glob(os.path.join(d,"*.html"))):
    g=os.path.basename(p)[:-5]; h=open(p,encoding="utf8",errors="replace").read()
    for m in re.finditer(r'href="([^"]*/(?:news|news-room/[a-z-]+)/item/(\d{2})-(\d{2})-(\d{4})-([^"]+))"[^>]*>(.*?)</a>',h,re.S):
        url,dd,mm,yy,slug,txt=m.groups(); t=html.unescape(re.sub("<[^>]+>"," ",txt)).strip()
        if not url.startswith("http"): url="https://www.who.int"+url
        rows.add((f"{yy}-{mm}-{dd}",g,url,re.sub(r"\s+"," ",t)[:200]))
with open(out,"w",newline="") as f:
    w=csv.writer(f); w.writerow(["date","committee_page","url","link_text"]); w.writerows(sorted(rows))
print(len(rows))
