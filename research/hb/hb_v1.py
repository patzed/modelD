"""H-B "Förskalvs-b" v1 (Claude, session sweet-davinci, 2026-12-16). Skriptet publiceras FÖRE datahämtning.
Seismologisk analogi: Gutenberg-Richters b-värde sjunker när spänningen i berggrunden stiger, före stora skalv.
Marknadsöversättning: svansindex (Hill) för volatilitetsjusterade avkastningar z_t = r_t / sigma_{t-1}.
Etablerad syn (GARCH med fast innovationsfördelning, effektiv marknad): z:s svansform är konstant -> ingen prognoskraft.
H-B: lågt svansindex (fler hopp relativt rådande vol, "lugnt men ryckigt") föregår fall >= 20 % inom 252 dagar.
Kör: python3 hb_v1.py fetch <rawdir> ; python3 hb_v1.py run <rawdir>  (endast aggregat skrivs ut)"""
import sys, os, json, hashlib, datetime as dt, urllib.request
import numpy as np
PRIMARY = "GSPC"
SYMS = {"GSPC": "^GSPC", "N225": "^N225", "GDAXI": "^GDAXI", "FTSE": "^FTSE", "HSI": "^HSI"}
START = dt.date(1950, 1, 3); END = dt.date(2026, 12, 15)
LAM, W, K, MINHIST = 0.94, 500, 50, 500
H, DD, ELIG = 252, -0.20, 0.90
SEED, B = 20261216, 2000
ALARM = 0.80

def fetch(rawdir):
    os.makedirs(rawdir, exist_ok=True); man = {}
    p1 = int(dt.datetime(1949, 12, 1, tzinfo=dt.timezone.utc).timestamp())
    p2 = int(dt.datetime(2026, 12, 16, 23, tzinfo=dt.timezone.utc).timestamp())
    for k, s in SYMS.items():
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1={p1}&period2={p2}&interval=1d"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        b = urllib.request.urlopen(req, timeout=60).read()
        open(os.path.join(rawdir, k + ".json"), "wb").write(b)
        man[k] = {"url": url, "hamtad_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                  "sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b)}
    json.dump(man, open(os.path.join(rawdir, "manifest.json"), "w"), indent=1); print(json.dumps(man, indent=1))

def load(rawdir, k):
    j = json.load(open(os.path.join(rawdir, k + ".json")))["chart"]["result"][0]
    ts = j["timestamp"]; c = j["indicators"]["quote"][0]["close"]
    d, p = [], []
    for t, x in zip(ts, c):
        if x is None or not np.isfinite(x) or x <= 0: continue
        day = dt.datetime.fromtimestamp(t, dt.timezone.utc).date()
        if day < START or day > END: continue
        if d and day == d[-1]: d[-1], p[-1] = day, x; continue
        d.append(day); p.append(x)
    d, p = np.array(d), np.array(p, float)
    r = np.diff(np.log(p)); keep = np.concatenate([[True], r != 0.0])   # dagar med exakt noll avkastning tas bort
    return d[keep], p[keep]

def signal(p):
    r = np.diff(np.log(p)); n = len(r)
    var = np.empty(n); var[0] = np.var(r[:60])
    for t in range(1, n): var[t] = LAM * var[t-1] + (1 - LAM) * r[t-1] ** 2   # var[t] använder info t.o.m. t-1
    z = np.abs(r / np.sqrt(var))
    alpha = np.full(n, np.nan)
    for t in range(W - 1 + 60, n):
        x = np.sort(z[t-W+1:t+1])[::-1]
        alpha[t] = 1.0 / np.mean(np.log(x[:K] / x[K]))
    # expanderande percentil av -alpha (hög = tyngre svans), kräver MINHIST tidigare alpha
    sc = np.full(n, np.nan); hist = []
    for t in range(n):
        if np.isnan(alpha[t]): continue
        hist.append(-alpha[t])
        if len(hist) >= MINHIST: sc[t] = np.mean(np.array(hist) <= hist[-1])
    rv = np.full(n, np.nan)
    for t in range(59, n): rv[t] = np.std(r[t-59:t+1])
    calm = np.full(n, np.nan); hv = []
    for t in range(n):
        if np.isnan(rv[t]): continue
        hv.append(rv[t])
        if len(hv) >= MINHIST: calm[t] = float(rv[t] <= np.median(hv))
    rvsc = np.full(n, np.nan); hv = []
    for t in range(n):
        if np.isnan(rv[t]): continue
        hv.append(-rv[t])
        if len(hv) >= MINHIST: rvsc[t] = np.mean(np.array(hv) <= hv[-1])
    # förskjut ett steg: index i r motsvarar pris i+1
    pad = lambda a: np.concatenate([[np.nan], a])
    return pad(sc), pad(calm), pad(rvsc), pad(alpha)

def outcome(p):
    n = len(p); y = np.full(n, np.nan); el = np.zeros(n, bool)
    for t in range(251, n - H):
        y[t] = float(p[t+1:t+H+1].min() / p[t] - 1 <= DD)
        el[t] = p[t] >= ELIG * p[t-251:t+1].max()
    return y, el

