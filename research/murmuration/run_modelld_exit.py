"""MODELLD-EXIT-001 enligt FORREGISTRERING_MODELLD_EXIT_001.md.
Användning: python run_modelld_exit.py <phases.csv> <signals.csv> <ff3_daily.csv> <backtest.json> <utmapp>
"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_murmuration import read_french_daily, episodes


def main(ph_path, sig_path, ff_path, bt_path, outdir):
    ph = pd.read_csv(ph_path)
    ph["month"] = pd.PeriodIndex(ph["month"], freq="M")
    ph = ph.set_index("month")
    sig = pd.read_csv(sig_path, index_col=0, parse_dates=True)
    sig.index = sig.index.to_period("M")
    ph["E"] = (sig["p_dxin"].reindex(ph.index) >= 0.8).astype(int)
    ph = ph.loc[pd.Period("1956-01", "M"):]
    ph = ph[ph.index <= sig.index.max()]
    ff = read_french_daily(ff_path)
    lvl = (1 + ff["Mkt-RF"] + ff["RF"]).cumprod()
    mlvl = lvl.groupby(lvl.index.to_period("M")).last()
    eps = [(p, t) for p, t in episodes(lvl, 0.20) if p >= pd.Timestamp("1956-01-01")]

    def series(E):
        X = ((ph["stack"] >= 3) & (ph["crack"] == 1)).astype(bool)
        XE = ((ph["stack"] >= 3) & ((ph["crack"] == 1) | (E == 1))).astype(bool)
        return X, XE

    def evaluate(alarm):
        out = []
        for p, t in eps:
            P, T = pd.Period(p, "M"), pd.Period(t, "M")
            win = alarm[(alarm.index >= P - 12) & (alarm.index <= T)]
            hit = win[win]
            a = hit.index[0] if len(hit) else T
            U = 1 - lvl.loc[t] / mlvl[a]
            out.append(dict(peak=str(p.date()), trough=str(t.date()), alarm=str(a), lead=int((P - a).n), U=float(U), fired=bool(len(hit))))
        return out

    in_ep = pd.Series(False, index=ph.index)
    starts = []
    for p, t in eps:
        P, T = pd.Period(p, "M"), pd.Period(t, "M")
        in_ep[(in_ep.index >= P) & (in_ep.index <= T)] = True
        starts.append(P)

    def prec(alarm):
        a = alarm[~in_ep]
        a = a[a]
        if not len(a):
            return np.nan, 0
        hits = [any(m < s <= m + 12 for s in starts) for m in a.index]
        return float(np.mean(hits)), int(len(a))

    X, XE = series(ph["E"])
    rX, rXE = evaluate(X), evaluate(XE)
    G = float(np.mean([b["U"] - a["U"] for a, b in zip(rX, rXE)]))
    Evals = ph["E"].values
    L = len(Evals)
    null = []
    for k in range(24, L - 24 + 1):
        _, XEs = series(pd.Series(np.roll(Evals, k), index=ph.index))
        null.append(np.mean([b["U"] - a["U"] for a, b in zip(rX, evaluate(XEs))]))
    p = float(np.mean(np.array(null) >= G))
    pX, nX = prec(X)
    pXE, nXE = prec(XE)
    if p < 0.05 and pXE >= pX:
        dom = "STÖDS"
    elif G <= 0:
        dom = "STÖDS EJ"
    else:
        dom = "OAVGJORT"
    spr = (ph["phase"] == "Spricka")
    rS = evaluate(spr)
    pS, nS = prec(spr)
    bt = json.load(open(bt_path))
    expo = {m: sum(v["w"].get("EQ", 0) for _ in [0]) * v["lev"] for m, v in bt["alloc"].items()}
    ep_expo = []
    for p_, t_ in eps:
        P, T = str(pd.Period(p_, "M")), str(pd.Period(t_, "M"))
        if P in expo:
            ep_expo.append(dict(peak=P, eq_at_peak=expo.get(P), eq_at_trough=expo.get(T)))
    res = dict(H5=dict(G=G, p=p, n_shifts=len(null), prec_X=pX, n_alarm_X=nX, prec_XE=pXE, n_alarm_XE=nXE, dom=dom),
               episodes=[dict(peak=a["peak"], trough=a["trough"], X_alarm=a["alarm"], X_lead=a["lead"], X_U=a["U"], X_fired=a["fired"],
                              XE_alarm=b["alarm"], XE_lead=b["lead"], XE_U=b["U"], S_alarm=c["alarm"], S_lead=c["lead"], S_U=c["U"], S_fired=c["fired"])
                         for a, b, c in zip(rX, rXE, rS)],
               spricka=dict(prec=pS, n_alarm=nS),
               bt_exposure=ep_expo,
               latest=ph.tail(6).astype(str).reset_index().astype(str).values.tolist())
    json.dump(res, open(f"{outdir}/resultat_exit.json", "w"), indent=1, default=float, ensure_ascii=False)
    print(json.dumps(res, indent=1, default=float, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:6])
