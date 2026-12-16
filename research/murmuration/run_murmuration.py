"""MURMURATION-001: körning enligt FORREGISTRERING_MURMURATION_001.md.

Användning: python run_murmuration.py <49_industry_daily.csv> <ff3_daily.csv> <utmapp>
Filerna är Ken Frenchs CSV-filer (uppackade ur zip).
"""
import sys, json, io
import numpy as np
import pandas as pd


def read_french_daily(path):
    """Läser första (värdeviktade) tabellen i en Ken French daglig CSV."""
    lines = open(path, encoding="latin-1").read().splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip().startswith(",") or l.strip().lower().startswith("date,") or (l.count(",") > 2 and not l.strip()[:8].isdigit() and i + 1 < len(lines) and lines[i + 1].strip()[:8].isdigit()))
    rows = [lines[start]]
    for l in lines[start + 1:]:
        if not l.strip()[:8].isdigit():
            break
        rows.append(l)
    df = pd.read_csv(io.StringIO("\n".join(rows)), index_col=0)
    df.index = pd.to_datetime(df.index.astype(str).str.strip(), format="%Y%m%d")
    df.columns = [c.strip() for c in df.columns]
    df = df.apply(pd.to_numeric, errors="coerce")
    df = df.mask((df <= -99.99))
    return df / 100.0


def xi_of(topo, resid):
    """Korrelationslängd enligt avsnitt 3."""
    rt = np.corrcoef(topo, rowvar=False)
    rr = np.corrcoef(resid, rowvar=False)
    n = rt.shape[0]
    C = np.zeros(n - 1)
    for i in range(n):
        order = [j for j in np.argsort(-rt[i]) if j != i]
        C += rr[i, order]
    C /= n
    if C[0] <= 0:
        return 0.0, C
    idx = np.where(C <= 0)[0]
    if len(idx) == 0:
        return float(n - 1), C
    k = idx[0] + 1  # rang k*, 1-baserad
    ck1, ck = C[k - 2], C[k - 1]
    return (k - 1) + ck1 / (ck1 - ck), C


def absorption(window):
    ev = np.linalg.eigvalsh(np.corrcoef(window, rowvar=False))
    return ev[-1] / ev.sum()


def expanding_pct(s, min_hist=60):
    out = pd.Series(np.nan, index=s.index)
    vals = s.values
    for t in range(len(s)):
        hist = vals[: t + 1]
        hist = hist[~np.isnan(hist)]
        if np.isnan(vals[t]) or len(hist) - 1 < min_hist:
            continue
        out.iloc[t] = (hist <= vals[t]).mean()
    return out


def episodes(level, thresh):
    """Fall >= thresh från topp till botten innan ny topp. Returnerar (topp, botten)."""
    eps, peak_d, peak_v, trough_d, trough_v = [], level.index[0], level.iloc[0], None, None
    for d, v in level.items():
        if v >= peak_v:
            if trough_v is not None and trough_v <= peak_v * (1 - thresh):
                eps.append((peak_d, trough_d))
            peak_d, peak_v, trough_d, trough_v = d, v, None, None
        elif trough_v is None or v < trough_v:
            trough_d, trough_v = d, v
    if trough_v is not None and trough_v <= peak_v * (1 - thresh):
        eps.append((peak_d, trough_d))
    return eps


