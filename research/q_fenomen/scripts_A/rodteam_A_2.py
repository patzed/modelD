"""Rödteam A, del 2: jämför rekonstruerat datum mot inledande datumrad i Overview (första datumet bland de första 40 tecknen),
för alla poster. Listar avvikelser, särskilt SARS 2003 och andra episodfönster."""
import csv, sys, re, json, html, datetime as dt, collections
d=sys.argv[1]
F=list(csv.DictReader(open(d+"/who_don_final.csv")))
R={x["UrlName"]:x for x in json.load(open(d+"/who_don_raw.json"))}
M={m:i for i,m in enumerate(["january","february","march","april","may","june","july","august","september","october","november","december"],1)}
pat=re.compile(r"^\s*(\d{1,2})\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})\b")
n=0; mis=[]
for r in F:
    t=re.sub(r"\s+"," ",html.unescape(re.sub("<[^>]+>"," ",R[r["UrlName"]].get("Overview") or "")))
    m=pat.match(t)
    if not m: continue
    n+=1
    try: dl=dt.date(int(m.group(3)),M[m.group(2).lower()],int(m.group(1)))
    except: continue
    rd=dt.date.fromisoformat(r["date_reconstructed"])
    if dl!=rd: mis.append(((dl-rd).days,r["date_reconstructed"],dl.isoformat(),r["date_source"],r["UrlName"],r["Title"][:55]))
print("poster med inledande datumrad:",n,"avvikande:",len(mis))
print("avvikelse per källa:",collections.Counter(x[3] for x in mis))
print("|diff| fördelning:",collections.Counter(("1" if abs(x[0])==1 else "2-7" if abs(x[0])<=7 else "8-60" if abs(x[0])<=60 else ">60") for x in mis))
for x in sorted(mis,key=lambda x:-abs(x[0])): 
    if abs(x[0])>1: print("  ",x)
sars=[x for x in mis if "SARS" in x[5] or "Severe Acute" in x[5]]
print("\nSARS-poster med avvikande datum:",len(sars))
# SARS-poster i fönstret 2003-02-01..2003-04-30, med rekonstruerat datum
print("\nSARS-DON (titel) per rekonstruerat datum 2003-02..04:")
for r in F:
    if ("SARS" in r["Title"] or "Severe Acute" in r["Title"] or "Atypical pneumonia" in r["Title"] or "respiratory syndrome" in r["Title"].lower()) and "2003-02"<=r["date_reconstructed"]<="2003-04-05":
        print("  ",r["date_reconstructed"],r["UrlName"],r["Title"][:70])
