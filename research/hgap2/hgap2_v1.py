"""H-GAP-2 v1 (CLAUDE-CODE 2026-12-18). Monetiseringsregel för djupa OTM-putar. FÖRREGISTRERAD; körs direkt på Patriks order.
Patrik 2026-12-18 till Claude: "30% otm puts ska inte hållas till förfall vid krasch. Sälj vid hög +80 implied vol"
Tolkning (låst): implied vol = volatilitetsindex vid stängning (VXO 1986-1989, VIX 1990-), utlösare IV >= 80. Putens egen modell-IV redovisas som känslighet.
Lager: 3-månaders europeisk put, K = 0,70 x S0, köps vid stängning första handelsdag i kvartalets rullmånad, förfaller vid nästa rulldag.
Tre faser: rullmånader {1,4,7,10}, {2,5,8,11}, {3,6,9,12}. Ingen återköpt put efter försäljning förrän nästa rulldag.
Prissättning: Black-Scholes, r = q = 0, sigma = IV/100 + LUTNING x max(ln(S/K), 0) (skevhet; LUTNING 0,6 primär, 0,4 och 0,8 känslighet).
Köp till mitt x (1 + SPREAD), sälj till mitt x (1 - SPREAD); SPREAD 10 % primär, 25 % känslighet. Daglig marknadsvärdering till mitt.
Hypotes H-GAP-2: regeln SÄLJ80 ger större sammanlagd utbetalning än HÅLL (till förfall) i alla tre faser i primärscenariot och
i minst 7 av 9 scenarier (lutning x spread inkl. 0 % spread) i fas 0. Sekundärt, beskrivande: är lagret självfinansierande (utbetalning/premie),
och vad gör det med köp och behåll 100 % (prisindex, kassa 0 %, putar för hela portföljvärdet vid varje rulldag)?
Domen bygger på 3 krisepisoder (1987, 2008, 2020) och är därför mekanikkontroll, inte belägg. Data 1986-2025 är berörd.
Kör: python3 -I hgap2_v1.py run <GSPC.json> <VXOCLS.csv> <VIXCLS.csv> | selftest"""
import sys, json, datetime as dt
import numpy as np, pandas as pd
from math import log, sqrt, erf

KF, SLOPE, SPREAD, TRIG, START, SLUT = 0.70, 0.6, 0.10, 80.0, "1986-01-01", "2025-12-31"
FASER = {0: (1, 4, 7, 10), 1: (2, 5, 8, 11), 2: (3, 6, 9, 12)}

def N(x): return 0.5 * (1 + erf(x / sqrt(2)))

def bs_put(S, K, T, sig):
    if T <= 0 or sig <= 0: return max(K - S, 0.0)
    d1 = (log(S / K) + 0.5 * sig * sig * T) / (sig * sqrt(T)); d2 = d1 - sig * sqrt(T)
    return K * N(-d2) - S * N(-d1)

def sigma(iv, S, K, slope): return iv / 100 + slope * max(log(S / K), 0.0)

def load_spx(p):
    d = json.load(open(p)); r = d["chart"]["result"][0]
    idx = pd.to_datetime([dt.datetime.fromtimestamp(t, dt.timezone.utc).date() for t in r["timestamp"]])
    s = pd.Series(r["indicators"]["quote"][0]["close"], index=idx).dropna(); return s[~s.index.duplicated(keep="last")]

def load_fred(p):
    d = pd.read_csv(p, na_values="."); d.columns = ["d", "v"]; d["d"] = pd.to_datetime(d["d"]); return d.dropna().set_index("d")["v"]

def iv_serie(vxo, vix, idx):
    s = pd.concat([vxo[vxo.index < "1990-01-01"], vix[vix.index >= "1990-01-01"]])
    return s.reindex(idx).ffill()            # saknad indexdag: senast kända stängning

def rulldagar(px, man):
    first = px.groupby([px.index.year, px.index.month]).head(1)
    return [d for d in first.index if d.month in man]

def fonster(px, fas):
    rd = [d for d in rulldagar(px, FASER[fas]) if d >= pd.Timestamp(START)]
    return [(a, b) for a, b in zip(rd[:-1], rd[1:]) if b <= pd.Timestamp(SLUT)]

def kor_fonster(px, iv, a, b, regel, slope, spread, trig):
    """Returnerar dict: premie och utbetalning i andel av S0, försäljningsdag, daglig mittvärdering av puten (andel av S0)."""
    seg = px.loc[a:b]; n = len(seg) - 1; S0 = seg.iloc[0]; K = KF * S0
    mid0 = bs_put(S0, K, n / 252, sigma(iv.loc[a], S0, K, slope)); prem = mid0 * (1 + spread)
    mtm = [mid0]; salt = None; utb = 0.0
    for i in range(1, n + 1):
        d = seg.index[i]; S = seg.iloc[i]; T = (n - i) / 252
        if salt is not None: mtm.append(0.0); continue
        m = bs_put(S, K, T, sigma(iv.loc[d], S, K, slope))
        if i == n: utb = max(K - S, 0.0); mtm.append(utb); break
        if regel == "SALJ" and iv.loc[d] >= trig:
            utb = m * (1 - spread); salt = (str(d.date()), round(float(S / K), 3), round(float(iv.loc[d]), 2), round(float(sigma(iv.loc[d], S, K, slope)), 3))
            mtm.append(utb); continue
        mtm.append(m)
    return dict(prem=prem / S0, utb=utb / S0, salt=salt, mtm=np.array(mtm) / S0, seg=seg, utb_forfall=max(K - seg.iloc[-1], 0.0) / S0,
                min_S_K=round(float(seg.min() / K), 3))

