"""MODELLD-DAGLIG-001 enligt FORREGISTRERING_MODELLD_DAGLIG_001.md.
Användning: python run_modelld_daglig.py <phases.csv> <ff3_daily.csv> <utmapp>
"""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_murmuration import read_french_daily

COST = 0.001


def load(ph_path, ff_path):
    ph = pd.read_csv(ph_path)
    ph["month"] = pd.PeriodIndex(ph["month"], freq="M")
    spr = set(ph.loc[ph["phase"] == "Spricka", "month"])
    ff = read_french_daily(ff_path)
    ff = ff[ff.index >= pd.Timestamp("1956-02-01")]
    rm = (ff["Mkt-RF"] + ff["RF"]).values
    rf = ff["RF"].values
    days = ff.index
    TL = np.cumprod(1 + rm)
    month = days.to_period("M")
    eff = np.array([(m - 1) in spr for m in month])  # Spricka gäller denna månad
    first = np.r_[True, month[1:] != month[:-1]]
    last = np.r_[month[1:] != month[:-1], True]
    return days, month, rm, rf, TL, eff, first, last


def simulate(D, overlay=True, thr=0.25, buystop=0.05, stop=0.05, below=0.99, monthly_check=False):
    days, month, rm, rf, TL, eff, first, last = D
    n = len(days)
    eq = np.empty(n)
    lr = np.empty(n)
    pos = 0 if eff[0] else 1
    pending = None
    mode = "out" if pos == 0 else "free"  # free | out | in_override
    X = Lmin = R = None
    switches = 0
    events = []
    curspell = eff[0]
    cur_eff = eff[0]  # gällande månadsfas, signaleras första handelsdagen
    e = 1.0
    if pos == 0:
        X = Lmin = TL[0]
    for i in range(n):
        if i > 0:
            r = pos * rm[i] + (1 - pos) * rf[i]
            lr[i] = np.log1p(r)
            e *= 1 + r
        else:
            lr[i] = 0.0
        # verkställ order från gårdagens signal
        if pending is not None and pending != pos:
            pos = pending
            e *= 1 - COST
            lr[i] += np.log1p(-COST)
            switches += 1
            if cur_eff:
                if pos == 0:
                    X = Lmin = TL[i]; mode = "out"
                else:
                    R = TL[i]; mode = "in_override"
            else:
                mode = "free"
        pending = None
        eq[i] = e
        # signaler vid dagens stängning
        if first[i]:
            new_eff = eff[i]
            if new_eff and not cur_eff:
                cur_eff = True
                pending = 0 if pos == 1 else None
                if pos == 0:
                    X = Lmin = TL[i]; mode = "out"
                continue
            if not new_eff and cur_eff:
                cur_eff = False
                pending = 1 if pos == 0 else None
                mode = "free"
                continue
        if not cur_eff or not overlay:
            continue
        check = last[i] if monthly_check else True
        if mode == "out":
            Lmin = min(Lmin, TL[i])
            if check:
                why = None
                if TL[i] >= X * (1 + buystop):
                    why = "a"
                elif TL[i] >= Lmin * (1 + thr):
                    why = "b"
                elif Lmin < X * below and TL[i] >= X * below:
                    why = "c"
                if why:
                    pending = 1
                    events.append((str(days[i].date()), why))
        elif mode == "in_override" and check:
            if TL[i] <= R * (1 - stop):
                pending = 0
                events.append((str(days[i].date()), "stop"))
    simulate.final_pos = pos
    return eq, lr, switches, events


def stats(eq, days):
    yrs = (days[-1] - days[0]).days / 365.25
    return dict(cagr=float(eq[-1] ** (1 / yrs) - 1), maxdd=float((eq / np.maximum.accumulate(eq) - 1).min()))


