"""MODELLD-REENTRY-001 enligt FORREGISTRERING_MODELLD_REENTRY_001.md.
Användning: python run_modelld_reentry.py <phases.csv> <signals.csv> <ff3_daily.csv> <utmapp>
"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_murmuration import read_french_daily, episodes


def main(ph_path, sig_path, ff_path, outdir):
    ph = pd.read_csv(ph_path)
    ph["month"] = pd.PeriodIndex(ph["month"], freq="M")
    ph = ph.set_index("month")
    sig = pd.read_csv(sig_path, index_col=0, parse_dates=True)
    sig.index = sig.index.to_period("M")
    pAR_full = sig["p_AR"]

    ff = read_french_daily(ff_path)
    xl = (1 + ff["Mkt-RF"]).cumprod()
    tl = (1 + ff["Mkt-RF"] + ff["RF"]).cumprod()
    XL = np.log(xl.groupby(xl.index.to_period("M")).last())
    TL = tl.groupby(tl.index.to_period("M")).last()
    TLmax = TL.cummax()
    last_m = min(ph.index.max(), XL.index.max())

    # Spricka-perioder från 1956, avslutade
    sp = (ph["phase"] == "Spricka") & (ph.index >= pd.Period("1956-01", "M"))
    spells, cur = [], None
    for m, v in sp.items():
        if v and cur is None:
            cur = m
        elif not v and cur is not None:
            spells.append((cur, m - 1)); cur = None
    ongoing = cur

    def reentries(pAR):
        out = []
        for s, f in spells:
            e0 = f + 1
            e1 = e0
            hit10 = False
            mx = -np.inf
            for k in pd.period_range(s, f, freq="M"):
                v = pAR.get(k, np.nan)
                if not np.isnan(v):
                    mx = max(mx, v)
                if TL[k] / TLmax[k] - 1 <= -0.10:
                    hit10 = True
                if k > s and hit10 and not np.isnan(v) and v <= mx - 0.30:
                    e1 = min(k + 1, e0)
                    break
            out.append((s, f, e0, e1))
        return out

    def G_of(re):
        gs = []
        for s, f, e0, e1 in re:
            if e0 - 1 > last_m:
                gs.append(0.0); continue
            gs.append(float(XL[e0 - 1] - XL[e1 - 1]) if e1 != e0 else 0.0)
        return float(np.sum(gs)), gs

    re = reentries(pAR_full)
    G, gs = G_of(re)
    vals = pAR_full.values
    L = len(vals)
    null = []
    for k in range(24, L - 24 + 1):
        shifted = pd.Series(np.roll(vals, k), index=pAR_full.index)
        null.append(G_of(reentries(shifted))[0])
    p = float(np.mean(np.array(null) >= G))
    diff = [g for (s, f, e0, e1), g in zip(re, gs) if e1 != e0]
    share_pos = float(np.mean([g > 0 for g in diff])) if diff else np.nan
    if p < 0.05 and share_pos >= 0.5:
        dom = "STÖDS"
    elif G <= 0:
        dom = "STÖDS EJ"
    else:
        dom = "OAVGJORT"

    eps = episodes(tl, 0.20)
    rows = []
    for (s, f, e0, e1), g in zip(re, gs):
        seg = TL[s:f]
        dd = float((seg / TLmax[s:f] - 1).min())
        tr = [(pd.Period(p_, "M"), pd.Period(t_, "M")) for p_, t_ in eps if s <= pd.Period(t_, "M") <= f + 12]
        row = dict(s=str(s), f=str(f), e0=str(e0), e1=str(e1), g=g, maxdd_in_spell=dd, episode=bool(tr))
        if tr:
            P, T = tr[0]
            row.update(trough=str(T), e0_after_trough=int((e0 - T).n), e1_after_trough=int((e1 - T).n),
                       missed_e0=float(TL[min(e0 - 1, last_m)] / TL[T] - 1), missed_e1=float(TL[min(e1 - 1, last_m)] / TL[T] - 1))
        rows.append(row)
    res = dict(H6=dict(G=G, p=p, n_shifts=len(null), n_spells=len(re), n_diff=len(diff), share_pos=share_pos, dom=dom),
               spells=rows,
               ongoing=dict(start=str(ongoing) if ongoing is not None else None,
                            p_AR_now=float(pAR_full.iloc[-1]), last=str(pAR_full.index[-1]),
                            p_AR_max_in_spell=float(pAR_full[ongoing:].max()) if ongoing is not None else None))
    json.dump(res, open(f"{outdir}/resultat_reentry.json", "w"), indent=1, default=float, ensure_ascii=False)
    print(json.dumps(res, indent=1, default=float, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:5])
