"""Rekonstruerar ursprungligt publiceringsdatum för WHO DON (API-datum är migreringsdatum för 1996-2003 och 2019-2020).
Prioritet: 1) UrlName yyyy_mm_dd  2) UrlName d-month-yyyy  3) första datum i Overview-text (dd Month yyyy)  4) API PublicationDate.
Skriv who_don_redated.csv med källa för datumet."""
import json, csv, re, sys, datetime as dt, html
src, out = sys.argv[1], sys.argv[2]
M={m:i for i,m in enumerate(["january","february","march","april","may","june","july","august","september","october","november","december"],1)}
r=json.load(open(src))
def mk(y,m,d):
    try: return dt.date(int(y),int(m),int(d))
    except Exception: return None
rows=[]
for x in r:
    api=x["PublicationDate"][:10]; u=x["UrlName"]; ov=html.unescape(re.sub("<[^>]+>"," ",x.get("Overview") or ""))
    d=None; how=None
    m=re.match(r"(\d{4})_(\d{2})_(\d{2})",u)
    if m: d=mk(*m.groups()); how="urlname_ymd"
    if not d:
        m=re.match(r"(\d{1,2})-([a-z]+)-(\d{4})",u)
        if m and m.group(2) in M: d=mk(m.group(3),M[m.group(2)],m.group(1)); how="urlname_dmy"
    migrated = api[:4] in ("2020","2021") and x["PublicationDate"][11:]!="00:00:00Z" and (u.startswith("2019") or u.startswith("2020") or not re.match(r"2021",u))
    if not d and migrated:
        m=re.search(r"\b(\d{1,2})\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})\b",ov[:600])
        if m: d=mk(m.group(3),M[m.group(2).lower()],m.group(1)); how="overview_first_date(approx)"
    if not d: d=dt.date.fromisoformat(api); how="api_publicationdate"
    rows.append((d.isoformat(),how,api,u,x["DonId"],x["Title"]))
rows.sort()
with open(out,"w",newline="") as f:
    w=csv.writer(f); w.writerow(["date_reconstructed","date_source","api_publicationdate","UrlName","DonId","Title"]); w.writerows(rows)
import collections; print(collections.Counter(r[1] for r in rows)); print(sorted(collections.Counter(r[0][:4] for r in rows).items()))
