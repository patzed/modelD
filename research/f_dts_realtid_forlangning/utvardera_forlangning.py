"""Förlängning av F_DTS realtid v1.1 efter 2030 (förregistrerad 2026-12-25, se FORREG_F_DTS_REALTID_FORLANGNING.md). Forskning, inte produktion.
Används bara om v1.1 i mars 2030 ger "OAVGJORT (låg styrka ...)". Provet fortsätter då tills minst 36 giltiga månader och 3 HIGH-perioder har setts,
kontrollerat en gång om året på månaderna 2027-02..februari. Stoppet beror bara på tulldata. Dokumenten i Federal Register läses först när kraven är
uppfyllda, och domen räknas av v1.1:s egen låsta kod, där bara slutmånaden byts. Körs programmet flera år för sent ger det ändå samma slutmånad och dom.
En HIGH-period räknas strängare än i v1.1: HIGH på båda sidor om enbart UNKNOWN-månader är samma period, så att en lucka i data inte ger en extra.
python3 -I utvardera_forlangning.py krav <state.csv> <år>
python3 -I utvardera_forlangning.py dom  <state.csv> <år> <fr_presdoc_hts.csv> <fr_ustr_301.csv> <ut.json>
python3 -I utvardera_forlangning.py foga <låst dts.csv> <nyhämtad dts.csv> <ut.csv>    (bara om Treasury har ändrat gamla rader)
Slutkod: 0 = kraven är uppfyllda / klart, 3 = vänta till nästa år, 4 = v1.1:s dom från 2030 gäller, 1 = fel."""
import sys, os, json, hashlib, subprocess, tempfile
import pandas as pd

V11 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "f_dts_realtid_v1_1", "utvardera_v1_1.py")
V11_SHA = "3af37bb57c78df693ff6d74b135b1c5f81bfe9c16a20f87c2bf146bd4811c9c0"
RAD = 'SLUT = pd.Period("2030-02", "M")'
START, V11_AR, FORSTA_AR, MIN_MANADER, MIN_PERIODER = pd.Period("2027-02", "M"), 2030, 2031, 36, 3
feb = lambda ar: pd.Period(f"{ar}-02", "M")


def las(fil, ar):
    st = pd.read_csv(fil); s = pd.Series(st["state"].values, pd.PeriodIndex(st["manad"], freq="M"))
    if ar < FORSTA_AR: sys.exit(f"AVBRYT: förlängningen börjar {FORSTA_AR}. Till och med {V11_AR} gäller v1.1.")
    if s.index.max() <= feb(ar): sys.exit(f"AVBRYT: tulldata slutar {s.index.max()}. Februari {ar} är inte komplett.")
    return s.reindex(pd.period_range(START, feb(ar), freq="M")).fillna("UNKNOWN")


def rakna(s, strang=True):
    """(antal giltiga månader, första månaden i varje HIGH-period)."""
    v = s[s != "UNKNOWN"] if strang else s; h = v == "HIGH"
    return int(s.isin(["HIGH", "NORMAL"]).sum()), [str(m) for m in v.index[h & ~h.shift(1, fill_value=False)]]


def kontroller(s, ar):
    """Läget varje februari från 2030. År 2030 räknas som i v1.1, eftersom det avgör om v1.1 gav en dom."""
    R = []
    for a in range(V11_AR, ar + 1):
        n, st = rakna(s[s.index <= feb(a)], strang=a > V11_AR); R.append(dict(ar=a, giltiga_manader=n, perioder=len(st), starter=st, uppfyllt=n >= MIN_MANADER and len(st) >= MIN_PERIODER))
    return R


def krav(fil, ar):
    """(slutår eller None, listan). Slutåret är det första då kraven var uppfyllda."""
    R = kontroller(las(fil, ar), ar); return next((r["ar"] for r in R if r["uppfyllt"]), None), R


def dom(fil, ar, f1, f2, ut):
    slut, R = krav(fil, ar)
    if slut is None: print("KRAVEN ÄR INTE UPPFYLLDA. Ingen dom. Dokumenten är inte lästa."); return 3
    if slut == V11_AR: print("V1.1:S DOM FRÅN 2030 GÄLLER. Förlängningen används inte."); return 4
    kod = open(V11, encoding="utf-8").read()
    if hashlib.sha256(kod.encode()).hexdigest() != V11_SHA or kod.count(RAD) != 1: sys.exit("AVBRYT: utvardera_v1_1.py är inte den låsta filen.")
    with tempfile.TemporaryDirectory() as k:
        p = os.path.join(k, "v1_1_med_ny_slutmanad.py"); open(p, "w", encoding="utf-8").write(kod.replace(RAD, f'SLUT = pd.Period("{feb(slut)}", "M")'))
        r = subprocess.run([sys.executable, "-B", "-I", "-W", "ignore", p, fil, f1, f2, os.path.join(k, "ut.json")], capture_output=True, text=True)
        if r.returncode: sys.exit("AVBRYT: v1.1:s kod gick inte att köra.\n" + r.stderr[-1500:])
        res = json.load(open(os.path.join(k, "ut.json"), encoding="utf-8"))
    res.update(version="1.1 förlängd", korningar=f"stoppad vid första februari då kraven var uppfyllda, månader {START}..{feb(slut)}", forlangning=dict(slutar=slut, kontrollerat_ar=ar, lage_per_ar=R))
    json.dump(res, open(ut, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False)); return 0


def foga(last, ny, ut):
    """Låsta rader gäller till och med den låsta filens sista dag, nyhämtade rader därefter."""
    a, b = (pd.read_csv(f, dtype=str) for f in (last, ny)); g = a["record_date"].max(); k = ["record_date", "transaction_catg", "today_musd"]; mangd = lambda d: set(map(tuple, d[k].values)); gamla = b[b["record_date"] <= g]
    pd.concat([a, b[b["record_date"] > g]]).to_csv(ut, index=False); print(f"låsta rader till {g}: {len(a)}, nya rader: {len(b) - len(gamla)}, gamla rader som Treasury har ändrat, lagt till eller tagit bort: {len(mangd(a) ^ mangd(gamla))}"); return 0


if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]
    if c == "krav":
        slut, R = krav(a[0], int(a[1]))
        for r in R: print(f"{r['ar']}: {r['giltiga_manader']} giltiga månader, {r['perioder']} HIGH-perioder {r['starter']}" + (" UPPFYLLT" if r["uppfyllt"] else ""))
        print("VÄNTA: kontrollera igen nästa år. Dokumenten ska inte läsas." if slut is None else "V1.1:S DOM FRÅN 2030 GÄLLER. Förlängningen används inte." if slut == V11_AR else f"KRAVEN UPPFYLLDA, provet slutar februari {slut}. Kör dom."); sys.exit(3 if slut is None else 4 if slut == V11_AR else 0)
    if c == "dom": sys.exit(dom(a[0], int(a[1]), *a[2:5]))
    if c == "foga": sys.exit(foga(*a[:3]))
    sys.exit("okänt kommando")
