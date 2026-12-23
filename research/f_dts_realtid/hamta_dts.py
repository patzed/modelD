"""Hämtar DTS-tullinsättningar (Deposits) ur api.fiscaldata.treasury.gov, alla tre kategorinamn.
python3 -I hamta_dts.py <ut.csv>"""
import sys, json, csv, urllib.request, urllib.parse
B = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/deposits_withdrawals_operating_cash"
KAT = ["Customs and Certain Excise Taxes", "DHS - Customs and Certain Excise Taxes", "DHS - Customs Duties, Taxes, and Fees"]
rows = []
for k in KAT:
    page = 1
    while True:
        q = {"filter": f"transaction_type:eq:Deposits,transaction_catg:eq:{k}", "sort": "record_date", "page[size]": "10000", "page[number]": str(page)}
        d = json.load(urllib.request.urlopen(B + "?" + urllib.parse.urlencode(q, safe=":,[]"), timeout=120))
        rows += d["data"]
        if page >= d["meta"]["total-pages"]: break
        page += 1
import datetime, hashlib, os
sista = max(r["record_date"] for r in rows)
if (datetime.date.today() - datetime.date.fromisoformat(sista)).days > 10:
    sys.exit(f"AVBRYT: sista post {sista} är äldre än 10 dagar; kontrollera om kategorinamnet bytts")
if os.path.exists(sys.argv[1]):
    import csv as _c; gamla = {(r["record_date"], r["today_musd"]) for r in _c.DictReader(open(sys.argv[1]))}
    nya = {(r["record_date"], str(r["transaction_today_amt"])) for r in rows}
    if not gamla <= nya: sys.exit(f"AVBRYT: {len(gamla - nya)} tidigare poster har ändrats eller försvunnit")
with open(sys.argv[1], "w", newline="") as f:
    w = csv.writer(f); w.writerow(["record_date", "transaction_catg", "account_type", "today_musd", "mtd_musd", "fytd_musd"])
    for r in rows: w.writerow([r["record_date"], r["transaction_catg"], r["account_type"], r["transaction_today_amt"], r["transaction_mtd_amt"], r["transaction_fytd_amt"]])
print(len(rows), "rader", rows[0]["record_date"], "..", rows[-1]["record_date"])
print("sha256", hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest())
