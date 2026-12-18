"""H-LEV-1 v1.1 (CLAUDE-CODE 2026-12-18; tillägg efter Muse 13:39 p.1-4 och Muse 13:55 avsn. 2 deleveraging). FÖRREGISTRERAD; körs först efter Muses kvittens.
Patrik 2026-12-18 till Claude: "AP7 den bästa pensionsfonder får ha upp till 150% exponering mot aktiemarknaden. Det får ni också."
Fråga: ger tillståndsberoende exponering i [0; 1,5] en bättre avvägning än köp och behåll och än konstant exponering med samma snittnivå?
Data: S&P 500 dagsstängning (Yahoo ^GSPC), Shiller månadsdata (utdelning, långränta). Huvudperiod 1928-1989 (ej använd för hävstångsstrategier),
sekundär 1990-2025 (berörd). Totalavkastning = prisavkastning + (D/P)/252 med Shillers senast kända månadsvärde (1 månads fördröjning).
Finansiering av lånad del (e-1)+ = Shillers långränta (1 månads fördröjning) + 0,50 %; kassa (1-e)+ ger 0 % (känslighet 2 %). tc 10 bp per exponeringsenhet.
v1.1: (1) daglig återbalansering till målandel kostar TC på driftbeloppet |e(1+r)/(1+e r) - e| varje dag;
(2) signaler beräknas på hela prisserien (uppvärmning före perioden), avkastning räknas bara i [start; slut]; effektiv start redovisas;
(3) indatahashar och Yahoo-flagga i utdata; Shiller 'Dividend' = årstakt (tolvmånaderssumma), 'Long Interest Rate' = % p.a., båda med 1 månads fördröjning;
(4) krisfönster 2020-02-15..2020-04-15 i både text och kod;
(5) tvångsavveckling: om hävstången efter dagens drift e(1+r)/(1+e r) > 2,0 sätts e = 1,0 från nästa dag med extra 50 bp på avvecklat belopp, tills nästa månadsslut.
"konstant_samma_snitt" är snitt i efterhand: beskrivande jämförelse, inte investerbar.
Kör: python3 -I hlev1_v1_1.py run <GSPC.json> <shiller.csv> <start> <slut> | selftest"""
import sys, json, datetime as dt
import numpy as np, pandas as pd
from math import sqrt

MARGIN_MAX, FORCE_TC = 2.0, 0.005
EMAX, SPREAD, TC, SIGMA_MAL, LAG_E, NBOOT, BLOCK_M, SEED = 1.5, 0.005, 0.001, 0.15, 0.25, 2000, 12, 20261218

def load_spx(p):
    d = json.load(open(p)); r = d["chart"]["result"][0]
    idx = pd.to_datetime([dt.datetime.fromtimestamp(t, dt.timezone.utc).date() for t in r["timestamp"]])
    s = pd.Series(r["indicators"]["quote"][0]["close"], index=idx).dropna(); return s[~s.index.duplicated(keep="last")]

def load_shiller(p):
    df = pd.read_csv(p, parse_dates=["Date"]).set_index("Date")
    dp = (df["Dividend"] / df["SP500"]).shift(1); rl = (df["Long Interest Rate"] / 100).shift(1)   # 1 månads fördröjning
    return dp, rl

def dagserie(m, idx):
    return m.reindex(m.index.union(idx)).sort_index().ffill().reindex(idx)

def manadsslut(px): return px.groupby([px.index.year, px.index.month]).tail(1).index

def exponeringar(px):
    """Alla exponeringar bestäms vid månadsslut med data t.o.m. den dagen och gäller från nästa handelsdag."""
    me = manadsslut(px); r = np.log(px).diff(); vol = r.rolling(63).std() * sqrt(252)
    sma = px.loc[me].rolling(10).mean()
    above = (px.loc[me] > sma)
    vt = (SIGMA_MAL / vol.loc[me]).clip(0, EMAX)
    E = {
        "kop_och_hall_100": pd.Series(1.0, index=me),
        "konstant_150": pd.Series(EMAX, index=me),
        "trend_100_25": above.map({True: 1.0, False: LAG_E}).where(sma.notna()),
        "trend_150_25": above.map({True: EMAX, False: LAG_E}).where(sma.notna()),
        "voltarget_15": vt,
        "trend_x_voltarget": vt.where(above, LAG_E).where(sma.notna()),
    }
    out = {}
    for k, e in E.items():
        d = e.reindex(px.index).shift(1).ffill()            # gäller från dagen efter månadsslut
        out[k] = d
    return out