def spells_of(D):
    days, month, rm, rf, TL, eff, first, last = D
    out, i, n = [], 0, len(days)
    while i < n:
        if eff[i] and (i == 0 or not eff[i - 1]):
            j = i
            while j < n and eff[j]:
                j += 1
            if j >= n:
                out.append((i, None)); break
            out.append((max(i - 1, 0), min(j + 3, n - 1)))
            i = j
        else:
            i += 1
    return out


def main(ph_path, ff_path, outdir):
    D = load(ph_path, ff_path)
    days = D[0]
    eqB, lrB, swB, _ = simulate(D, overlay=False)
    eqV, lrV, swV, evV = simulate(D)
    posV_now = simulate.final_pos
    sp = spells_of(D)
    rows, Ds = [], []
    for a, b in sp:
        if b is None:
            continue
        d = float(lrV[a + 1:b + 1].sum() - lrB[a + 1:b + 1].sum())
        ev = [e for e in evV if str(days[a].date()) <= e[0] <= str(days[b].date())]
        rows.append(dict(start=str(days[a + 1].date()), end=str(days[b].date()), D=d, events=ev))
        Ds.append(d)
    Ds = np.array(Ds)
    rng = np.random.default_rng(20261217)
    boots = [rng.choice(Ds, len(Ds), replace=True).mean() for _ in range(10000)]
    lo, hi = np.percentile(boots, [5, 95])
    sB, sV = stats(eqB, days), stats(eqV, days)
    S = float(Ds.sum())
    if S > 0 and lo > 0 and sV["maxdd"] >= sB["maxdd"] - 0.03:
        dom = "STÖDS"
    elif S <= 0:
        dom = "STÖDS EJ"
    else:
        dom = "OAVGJORT"
    bh = np.cumprod(1 + D[2])
    desc = {"buyhold": stats(bh / bh[0], days), "B": dict(sB, switches=swB), "V": dict(sV, switches=swV)}
    for thr in (0.15, 0.20):
        eq, lr_, sw, _ = simulate(D, thr=thr)
        desc[f"V_thr{int(thr*100)}"] = dict(stats(eq, days), switches=sw, sumD=float(sum(lr_[a + 1:b + 1].sum() - lrB[a + 1:b + 1].sum() for a, b in sp if b is not None)))
    eq, lr_, sw, _ = simulate(D, monthly_check=True)
    desc["V_monthly"] = dict(stats(eq, days), switches=sw, sumD=float(sum(lr_[a + 1:b + 1].sum() - lrB[a + 1:b + 1].sum() for a, b in sp if b is not None)))
    on = [(a, b) for a, b in sp if b is None]
    if on:
        a = on[0][0]
        ev = [e for e in evV if e[0] >= str(days[a].date())]
        desc["ongoing"] = dict(start=str(days[a].date()), events=ev,
                               pos_V_now="aktier" if posV_now == 1 else "RF")
    bhs = desc["buyhold"]
    if sV["maxdd"] >= bhs["maxdd"] + 0.05 and sV["cagr"] >= bhs["cagr"] - 0.005:
        dom8 = "STÖDS"
    elif sV["maxdd"] <= bhs["maxdd"]:
        dom8 = "STÖDS EJ"
    else:
        dom8 = "OAVGJORT"
    res = dict(H8=dict(maxdd_V=sV["maxdd"], maxdd_BH=bhs["maxdd"], cagr_V=sV["cagr"], cagr_BH=bhs["cagr"], dom=dom8),
               H7=dict(sumD=S, n=len(Ds), mean=float(Ds.mean()), ci90=[float(lo), float(hi)], n_pos=int((Ds > 0).sum()),
                       n_neg=int((Ds < 0).sum()), maxdd_B=sB["maxdd"], maxdd_V=sV["maxdd"], dom=dom),
               spells=rows, descriptive=desc)
    json.dump(res, open(f"{outdir}/resultat_daglig.json", "w"), indent=1, default=float, ensure_ascii=False)
    print(json.dumps(res, indent=1, default=float, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])
