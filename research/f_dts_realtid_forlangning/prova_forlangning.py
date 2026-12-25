"""Prövar förlängningen av F_DTS v1.1 på PÅHITTADE framtida siffror. Säger inget om verkligheten.
Förlänger den riktiga tullserien till 2036-03-14 med påhittade dagar, kör den låsta regeln och sedan utvardera_forlangning.py.
python3 -I prova_forlangning.py <mapp med v1.1> <mapp med förlängningen> <tom arbetsmapp>"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

P, F, UT = (os.path.abspath(x) for x in sys.argv[1:4]); os.makedirs(UT, exist_ok=True); PY = [sys.executable, "-B", "-I", "-W", "ignore"]
D = pd.read_csv(f"{P}/dts_customs_daily.csv", dtype=str); SISTA = pd.Timestamp(D["record_date"].max()); NY = "DHS - Customs Duties, Taxes, and Fees"
K = pd.DataFrame(dict(t=pd.bdate_range(SISTA + pd.Timedelta(days=1), "2036-03-14"))); K["m"] = K.t.dt.to_period("M"); K["nr"] = K.groupby("m").cumcount() + 1
FORSTA_MTD = float(D[pd.to_datetime(D["record_date"]).dt.to_period("M") == K.m[0]]["mtd_musd"].iloc[-1])
# en våg får inte ligga ett år efter en annan: då är jämförelsemånaderna också höga och regeln ger inte HIGH
VAG = dict(a=("2028-03", "2028-05"), b=("2029-06", "2029-08"), c=("2032-04", "2032-06"), t1=("2027-03", "2027-05"), t2=("2028-06", "2028-08"), t3=("2029-02", "2029-04"), lang=("2028-03", "2028-09"), sen=("2029-11", "2030-01"))


def kor(*a): r = subprocess.run(PY + [str(x) for x in a], capture_output=True, text=True); return r.returncode, r.stdout + r.stderr


def state(namn, vagor, lucka=None):
    k = K.copy(); niva = pd.Series(1.0, k.m.unique())
    for v in vagor: niva[VAG[v][0]:VAG[v][1]] = 2.5
    k["x"] = (k.nr.eq(16).map({True: 16000, False: 400}) * k.m.map(niva)).round(); k["mtd"] = k.groupby("m").x.cumsum(); k.loc[k.m == k.m[0], "mtd"] += FORSTA_MTD
    if lucka: k = k[~((k.m == pd.Period(lucka, "M")) & (k.nr == 5))]                       # en dag saknas men finns kvar i månadens summa
    n = pd.DataFrame({"record_date": k.t.dt.strftime("%Y-%m-%d"), "transaction_catg": NY, "account_type": "Treasury General Account (TGA)", "today_musd": k.x.astype(int).astype(str), "mtd_musd": k.mtd.astype(int).astype(str), "fytd_musd": "0"})
    d, s = f"{UT}/dts_{namn}.csv", f"{UT}/state_{namn}.csv"; pd.concat([D, n]).to_csv(d, index=False); r = kor(f"{P}/f_dts_realtid_v1.py", d, s); assert r[0] == 0, r[1]; return s


def fr(namn, manader):
    f, g = f"{UT}/fr_{namn}.csv", f"{UT}/fr_tom.csv"; pd.DataFrame([dict(document_number=f"{m}-{k}", publication_date=f"{m}-10") for m in manader for k in range(4)], columns=["document_number", "publication_date"]).to_csv(f, index=False)
    pd.DataFrame(columns=["document_number", "publication_date"]).to_csv(g, index=False); return f, g


def dom(namn, s, ar, dok): u = f"{UT}/{namn}_{ar}.json"; r = kor(f"{F}/utvardera_forlangning.py", "dom", s, ar, *dok, u); return r[0], (json.load(open(u, encoding="utf-8")) if r[0] == 0 else None), r[1]


krav = lambda s, ar: kor(f"{F}/utvardera_forlangning.py", "krav", s, ar)
FOLJER, MELLAN = fr("foljer", ["2028-02", "2029-05", "2032-03"]), fr("mellan", ["2027-06", "2028-12", "2030-03", "2031-02", "2032-11"]); TIDIG = fr("tidig", ["2027-02", "2028-05", "2029-01"])
with ThreadPoolExecutor(4) as e: S = dict(zip(("tre", "tva", "tidig3", "delad", "inga"), e.map(lambda a: state(*a), [("tre", "abc"), ("tva", "ab"), ("tidig3", ("t1", "t2", "t3")), ("delad", ("lang", "sen"), "2028-06"), ("inga", "")])))
R = []; T = lambda n, v: R.append((n, bool(v)))
k = {a: krav(S["tre"], a) for a in (2031, 2032, 2033, 2036)}; T("två perioder sedda: vänta, 2031 och 2032", k[2031][0] == k[2032][0] == 3 and "VÄNTA" in k[2031][1])
T("tredje perioden sedd: kraven uppfyllda i februari 2033", k[2033][0] == 0 and "2033: 73 giltiga månader, 3 HIGH-perioder" in k[2033][1]); T("den årliga kontrollen visar aldrig något samband", not any(w in x[1] for x in k.values() for w in ("AUC", "placebo", "STÖDD")))
r = dom("vantar", S["tre"], 2032, FOLJER); T("ingen dom går att få för tidigt", r[0] == 3 and r[1] is None and "inte lästa" in r[2])
a, b = dom("foljer", S["tre"], 2033, FOLJER), dom("mellan", S["tre"], 2033, MELLAN); T("kan ge STÖDD", a[0] == 0 and a[1]["dom"] == "STÖDD" and a[1]["giltiga_manader"] == 73); T("kan ge EJ STÖDD", b[0] == 0 and b[1]["dom"] == "EJ STÖDD")
c = dom("sent", S["tre"], 2036, FOLJER); lika = lambda x, y: all(x[f] == y[f] for f in ("dom", "AUC", "placebo_p", "giltiga_manader", "episoder", "handelser")); T("tre år för sent ger samma slutmånad och dom", c[0] == 0 and c[1]["forlangning"]["slutar"] == 2033 and lika(a[1], c[1]))
r, q = krav(S["tidig3"], 2031), dom("tidig3", S["tidig3"], 2031, TIDIG); T("tre perioder redan 2030: v1.1:s dom gäller och förlängningen vägrar", r[0] == 4 and q[0] == 4 and q[1] is None)
u = f"{UT}/v11_tidig3.json"; v = kor(f"{P}/utvardera_v1_1.py", S["tidig3"], *TIDIG, u); T("v1.1 gav då också en dom", v[0] == 0 and not json.load(open(u, encoding="utf-8"))["dom"].startswith("OAVGJORT (låg"))
sys.path.insert(0, F); import utvardera_forlangning as U
st = pd.read_csv(S["delad"]); s = pd.Series(st.state.values, pd.PeriodIndex(st.manad, freq="M"))[pd.Period("2027-02", "M"):pd.Period("2036-02", "M")]; n1, n2 = U.rakna(s, False), U.rakna(s, True); T(f"en lucka mitt i en våg ger ingen extra period (v1.1:s räkning {len(n1[1])}, förlängningens {len(n2[1])})", len(n1[1]) == 3 and len(n2[1]) == 2)
x = pd.Series(["UNKNOWN", "HIGH", "UNKNOWN", "UNKNOWN", "HIGH", "NORMAL", "HIGH", "UNKNOWN", "NORMAL", "HIGH"], pd.period_range("2027-02", periods=10, freq="M")); T("räkningen för hand: 3 perioder, 6 giltiga månader", U.rakna(x) == (6, ["2027-03", "2027-08", "2027-11"]) and len(U.rakna(x, False)[1]) == 4)
r = krav(S["inga"], 2036); T("utan perioder väntar provet vidare", r[0] == 3)
kod = open(f"{P}/utvardera_v1_1.py", encoding="utf-8").read(); T("bara slutmånaden byts i v1.1:s kod", kod.count(U.RAD) == 1); kopia = f"{UT}/v11_2033.py"; open(kopia, "w", encoding="utf-8").write(kod.replace("2030-02", "2033-02")); w = f"{UT}/v11_2033.json"; kor(kopia, S["tre"], *FOLJER, w); T("samma tal som v1.1:s kod med slutmånaden bytt för hand", lika(json.load(open(w, encoding="utf-8")), a[1]))
r = krav(f"{P}/f_dts_state_historik_insample.csv", 2031); T("för gammal datafil stoppas", r[0] == 1 and "AVBRYT" in r[1]); T("före 2031 stoppas", krav(S["tre"], 2030)[0] == 1)
o = pd.read_csv(f"{UT}/dts_tre.csv", dtype=str); o.loc[100, "today_musd"] = "999999"; o.to_csv(f"{UT}/andrad.csv", index=False); r = kor(f"{F}/utvardera_forlangning.py", "foga", f"{P}/dts_customs_daily.csv", f"{UT}/andrad.csv", f"{UT}/fogad.csv"); T("ändrad gammal rad: den låsta raden gäller", r[0] == 0 and "bort: 2" in r[1] and pd.read_csv(f"{UT}/fogad.csv", dtype=str).equals(pd.read_csv(f"{UT}/dts_tre.csv", dtype=str)))
for n, ok in R: print("OK " if ok else "FEL", n)
print("STÖDD-fallet:", {f: a[1][f] for f in ("AUC", "placebo_p", "episoder")}, "| EJ STÖDD-fallet:", {f: b[1][f] for f in ("AUC", "placebo_p", "episoder")}); print(sum(ok for _, ok in R), "av", len(R)); sys.exit(0 if all(ok for _, ok in R) else 1)
