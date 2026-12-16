"""MURMURATION-002 enligt FORREGISTRERING_MURMURATION_002.md.

Användning: python run_murmuration_002.py <signals.csv> <BAA.csv> <AAA.csv> <ff3_daily.csv> <utmapp>
"""
import sys, json, os
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_murmuration import read_french_daily, episodes, auc, expanding_pct


def read_fred(path):
    df = pd.read_csv(path)
    df.columns = ["date", "v"]
    df["date"] = pd.to_datetime(df["date"])
    df["v"] = pd.to_numeric(df["v"], errors="coerce")
    return df.set_index("date")["v"].dropna()


def precision(alarm, y):
    return float(y[alarm].mean()) if alarm.sum() else np.nan


def main(sig_path, baa_path, aaa_path, ff_path, outdir):
    sig = pd.read_csv(sig_path, index_col=0, parse_dates=True)
    spread = (read_fred(baa_path) - read_fred(aaa_path)).dropna()
    spread.index = spread.index.to_period("M")
    S_raw = spread - spread.shift(3)  # S för månad m = spread(m) - spread(m-3)
    p_S_all = expanding_pct(S_raw.dropna())
    # vid månadsslut t används värdet för månad t-1
    def at(series, d):
        key = pd.Period(d, "M") - 1
        return series.get(key, np.nan)
    sig["S"] = [at(S_raw, d) for d in sig.index]
    sig["p_S"] = [at(p_S_all, d) for d in sig.index]
    sig["spread_lag"] = [at(spread, d) for d in sig.index]

    ff = read_french_daily(ff_path)
    mkt = (ff["Mkt-RF"] + ff["RF"]).dropna()
    rf = ff["RF"]
    level = (1 + mkt).cumprod()
    runmax = level.cummax()

    def label(thresh, horizon):
        eps = episodes(level, thresh)
        starts = [p for p, _ in eps]
        y, excl = [], []
        for d in sig.index:
            y.append(int(any(d < p <= d + pd.DateOffset(months=horizon) for p in starts)))
            dd = level.loc[:d].iloc[-1] / runmax.loc[:d].iloc[-1] - 1
            excl.append(any(p <= d <= tr for p, tr in eps) or dd <= -0.10)
        return np.array(y), np.array(excl), eps

    y, excl, eps = label(0.20, 6)
    ev = sig[~excl].copy()
    ev["y"] = y[~excl]
    ev = ev.dropna(subset=["p_xin", "p_S"])

    def stats(e, xcol):
        K = ((e[xcol] >= 0.8) & (e["p_S"] >= 0.8)).values
        Sa = (e["p_S"] >= 0.8).values
        yy = e["y"].values
        dprec = precision(K, yy) - precision(Sa, yy)
        dauc = auc((e[xcol] * e["p_S"]).values, yy) - auc(e["p_S"].values, yy)
        return dprec, dauc, int(K.sum()), int(Sa.sum())

    def shifted(e, xcol, k):
        e2 = e.copy()
        e2[xcol] = np.roll(e[xcol].values, k)
        return stats(e2, xcol)

    res = {"n_eval": int(len(ev)), "n_pos": int(ev["y"].sum()), "start": str(ev.index[0].date())}
    dprec, dauc, nK, nS = stats(ev, "p_xin")
    L = len(ev)
    null = np.array([shifted(ev, "p_xin", k)[:2] for k in range(24, L - 24 + 1)])
    p3 = float(np.nanmean(null[:, 0] >= dprec))
    p4 = float(np.mean(null[:, 1] >= dauc))
    mid = ev.index[L // 2]
    h1, h2 = ev[ev.index < mid], ev[ev.index >= mid]
    s1, s2 = stats(h1, "p_xin"), stats(h2, "p_xin")
    fam = {
        "H3": dict(stat=dprec, p=p3, half1=s1[0], half2=s2[0], nK=nK, nS=nS),
        "H4": dict(stat=dauc, p=p4, half1=s1[1], half2=s2[1]),
    }
    order = sorted(fam, key=lambda h: fam[h]["p"])
    prev = 0
    for i, h in enumerate(order):
        prev = max(prev, min(1.0, fam[h]["p"] * (len(order) - i)))
        fam[h]["p_holm"] = prev
    for h, f in fam.items():
        ok_n = (h != "H3") or f["nK"] >= 20
        if f["p_holm"] < 0.05 and f["half1"] > 0 and f["half2"] > 0 and ok_n:
            f["dom"] = "STÖDS"
        elif f["stat"] <= 0:
            f["dom"] = "STÖDS EJ"
        else:
            f["dom"] = "OAVGJORT"
    res["family"] = fam
    res["split"] = str(mid.date())

    # Beskrivande
    yy = ev["y"].values
    d = {"base": float(yy.mean())}
    for name, a in {
        "K": (ev.p_xin >= .8) & (ev.p_S >= .8),
        "S": ev.p_S >= .8,
        "xi": ev.p_xin >= .8,
        "K_dxi": (ev.p_dxin >= .8) & (ev.p_S >= .8),
        "dxi": ev.p_dxin >= .8,
    }.items():
        d[name] = dict(n=int(a.sum()), prec=precision(a.values, yy))
    d["auc_S"] = auc(ev.p_S.values, yy)
    d["auc_Z"] = auc((ev.p_xin * ev.p_S).values, yy)
    d["auc_Z_dxi"] = auc((ev.p_dxin * ev.p_S).values, yy)
    caught = []
    for p, tr in eps:
        w = sig[(sig.index < p) & (sig.index >= p - pd.DateOffset(months=6))]
        if w["p_xin"].notna().any() and w["p_S"].notna().any():
            caught.append(dict(peak=str(p.date()),
                               K=bool(((w.p_xin >= .8) & (w.p_S >= .8)).any()),
                               S=bool((w.p_S >= .8).any())))
    d["episodes"] = caught

    mret = (1 + mkt).groupby([mkt.index.year, mkt.index.month]).prod() - 1
    mrf = (1 + rf).groupby([rf.index.year, rf.index.month]).prod() - 1
    s = sig.dropna(subset=["p_xin", "p_S"])
    def run(alarm, wlow):
        eq, eqb, prevw = [1.0], [1.0], 1.0
        for dt, a in alarm.items():
            nx = dt + pd.DateOffset(months=1)
            key = (nx.year, nx.month)
            if key not in mret.index:
                break
            wt = wlow if a else 1.0
            r = wt * mret[key] + (1 - wt) * mrf[key] - (0.001 if wt != prevw else 0)
            prevw = wt
            eq.append(eq[-1] * (1 + r)); eqb.append(eqb[-1] * (1 + mret[key]))
        yrs = (len(eq) - 1) / 12
        f = lambda e: dict(cagr=float(np.array(e)[-1] ** (1 / yrs) - 1),
                           maxdd=float((np.array(e) / np.maximum.accumulate(e) - 1).min()))
        return f(eq), f(eqb)
    K_all = (s.p_xin >= .8) & (s.p_S >= .8)
    S_all = s.p_S >= .8
    d["rules"] = {
        "A_K_50": run(K_all, 0.5)[0], "B_K_0": run(K_all, 0.0)[0],
        "A_S_50": run(S_all, 0.5)[0], "B_S_0": run(S_all, 0.0)[0],
        "buyhold": run(K_all, 0.5)[1], "start": str(s.index[0].date()),
    }
    d["latest"] = sig[["xin", "p_xin", "p_dxin", "S", "p_S", "spread_lag"]].tail(6).round(3).reset_index().astype(str).values.tolist()
    res["descriptive"] = d
    sig.to_csv(f"{outdir}/signals_002.csv")
    json.dump(res, open(f"{outdir}/resultat_002.json", "w"), indent=2, default=float, ensure_ascii=False)
    print(json.dumps(res, indent=1, default=float, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:6])
