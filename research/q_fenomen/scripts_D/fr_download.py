"""Hämta Federal Register presidential documents (executive orders) 1994-, alla resp. med termen "national emergency".
python3 -I fr_download.py <outdir>"""
import sys, json, urllib.request, urllib.parse, time, os
out = sys.argv[1]
base = "https://www.federalregister.gov/api/v1/documents.json"
fields = ["title", "signing_date", "publication_date", "executive_order_number", "document_number", "html_url", "citation"]
def fetch(extra, name):
    rows = []; page = 1
    while True:
        q = [("per_page", "1000"), ("page", str(page)), ("order", "oldest"),
             ("conditions[type][]", "PRESDOCU"), ("conditions[presidential_document_type][]", "executive_order")] + extra
        q += [("fields[]", f) for f in fields]
        url = base + "?" + urllib.parse.urlencode(q)
        with urllib.request.urlopen(url, timeout=90) as r:
            j = json.load(r)
        rows += j.get("results", [])
        print(name, page, j.get("count"), len(rows), file=sys.stderr)
        if not j.get("next_page_url"):
            break
        page += 1; time.sleep(1)
    with open(os.path.join(out, name), "w") as f:
        json.dump({"retrieved_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "count": len(rows), "results": rows}, f, indent=0)
fetch([], "FR_EO_all.json")
fetch([("conditions[term]", '"national emergency"')], "FR_EO_national_emergency.json")
