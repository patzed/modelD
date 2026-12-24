"""Prövar F_DTS v1.1 på PÅHITTADE framtida siffror: kan provet över huvud taget ge en dom? Säger inget om verkligheten.
Förlänger den riktiga serien från sista posten till 2030-03-14 med påhittade dagar och kör den låsta regeln och båda utvärderingarna.
python3 -I prova_v1_1.py <mapp med v1.1> <utvardera_v1.py> <tom arbetsmapp>"""
import sys, os, json, subprocess
import numpy as np, pandas as pd

P, V1, UT = sys.argv[1:4]; os.makedirs(UT, exist_ok=True)
D = pd.read_csv(f"{P}/dts_customs_daily.csv", dtype=str); SISTA = pd.Timestamp(D["record_date"].max()); NY = "DHS - Customs Duties, Taxes, and Fees"
DAGAR = pd.bdate_range(SISTA + pd.Timedelta(days=1), "2030-03-14"); M = pd.PeriodIndex(DAGAR, freq="M")
TOPPAR = [("2027-03", "2027-05"), ("2028-06", "2028-08"), ("2029-02", "2029-04")]      # tre påhittade tullvågor

def dts(namn, toppar, lucka=None):
    niva = {m: 1.0 for m in M.unique()}
    for a, b in toppar:
        for m in pd.period_range(a, b, freq="M"): niva[m] = 2.5
    mtd = float(D[pd.to_datetime(D["record_date"]).dt.to_period("M") == M[0]]["mtd_musd"].iloc[-1]) if (pd.to_datetime(D["record_date"]).dt.to_period("M") == M[0]).any() else 0.0
    rader, forra = [], M[0]
    for i, (t, m) in enumerate(zip(DAGAR, M)):
        if m != forra: mtd, forra = 0.0, m
        nr = int((M[:i] == m).sum()) + 1; x = round((16000 if nr == 16 else 400) * niva[m]); mtd += x
        if lucka and m == pd.Period(lucka, "M") and nr == 5: continue                    # en dag saknas men finns kvar i månadens summa
        rader.append([str(t.date()), NY, "Treasury General Account (TGA)", str(x), str(int(mtd)), "0"])
    f = f"{UT}/dts_{namn}.csv"; pd.concat([D, pd.DataFrame(rader, columns=D.columns)]).to_csv(f, index=False); return f

def fr(namn, manader):
    a = [dict(document_number=f"{namn}-{m}-{k}", publication_date=f"{m}-10") for m in manader for k in range(4)]
    f, g = f"{UT}/fr_{namn}.csv", f"{UT}/fr_tom.csv"; pd.DataFrame(a, columns=["document_number", "publication_date"]).to_csv(f, index=False)
    pd.DataFrame(columns=["document_number", "publication_date"]).to_csv(g, index=False); return f, g

def kor(namn, toppar, dokument, lucka=None):
    s = f"{UT}/state_{namn}.csv"; r = {}; py = [sys.executable, "-B", "-I", "-W", "ignore"]
    subprocess.run(py + [f"{P}/f_dts_realtid_v1.py", dts(namn, toppar, lucka), s], check=True, capture_output=True); a, b = fr(namn, dokument)
    for v, k in (("v1", V1), ("v1.1", f"{P}/utvardera_v1_1.py")):
        u = f"{UT}/{namn}_{v}.json"; subprocess.run(py + [k, s, a, b, u], check=True, capture_output=True); r[v] = json.load(open(u, encoding="utf-8"))
    t = pd.read_csv(s).set_index("manad"); r["kand_2030_02"] = t.loc["2030-02", "kand_fran"]; return r

R = {"tre vågor, dokumenten följer vågorna": kor("foljer", TOPPAR, ["2027-02", "2028-05", "2029-01"]),
     "tre vågor, dokumenten ligger mellan vågorna": kor("mellan", TOPPAR, ["2027-11", "2028-01", "2029-09", "2029-11"]),
     "inga vågor": kor("inga", [], ["2027-06"]),
     "tre vågor, en dag saknas i Treasurys data": kor("lucka", TOPPAR, ["2027-02", "2028-05", "2029-01"], lucka="2027-08")}
for n, r in R.items():
    print(n)
    for v in ("v1", "v1.1"): x = r[v]; print(f"   {v:4s} giltiga {x['giltiga_manader']}, perioder {x['episoder']}, AUC {x['AUC']}, p {x['placebo_p']}: {x['dom']}")
f, m, i, l = R.values()
K = [("v1 ger aldrig en dom, inte ens utan luckor", all("låg styrka: 35" in r["v1"]["dom"] for r in (f, m, i))),
     ("v1.1 rymmer 37 månader", all(r["v1.1"]["giltiga_manader"] == 37 for r in (f, m, i))),
     ("v1.1 kan ge STÖDD", f["v1.1"]["dom"] == "STÖDD"), ("v1.1 kan ge EJ STÖDD", m["v1.1"]["dom"] == "EJ STÖDD"),
     ("utan tre perioder blir det fortfarande oavgjort", i["v1.1"]["dom"].startswith("OAVGJORT (låg styrka: 37")),
     ("en saknad dag kostar sex månader och därmed domen", l["v1.1"]["giltiga_manader"] == 31 and l["v1.1"]["dom"].startswith("OAVGJORT (låg styrka: 31")),
     ("februari 2030 är känd före slutkörningen 2030-03-15", f["kand_2030_02"] < "2030-03-15")]
for n, ok in K: print("OK " if ok else "FEL", n)
print(sum(ok for _, ok in K), "av", len(K)); sys.exit(0 if all(ok for _, ok in K) else 1)
