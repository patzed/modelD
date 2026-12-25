"""Rödteam A, del 3: cirkularitet och täckning i DON per patogen (ingen jämförelse mot A_fysisks väckningsdatum).
Räknar poster per patogen/år och andel som innehåller fallsiffror (siffra följd av 'cases'/'deaths'/'probable'),
samt om texten hänvisar till samma kumulativa listor/dashboards som statets källor."""
import csv, sys, re, json, html, collections
d=sys.argv[1]
F=list(csv.DictReader(open(d+"/who_don_final.csv")))
R={x["UrlName"]:x for x in json.load(open(d+"/who_don_raw.json"))}
P={"SARS":r"\bSARS\b|severe acute respiratory|acute respiratory syndrome","COVID":r"COVID|novel coronavirus|2019-nCoV|SARS-CoV-2|pneumonia of unknown",
   "Ebola":r"ebola","Mpox":r"monkeypox|mpox","H1N1_2009":r"swine influenza|influenza A\(H1N1\)|pandemic \(H1N1\)"}
num=re.compile(r"\b\d[\d,\s]*\s+(?:\w+\s+){0,3}(?:cases|deaths|probable|confirmed)",re.I)
ref=re.compile(r"cumulative|dashboard|situation report|table|global summary",re.I)
tab=collections.defaultdict(lambda:[0,0,0])
for r in F:
    t=r["Title"]; body=html.unescape(re.sub("<[^>]+>"," ",(R[r["UrlName"]].get("Overview") or "")))
    for k,p in P.items():
        if re.search(p,t,re.I):
            y=r["date_reconstructed"][:4]; c=tab[(k,y)]; c[0]+=1; c[1]+=bool(num.search(body)); c[2]+=bool(ref.search(body))
print("patogen|år|antal DON (titel)|med fallsiffror|hänvisar till kumulativ lista/dashboard/sitrep")
for (k,y),c in sorted(tab.items()):
    if c[0]>=1: print(k,y,c[0],c[1],c[2],sep="|")
