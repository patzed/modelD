"""Hämtar Federal Register-dokument (publiceringsdatum = PIT) för handelspolitiska frågor.
Användning: python3 -I fr_fetch.py <utkatalog>
Frågor (förregistrerade här, ändras inte efter titt):
 Q1 presdoc_hts: type=PRESDOCU, term "Harmonized Tariff Schedule"
 Q2 ustr_301: agency=trade-representative-office-of-united-states, term "Section 301"
 Q3 sec232: term "Section 232" AND "Trade Expansion Act"
"""
import json, sys, time, urllib.request, urllib.parse, csv, os
OUT = sys.argv[1]
BASE = "https://www.federalregister.gov/api/v1/documents.json"
FIELDS = ["document_number","publication_date","signing_date","effective_on","type","subtype","title","agencies","html_url","presidential_document_number","executive_order_number"]
QUERIES = {
 "presdoc_hts": {"conditions[type][]":"PRESDOCU","conditions[term]":'"Harmonized Tariff Schedule"'},
 "ustr_301": {"conditions[agencies][]":"trade-representative-office-of-united-states","conditions[term]":'"Section 301"'},
 "sec232": {"conditions[term]":'"Section 232" "Trade Expansion Act"'},
}
def get(params):
    q = urllib.parse.urlencode(params, doseq=True)
    for i in range(5):
        try:
            with urllib.request.urlopen(BASE+"?"+q, timeout=90) as r:
                return json.load(r)
        except Exception as e:
            time.sleep(3*(i+1)); err=e
    raise err
for name, cond in QUERIES.items():
    rows=[]
    for year in range(1994, 2027):
        page=1
        while True:
            p=dict(cond); p.update({"per_page":1000,"page":page,"order":"oldest",
               "conditions[publication_date][gte]":f"{year}-01-01","conditions[publication_date][lte]":f"{year}-12-31"})
            p["fields[]"]=FIELDS
            d=get(p)
            for r in d.get("results",[]):
                rows.append({k:(";".join(a.get("slug") or a.get("name","") for a in r[k]) if k=="agencies" and r.get(k) else r.get(k)) for k in FIELDS})
            if page >= d.get("total_pages",1) or not d.get("results"): break
            page+=1
    with open(os.path.join(OUT,f"fr_{name}.csv"),"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    print(name,len(rows), rows[0]["publication_date"] if rows else None, rows[-1]["publication_date"] if rows else None)