def portfolj(px, iv, fas, regel, slope, spread, trig):
    """Köp och behåll 100 % med putar på hela portföljvärdet; premien dras från aktiedelen; intäkt i kassa (0 %) till nästa rulldag."""
    V = 1.0; dag = []; rad = []
    for a, b in fonster(px, fas):
        if regel == "INGEN":
            seg = px.loc[a:b]; v = V * seg / seg.iloc[0]; dag.append(v.iloc[1:] if dag else v); V = float(v.iloc[-1]); continue
        r = kor_fonster(px, iv, a, b, regel, slope, spread, trig); seg = r["seg"]; S0 = seg.iloc[0]
        npu = V / S0; enh = (V - npu * r["prem"] * S0) / S0
        # mtm i andel av S0; efter försäljning ligger intäkten i kassa
        kassa = np.zeros(len(seg));
        if r["salt"] is not None:
            j = seg.index.get_loc(pd.Timestamp(r["salt"][0])); kassa[j:] = npu * r["utb"] * S0
        putv = npu * r["mtm"] * S0; putv = np.where(kassa > 0, 0.0, putv)
        v = pd.Series(enh * seg.values + putv + kassa, index=seg.index)
        dag.append(v.iloc[1:] if dag else v); V = float(v.iloc[-1])
        rad.append(dict(start=str(a.date()), prem_bp=round(r["prem"] * 1e4, 2), utb_bp=round(r["utb"] * 1e4, 1), salt=r["salt"],
                        utb_forfall_bp=round(r["utb_forfall"] * 1e4, 1), min_S_K=r["min_S_K"]))
    s = pd.concat(dag); ar = (s.index[-1] - s.index[0]).days / 365.25
    m = dict(arsavk=round(float(s.iloc[-1] ** (1 / ar) - 1), 4), maxdd=round(float((s / s.cummax() - 1).min()), 3), slutvarde=round(float(s.iloc[-1]), 3),
             period=[str(s.index[0].date()), str(s.index[-1].date())])
    for nm, (x, y) in {"1987-10": ("1987-10-01", "1987-12-31"), "2008-09..2009-03": ("2008-09-01", "2009-03-31"), "2020-02-15..04-15": ("2020-02-15", "2020-04-15")}.items():
        z = s[(s.index >= x) & (s.index <= y)]; base = s[s.index < x].iloc[-1]
        m.setdefault("kris_min_mot_start", {})[nm] = round(float(z.min() / base - 1), 3)
    return m, rad

def summera(px, iv, fas, regel, slope, spread, trig):
    P = U = 0.0; ep = []
    for a, b in fonster(px, fas):
        r = kor_fonster(px, iv, a, b, regel, slope, spread, trig); P += r["prem"]; U += r["utb"]
        if r["utb"] > 0: ep.append(dict(start=str(a.date()), utb_bp=round(r["utb"] * 1e4, 1), salt=r["salt"], utb_om_hall_till_forfall_bp=round(r["utb_forfall"] * 1e4, 1)))
    n = len(fonster(px, fas))
    return dict(n_fonster=n, premie_bp_per_ar=round(P * 1e4 / (n * 63 / 252), 2), utbetalning_bp_summa=round(U * 1e4, 1), premie_bp_summa=round(P * 1e4, 1),
                utb_per_premie=round(U / P, 3) if P else None, episoder=ep)