def simulera(px, e, dp, rl, kassa=0.0, info=None):
    ret = px.pct_change(); m = e.notna() & ret.notna(); ret, e = ret[m], e[m].copy()
    dpd = dagserie(dp, ret.index).fillna(0.0) / 252; rld = dagserie(rl, ret.index).fillna(0.04)
    me = set(manadsslut(px))
    ev = e.values.copy(); rv = ret.values; out = np.empty(len(rv)); tvang = []
    forced = False; prev = ev[0]
    for i in range(len(rv)):
        ei = 1.0 if forced and ev[i] > 1.0 else ev[i]
        tc = abs(ei - prev) * TC if i else 0.0
        r = rv[i]; lan = max(ei - 1, 0.0); kas = max(1 - ei, 0.0)
        out[i] = ei * (r + dpd.iloc[i]) - lan * (rld.iloc[i] + SPREAD) / 252 + kas * kassa / 252 - tc
        drift = ei * (1 + r) / (1 + ei * r) if (1 + ei * r) > 0 else np.inf
        out[i] -= TC * abs(drift - ei) if np.isfinite(drift) else 0.0          # daglig återbalansering
        if ei > 1.0 and drift > MARGIN_MAX:
            out[i] -= FORCE_TC * (ei - 1.0); forced = True; tvang.append(str(ret.index[i].date()))
        if ret.index[i] in me: forced = False
        prev = ei
    if info is not None: info["tvangsavvecklingar"] = tvang
    return pd.Series(out, index=ret.index)

def matt(rs, e):
    w = (1 + rs).cumprod(); ar = len(rs) / 252; cagr = w.iloc[-1] ** (1 / ar) - 1; dd = (w / w.cummax() - 1).min()
    return dict(arsavk=round(float(cagr), 4), maxdd=round(float(dd), 3), avk_per_dd=round(float(cagr / abs(dd)), 3) if dd < 0 else None,
                sharpe0=round(float(rs.mean() / rs.std() * sqrt(252)), 3), varsta_dag=round(float(rs.min()), 4), varsta_dag_datum=str(rs.idxmin().date()),
                snittexponering=round(float(e.reindex(rs.index).mean()), 3), andel_dagar_over_100=round(float((e.reindex(rs.index) > 1.0001).mean()), 3),
                omsattning_per_ar=round(float(e.reindex(rs.index).diff().abs().sum() / ar), 2))

def boot_sharpe_diff(a, b):
    """Parad blockbootstrap på månadsavkastning, block 12 månader: Sharpe(a) - Sharpe(b)."""
    ma = (1 + a).groupby([a.index.year, a.index.month]).prod() - 1; mb = (1 + b).groupby([b.index.year, b.index.month]).prod() - 1
    x = np.c_[ma.values, mb.values]; n = len(x); rng = np.random.default_rng(SEED); out = []
    sh = lambda v: v.mean() / v.std() * sqrt(12)
    for _ in range(NBOOT):
        st = rng.integers(0, n - BLOCK_M + 1, int(np.ceil(n / BLOCK_M))); s = np.concatenate([x[k:k + BLOCK_M] for k in st])[:n]
        out.append(sh(s[:, 0]) - sh(s[:, 1]))
    return [round(float(sh(x[:, 0]) - sh(x[:, 1])), 3), round(float(np.quantile(out, 0.025)), 3), round(float(np.quantile(out, 0.975)), 3)]

def run(pspx, pshil, a, b):
    import hashlib
    h = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
    pxall = load_spx(pspx); dp, rl = load_shiller(pshil)
    E = exponeringar(pxall)
    start = max(max(e.first_valid_index() for e in E.values()), pd.Timestamp(a))
    px2 = pxall[pxall.index <= b]                     # uppvärmning före start; avkastning klipps till [start; slut]
    E = {k: v.reindex(px2.index) for k, v in E.items()}
    res = {"period_last": [a, b], "effektiv_start": None, "indata": {"GSPC_yahoo_flaggad_sista_utvag": h(pspx), "shiller_csv": h(pshil)},
           "konvention": "Shiller Dividend = årstakt, Long Interest Rate % p.a., båda 1 mån fördröjning; daglig återbalansering kostar TC; tvångsavveckling vid hävstång > 2,0",
           "rader": {}, "jamforelser": {}}
    R = {}
    def klipp(rs): return rs[rs.index >= start]
    for k, e in E.items():
        info = {}; rs = klipp(simulera(px2, e, dp, rl, info=info)); R[k] = rs; ek = e.reindex(rs.index)
        res["rader"][k] = matt(rs, ek); res["rader"][k]["tvangsavvecklingar"] = info["tvangsavvecklingar"]
        res["rader"][k]["kassa_2pct"] = matt(klipp(simulera(px2, e, dp, rl, 0.02)), ek)["arsavk"]
        if k not in ("kop_och_hall_100", "konstant_150"):
            ce = pd.Series(float(ek.mean()), index=e.index); rc = klipp(simulera(px2, ce, dp, rl))
            res["rader"][k]["konstant_samma_snitt_BESKRIVANDE"] = matt(rc, ce.reindex(rc.index))
            res["jamforelser"][k + "_vs_konstant_samma_snitt_sharpe"] = boot_sharpe_diff(rs, rc)
            res["jamforelser"][k + "_vs_kop_och_hall_sharpe"] = boot_sharpe_diff(rs, R["kop_och_hall_100"])
    res["effektiv_start"] = str(min(r.index[0] for r in R.values()).date())
    def d(ki): return "stödd" if ki[1] > 0 else ("ej stödd" if ki[2] <= 0 else "ej avgjord")
    res["dom"] = {k: d(v) for k, v in res["jamforelser"].items() if k.endswith("konstant_samma_snitt_sharpe")}
    for y0, y1 in (("1987-10-01", "1987-10-31"), ("1929-10-01", "1929-11-30"), ("2008-09-01", "2009-03-31"), ("2020-02-15", "2020-04-15")):
        for k, rs in R.items():
            x = rs[(rs.index >= y0) & (rs.index <= y1)]
            if len(x): res.setdefault("kriser", {}).setdefault(y0[:7], {})[k] = round(float((1 + x).prod() - 1), 3)
    print(json.dumps(res, ensure_ascii=False, indent=1))