def auc(score, y):
    m = ~np.isnan(score)
    s, y = score[m], y[m]
    pos, neg = s[y == 1], s[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return np.nan
    r = pd.Series(np.concatenate([pos, neg])).rank().values
    return (r[: len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def shift_p(score, y):
    m = ~np.isnan(score)
    s, yy = score[m], y[m]
    L = len(s)
    obs = auc(s, yy)
    null = [auc(np.roll(s, k), yy) for k in range(24, L - 24 + 1)]
    return obs, float(np.mean(np.array(null) >= obs)), len(null)


def main(ind_path, ff_path, outdir):
    ind = read_french_daily(ind_path)
    ff = read_french_daily(ff_path)
    mkt = (ff["Mkt-RF"] + ff["RF"]).dropna()
    level = (1 + mkt).cumprod()
    rf = ff["RF"]

    dates = ind.index
    month_ends = pd.Series(dates, index=dates).groupby([dates.year, dates.month]).last().values
    rows = []
    for me in month_ends:
        t = dates.get_loc(me)
        if t + 1 < 126 + 756:
            continue
        R = ind.iloc[t - 125 : t + 1]
        T = ind.iloc[t - 125 - 756 : t - 125]
        cols = [c for c in ind.columns if R[c].notna().all() and T[c].notna().all()]
        if len(cols) < 10:
            continue
        Rv, Tv = R[cols].values, T[cols].values
        resid = Rv - Rv.mean(axis=1, keepdims=True)
        xi, _ = xi_of(Tv, resid)
        n = len(cols)
        rows.append(dict(date=pd.Timestamp(me), N=n, xi=xi, xin=xi / (n - 1), AR=absorption(Rv)))
    sig = pd.DataFrame(rows).set_index("date")
    sig["dxin"] = sig["xin"] - sig["xin"].shift(3)
    for c in ["xin", "dxin", "AR"]:
        sig["p_" + c] = expanding_pct(sig[c])

    # Utfall
    def label(thresh, horizon):
        eps = episodes(level, thresh)
        starts = [p for p, _ in eps]
        y, excl = [], []
        runmax = level.cummax()
        for d in sig.index:
            y.append(int(any(d < p <= d + pd.DateOffset(months=horizon) for p in starts)))
            in_fall = any(p <= d <= tr for p, tr in eps) if True else False
            dd = level.loc[:d].iloc[-1] / runmax.loc[:d].iloc[-1] - 1
            excl.append(in_fall or dd <= -0.10)
        return np.array(y), np.array(excl), eps

    y, excl, eps20 = label(0.20, 6)
    ev = sig[~excl].copy()
    ev["y"] = y[~excl]
    ev = ev.dropna(subset=["p_xin"])
    res = {"n_eval": int(len(ev)), "n_pos": int(ev["y"].sum()), "episodes_20": [(str(a.date()), str(b.date())) for a, b in eps20]}

    mid = ev.index[len(ev) // 2]
    fam = {}
    for h, col in [("H1", "p_xin"), ("H2", "p_dxin")]:
        e = ev.dropna(subset=[col])
        a, p, nn = shift_p(e[col].values, e["y"].values)
        first, second = e[e.index < mid], e[e.index >= mid]
        fam[h] = dict(col=col, auc=a, p=p, n_shifts=nn, n=int(len(e)),
                      auc_half1=auc(first[col].values, first["y"].values),
                      auc_half2=auc(second[col].values, second["y"].values))
    # Holm
    order = sorted(fam, key=lambda h: fam[h]["p"])
    m = len(order)
    prev = 0
    for i, h in enumerate(order):
        adj = max(prev, min(1.0, fam[h]["p"] * (m - i)))
        fam[h]["p_holm"] = adj
        prev = adj
    for h in fam:
        f = fam[h]
        if f["p_holm"] < 0.05 and f["auc_half1"] > 0.5 and f["auc_half2"] > 0.5:
            f["dom"] = "STÖDS"
        elif f["auc"] <= 0.52:
            f["dom"] = "STÖDS EJ"
        else:
            f["dom"] = "OAVGJORT"
    res["family"] = fam
    res["split_date"] = str(mid.date())

    # Beskrivande
    d = {}
    d["AR_auc"] = auc(ev["p_AR"].values, ev["y"].values)
    d["spearman_xin_AR"] = float(sig[["xin", "AR"]].corr(method="spearman").iloc[0, 1])
    d["mean_xin"] = float(sig["xin"].mean())
    d["sd_xin"] = float(sig["xin"].std())
    for th, hz in [(0.20, 3), (0.20, 12), (0.15, 6)]:
        yy, ex, _ = label(th, hz)
        e = sig[~ex].copy(); e["y"] = yy[~ex]
        for col in ["p_xin", "p_dxin", "p_AR"]:
            ee = e.dropna(subset=[col])
            d[f"auc_{col}_{int(th*100)}pct_{hz}m"] = auc(ee[col].values, ee["y"].values)
    lead = []
    for p, tr in eps20:
        prior = sig[sig.index < p]
        if len(prior) and not np.isnan(prior["p_xin"].iloc[-1]):
            lead.append(dict(peak=str(p.date()), trough=str(tr.date()), p_xin=float(prior["p_xin"].iloc[-1]),
                             p_dxin=float(prior["p_dxin"].iloc[-1]) if not np.isnan(prior["p_dxin"].iloc[-1]) else None,
                             p_AR=float(prior["p_AR"].iloc[-1]) if not np.isnan(prior["p_AR"].iloc[-1]) else None))
    d["lead"] = lead

    # Enkel regel
    mret = (1 + mkt).groupby([mkt.index.year, mkt.index.month]).prod() - 1
    mrf = (1 + rf).groupby([rf.index.year, rf.index.month]).prod() - 1
    s = sig["p_xin"].dropna()
    w = (s >= 0.90).map({True: 0.5, False: 1.0})
    eq_s, eq_b, prevw = [1.0], [1.0], 1.0
    for dt, wt in w.items():
        nx = dt + pd.DateOffset(months=1)
        key = (nx.year, nx.month)
        if key not in mret.index:
            break
        r = wt * mret[key] + (1 - wt) * mrf[key] - (0.001 if wt != prevw else 0)
        prevw = wt
        eq_s.append(eq_s[-1] * (1 + r)); eq_b.append(eq_b[-1] * (1 + mret[key]))
    yrs = (len(eq_s) - 1) / 12
    def stats(eq):
        eq = np.array(eq); return dict(cagr=eq[-1] ** (1 / yrs) - 1, maxdd=float((eq / np.maximum.accumulate(eq) - 1).min()))
    d["rule"] = dict(signal=stats(eq_s), buyhold=stats(eq_b), share_half=float((w == 0.5).mean()), start=str(w.index[0].date()))
    res["descriptive"] = d

    sig.to_csv(f"{outdir}/signals.csv")
    json.dump(res, open(f"{outdir}/resultat.json", "w"), indent=2, default=float, ensure_ascii=False)
    print(json.dumps(res, indent=2, default=float, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])