def run(pspx, pvxo, pvix):
    import hashlib
    h = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
    px = load_spx(pspx); px = px[(px.index >= "1985-12-01") & (px.index <= SLUT)]
    iv = iv_serie(load_fred(pvxo), load_fred(pvix), px.index)
    res = {"indata": {"GSPC_yahoo_flaggad_sista_utvag": h(pspx), "VXOCLS": h(pvxo), "VIXCLS": h(pvix)},
           "konvention": "IV = VXO t.o.m. 1989, VIX fr.o.m. 1990, stängning; BS r=q=0; sigma = IV/100 + lutning*max(ln(S/K),0)", "primar": {}, "scenarier_fas0": {}, "trosklar_fas0": {}, "portfolj": {}}
    for f in FASER:
        res["primar"][f"fas{f}"] = {rg: summera(px, iv, f, rg, SLOPE, SPREAD, TRIG) for rg in ("HALL", "SALJ")}
    ok = 0
    for sl in (0.4, 0.6, 0.8):
        for sp in (0.0, 0.10, 0.25):
            hh = summera(px, iv, 0, "HALL", sl, sp, TRIG); ss = summera(px, iv, 0, "SALJ", sl, sp, TRIG)
            res["scenarier_fas0"][f"lutning{sl}_spread{sp}"] = dict(HALL_utb_per_premie=hh["utb_per_premie"], SALJ_utb_per_premie=ss["utb_per_premie"],
                                                                     HALL_utb=hh["utbetalning_bp_summa"], SALJ_utb=ss["utbetalning_bp_summa"], premie_bp_per_ar=ss["premie_bp_per_ar"])
            ok += ss["utbetalning_bp_summa"] > hh["utbetalning_bp_summa"]
    for t in (50, 60, 70, 80, 90, 100):
        s = summera(px, iv, 0, "SALJ", SLOPE, SPREAD, t); res["trosklar_fas0"][str(t)] = dict(utb_per_premie=s["utb_per_premie"], utb_bp_summa=s["utbetalning_bp_summa"])
    alla_faser = all(res["primar"][f"fas{f}"]["SALJ"]["utbetalning_bp_summa"] > res["primar"][f"fas{f}"]["HALL"]["utbetalning_bp_summa"] for f in FASER)
    res["dom_H_GAP_2"] = "stödd" if alla_faser and ok >= 7 else ("ej stödd" if not alla_faser and ok <= 2 else "ej avgjord")
    res["dom_underlag"] = dict(alla_tre_faser=alla_faser, scenarier_salj_battre=f"{ok}/9")
    for f in FASER:
        res["portfolj"][f"fas{f}"] = {}
        for rg in ("INGEN", "HALL", "SALJ"):
            m, rad = portfolj(px, iv, f, rg, SLOPE, SPREAD, TRIG); res["portfolj"][f"fas{f}"][rg] = m
    print(json.dumps(res, ensure_ascii=False, indent=1))

def selftest():
    ok = []
    S, K, T, s = 100.0, 70.0, 0.25, 0.2
    c = bs_put(S, K, T, s) + S - K; d1 = (log(S / K) + 0.5 * s * s * T) / (s * sqrt(T)); call = S * N(d1) - K * N(d1 - s * sqrt(T))
    ok.append(("put-call-paritet r=q=0", abs(c - call) < 1e-10))
    ok.append(("förfall ger inneboende värde", bs_put(60, 70, 0, 0.3) == 10.0 and bs_put(80, 70, 0, 0.3) == 0.0))
    ok.append(("skevhet noll vid och under K", sigma(20, 70, 70, 0.6) == 0.2 and sigma(20, 60, 70, 0.6) == 0.2 and abs(sigma(20, 100, 70, 0.6) - (0.2 + 0.6 * log(100 / 70))) < 1e-12))
    idx = pd.bdate_range("1985-12-02", "1990-12-31"); rng = np.random.default_rng(1)
    px = pd.Series(100 * np.exp(np.cumsum(rng.normal(0.0003, 0.01, len(idx)))), index=idx); iv = pd.Series(20.0, index=idx)
    f0 = fonster(px, 0); ok.append(("fas 0 rullar jan/apr/jul/okt, första handelsdag", all(a.month in (1, 4, 7, 10) and a == px[px.index.to_period("M") == a.to_period("M")].index[0] for a, _ in f0)))
    a, b = f0[2]; r1 = kor_fonster(px, iv, a, b, "SALJ", 0.6, 0.1, 80); r2 = kor_fonster(px, iv, a, b, "HALL", 0.6, 0.1, 80)
    ok.append(("ingen försäljning när IV < tröskel (SÄLJ = HÅLL)", r1["salt"] is None and r1["utb"] == r2["utb"]))
    iv2 = iv.copy(); j = px.loc[a:b].index[10]; iv2.loc[j] = 85.0; r3 = kor_fonster(px, iv2, a, b, "SALJ", 0.6, 0.0, 80)
    S = px.loc[j]; K = 0.7 * px.loc[a]; n = len(px.loc[a:b]) - 1
    ok.append(("försäljning dag med IV >= 80 till BS-mitt (spread 0)", r3["salt"][0] == str(j.date()) and abs(r3["utb"] * px.loc[a] - bs_put(S, K, (n - 10) / 252, sigma(85, S, K, 0.6))) < 1e-9))
    m0, _ = portfolj(px, iv, 0, "INGEN", 0.6, 0.1, 80); ok.append(("INGEN = prisindex", abs(m0["slutvarde"] - round(float(px.loc[f0[-1][1]] / px.loc[f0[0][0]]), 3)) < 1e-3))
    ok.append(("premie köps till mitt x 1,1", abs(r2["prem"] * px.loc[a] - 1.1 * bs_put(px.loc[a], 0.7 * px.loc[a], n / 252, sigma(20, px.loc[a], 0.7 * px.loc[a], 0.6))) < 1e-12))
    for nm, v in ok: print(("OK  " if v else "FEL ") + nm)
    return all(v for _, v in ok)

if __name__ == "__main__":
    if sys.argv[1] == "selftest": sys.exit(0 if selftest() else 1)
    run(*sys.argv[2:5])