def auc(s, y):
    m = ~np.isnan(s) & ~np.isnan(y); s, y = s[m], y[m]
    pos, neg = s[y == 1], s[y == 0]
    if len(pos) == 0 or len(neg) == 0: return np.nan
    allv = np.concatenate([pos, neg]); ranks = allv.argsort().argsort().astype(float) + 1
    # medelrang vid lika
    _, inv, cnt = np.unique(allv, return_inverse=True, return_counts=True)
    sums = np.bincount(inv, ranks); ranks = (sums / cnt)[inv]
    return (ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))

def placebo(s, y, el, rng):
    n = len(s); out = np.empty(B)
    for b in range(B):
        k = rng.integers(504, n - 504); ss = np.roll(s, k)
        out[b] = auc(np.where(el, ss, np.nan), y)
    return out

def strat(p, sc):
    r = np.diff(np.log(p)); w = np.where(sc[:-1] >= ALARM, 0.5, 1.0); w = np.where(np.isnan(sc[:-1]), 1.0, w)
    w = np.concatenate([[1.0], w[:-1]])   # beslut på stängning t, verkställs stängning t+1
    cost = 0.001 * np.abs(np.diff(np.concatenate([[1.0], w])))
    ret = w * (np.exp(r) - 1) - cost; bh = np.exp(r) - 1
    def st(x):
        eq = np.cumprod(1 + x); yrs = len(x) / 252
        return {"cagr": eq[-1] ** (1 / yrs) - 1, "maxdd": float((eq / np.maximum.accumulate(eq) - 1).min())}
    return {"strategi": st(ret), "kop_och_behall": st(bh), "andel_dagar_larm": float(np.mean(w < 1))}

def episodes(d, p, sc):
    out = []; n = len(p); t = 0; peak = 0
    while t < n:
        if p[t] > p[peak]: peak = t
        if p[t] / p[peak] - 1 <= DD:
            pre = sc[max(0, peak-252):peak+1]; pre = pre[~np.isnan(pre)]
            trough = t
            while trough + 1 < n and p[trough+1] < p[peak]: trough += 1
            seg = p[peak:trough+1]
            out.append({"topp": str(d[peak]), "fall": round(float(seg.min() / p[peak] - 1), 3),
                        "andel_larm_252d_fore_topp": None if len(pre) == 0 else round(float(np.mean(pre >= ALARM)), 3),
                        "score_vid_topp": None if np.isnan(sc[peak]) else round(float(sc[peak]), 3)})
            t = trough + 1; peak = t; continue
        t += 1
    return out

def run(rawdir):
    rng = np.random.default_rng(SEED); res = {}
    for k in SYMS:
        d, p = load(rawdir, k); sc, calm, rvsc, alpha = signal(p); y, el = outcome(p)
        e = lambda a: np.where(el, a, np.nan)
        h2 = np.where(np.isnan(calm), np.nan, sc * calm)
        a1 = auc(e(sc), y); pl1 = placebo(sc, y, el, rng)
        a2 = auc(e(h2), y); pl2 = placebo(h2, y, el, rng)
        m = el & ~np.isnan(y) & ~np.isnan(sc)
        al = m & (sc >= ALARM)
        res[k] = {"period": [str(d[0]), str(d[-1])], "n_beslutsbara": int(m.sum()), "basfrekvens": float(np.nanmean(y[m])),
                  "H1_auc": a1, "H1_p": float((1 + np.sum(pl1 >= a1)) / (1 + B)),
                  "H2_auc": a2, "H2_p": float((1 + np.sum(pl2 >= a2)) / (1 + B)),
                  "kontroll_lag_vol_auc": auc(e(rvsc), y), "kontroll_hog_vol_auc": auc(e(1 - rvsc), y),
                  "traff_vid_larm": float(np.nanmean(y[al])) if al.sum() else None, "n_larmdagar": int(al.sum()),
                  "senaste": {"datum": str(d[-1]), "score": None if np.isnan(sc[-1]) else float(sc[-1]),
                              "alpha": None if np.isnan(alpha[-1]) else float(alpha[-1]), "lugn": None if np.isnan(calm[-1]) else float(calm[-1])},
                  "episoder": episodes(d, p, sc), "ekonomi_beskrivande": strat(p, sc), "_pl1": pl1}
    pr = res[PRIMARY]
    ps = sorted([(pr["H1_p"], "H1"), (pr["H2_p"], "H2")]); holm = {}
    for i, (pv, nm) in enumerate(ps): holm[nm] = min(1.0, max(pv * (2 - i), holm.get(ps[i-1][1], 0) if i else 0))
    oos = [k for k in SYMS if k != PRIMARY]
    oos_auc = float(np.mean([res[k]["H1_auc"] for k in oos]))
    oos_pl = np.mean([res[k]["_pl1"] for k in oos], axis=0)
    oos_p = float((1 + np.sum(oos_pl >= oos_auc)) / (1 + B))
    if pr["H1_auc"] >= 0.58 and holm["H1"] < 0.05 and oos_auc >= 0.55 and oos_p < 0.05: dom = "STÖDS"
    elif pr["H1_auc"] < 0.50 or oos_auc < 0.50: dom = "STÖDS EJ"
    else: dom = "EJ AVGJORD"
    for k in res: res[k].pop("_pl1")
    print(json.dumps({"dom": dom, "holm": holm, "oos_medel_auc": oos_auc, "oos_p": oos_p, "index": res}, indent=1, default=float))

if __name__ == "__main__":
    {"fetch": fetch, "run": run}[sys.argv[1]](sys.argv[2])