def selftest():
    ok = []; rng = np.random.default_rng(3); n = 252 * 30
    idx = pd.bdate_range("1950-01-02", periods=n); px = pd.Series(100 * np.exp(np.cumsum(rng.normal(0.0003, 0.01, n))), index=idx)
    dp = pd.Series(0.0, index=pd.date_range("1949-01-01", "1990-01-01", freq="MS")); rl = pd.Series(0.0, index=dp.index)
    e1 = pd.Series(1.0, index=idx); rs = simulera(px, e1, dp, rl)
    ok.append(("100 % utan kostnader = index (ingen drift vid e=1)", abs(float((1 + rs).prod()) - float(px.iloc[-1] / px.iloc[0])) < 1e-9))
    rl2 = pd.Series(0.05, index=dp.index); e15 = pd.Series(1.5, index=idx)
    rs15 = simulera(px, e15, dp, rl2); r_ = px.pct_change(); exp_ = 1.5 * r_ - 0.5 * 0.055 / 252 - TC * (1.5 * (1 + r_) / (1 + 1.5 * r_) - 1.5).abs()
    ok.append(("150 % drar finansiering 5,5 % på halva", float((rs15 - exp_.reindex(rs15.index)).abs().max()) < 1e-12))
    E = exponeringar(px); ok.append(("exponering alltid i [0; 1,5]", all(float(v.max()) <= 1.5 + 1e-12 and float(v.min()) >= 0 for v in E.values())))
    me = manadsslut(px); k = me[20]; kf = me[19]; nxt = px.index[px.index.get_loc(k) + 1]
    r_ = np.log(px).diff(); v_ = r_.rolling(63).std() * sqrt(252)
    ok.append(("exponering på månadsslutsdagen = föregående månads beslut; dagen efter = denna månads",
               abs(E["voltarget_15"].loc[k] - min(EMAX, SIGMA_MAL / v_.loc[kf])) < 1e-12 and abs(E["voltarget_15"].loc[nxt] - min(EMAX, SIGMA_MAL / v_.loc[k])) < 1e-12))
    ea = pd.Series(np.where(np.arange(n) % 2, 1.0, 0.5), index=idx); rs_tc = simulera(px, ea, dp, rl); i5 = rs_tc.index[5]
    rr = px.pct_change().loc[i5]; ei = ea.loc[i5]; dr = ei * (1 + rr) / (1 + ei * rr)
    ok.append(("tc 10 bp per enhet vid byte + daglig driftkostnad", abs(float(rs_tc.loc[i5]) - (ei * rr - 0.5 * TC - TC * abs(dr - ei))) < 1e-12))
    pxc = px.copy(); j = 3000; pxc.iloc[j:] = pxc.iloc[j:] * 0.6; info = {}
    rsc = simulera(pxc, e15, dp, rl, info=info); dnext = pxc.index[j + 1]
    ok.append(("tvångsavveckling vid -40 % dag med 150 %", str(pxc.index[j].date()) in info["tvangsavvecklingar"] and len(info["tvangsavvecklingar"]) == 1))
    mdl = 0.15 * 0.01 * sqrt(2 / np.pi) * TC * 1.0
    ok.append(("drift-kostnad vid 150 % ca 0,75*E|r|*TC per dag", abs(float(TC * (1.5 * (1 + r_) / (1 + 1.5 * r_) - 1.5).abs().mean()) - 0.75 * float(r_.abs().mean()) * TC) < 2e-7))
    b = boot_sharpe_diff(rs, rs); ok.append(("bootstrap: identiska serier ger 0", abs(b[0]) < 1e-12 and abs(b[1]) < 1e-12))
    for nm, v in ok: print(("OK  " if v else "FEL ") + nm)
    return all(v for _, v in ok)

if __name__ == "__main__":
    if sys.argv[1] == "selftest": sys.exit(0 if selftest() else 1)
    run(*sys.argv[2:6])
