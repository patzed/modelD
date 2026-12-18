"""QUORUM referensprogram (CLAUDE-CODE), oberoende av ChatGPT:s delprototyp i Arkitektur v0.2.15.

Syfte: en andra, fristående implementation av
  1. exponeringsunderskott A = sum max(0, benchmark_exp - actual_exp) med varaktighet, omsättning,
     överexponering, blankning och nettoresultat mot benchmark,
  2. parad probabilistisk dominans (samma blockdragning för alla kandidater),
  3. PIT-grind (strikt available < decision),
  4. motexempel som prövar definitionerna.

Konventioner (låsta här, avvikelser ska förregistreras):
  * Exponering e[t] är den FAKTISKA exponering som hålls över avkastningsintervallet r[t]
    (stängning t-1 till stängning t). Strategins avkastning = e[t] * r_tillgång[t] + (1 - e[t]) * r_kassa[t]
    om den räknas här; annars tas strategins egen avkastningsserie som given.
  * Alla mål orienteras så att högre är bättre.
  * Dominans i ett drag: alla d_k >= 0 och minst ett d_k > marginal_k. Marginaler per mål, i målets
    egen enhet. Ingen gemensam marginal.
  * Stöd = andel drag. Intervallet är Wilson 95 % för Monte Carlo-felet i andelen, inte
    osäkerheten i den underliggande historiken.
  * Ingen transitivitet antas; tröskelrelationen kontrolleras uttryckligen.

Endast numpy och standardbibliotek. Deterministiskt givet seed.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from dataclasses import dataclass, field

import numpy as np

VERSION = "1.0"

# ---------------------------------------------------------------- validering


def _arr(x, name):
    a = np.asarray(x, dtype=float)
    if a.ndim != 1 or a.size == 0:
        raise ValueError(f"{name}: måste vara endimensionell och icke-tom")
    if not np.all(np.isfinite(a)):
        raise ValueError(f"{name}: saknade eller icke-ändliga värden (EJ MÄTT, ingen imputering)")
    return a


def _same_len(**kw):
    n = {k: len(v) for k, v in kw.items()}
    if len(set(n.values())) != 1:
        raise ValueError(f"olika radantal: {n}")
    return next(iter(n.values()))


# ---------------------------------------------------------------- PIT


def pit_check(available_utc, decision_utc):
    """Strikt available < decision. ISO-8601-strängar i UTC eller None (= okänd publicering).

    Okänd publiceringstid ger EJ MÄTT, aldrig en fiktiv månadsstart.
    """
    out = []
    for i, (a, d) in enumerate(zip(available_utc, decision_utc)):
        if a is None or a == "":
            out.append("EJ_MATT")
        elif not (a < d):  # ISO-8601 i samma format sorterar lexikografiskt
            raise ValueError(f"PIT-brott rad {i}: available {a} >= decision {d}")
        else:
            out.append("OK")
    return out


# ---------------------------------------------------------------- exponeringsunderskott


def _spells(mask):
    """Sammanhängande perioder där mask är sann: lista av längder."""
    lens, run = [], 0
    for m in mask:
        if m:
            run += 1
        elif run:
            lens.append(run)
            run = 0
    if run:
        lens.append(run)
    return lens


def exposure_deficit(benchmark_exp, actual_exp, r_strategy=None, r_benchmark=None, tol=1e-12):
    b = _arr(benchmark_exp, "benchmark_exp")
    e = _arr(actual_exp, "actual_exp")
    n = _same_len(benchmark=b, actual=e)
    d = np.maximum(0.0, b - e)
    d[d < tol] = 0.0
    over = np.maximum(0.0, e - b)
    short = np.maximum(0.0, -e)
    sp = _spells(d > 0)
    res = {
        "sessioner": n,
        "underskott_area": float(d.sum()),  # i hela exponeringssessioner
        "underskott_andel": float(d.sum() / b.sum()) if b.sum() > 0 else float("nan"),
        "dagar_med_underskott": int((d > 0).sum()),
        "antal_perioder": len(sp),
        "langsta_period": int(max(sp)) if sp else 0,
        "medel_period": float(np.mean(sp)) if sp else 0.0,
        "overexponering_area": float(over.sum()),
        "blankning_area": float(short.sum()),
        "omsattning": float(np.abs(np.diff(e)).sum()),  # från första sessionens exponering
    }
    if r_strategy is not None and r_benchmark is not None:
        rs = _arr(r_strategy, "r_strategy")
        rb = _arr(r_benchmark, "r_benchmark")
        _same_len(exp=e, rs=rs, rb=rb)
        ws, wb = np.prod(1 + rs), np.prod(1 + rb)
        res["slutformogenhet_strategi"] = float(ws)
        res["slutformogenhet_benchmark"] = float(wb)
        res["netto_mot_benchmark_log"] = float(math.log(ws) - math.log(wb))
        res["netto_mot_benchmark_relativ"] = float(ws / wb - 1)
    return res


# ---------------------------------------------------------------- mål


def drawdown_path(r):
    w = np.cumprod(1 + r)
    peak = np.maximum.accumulate(np.concatenate([[1.0], w]))[1:]
    return w / peak - 1


def objectives(r, exp=None, bench_exp=None, periods_per_year=252, tail=0.05):
    """Orienterade mål (högre bättre)."""
    dd = drawdown_path(r)
    n = len(r)
    w = float(np.prod(1 + r))
    cagr = w ** (periods_per_year / n) - 1 if w > 0 else -1.0
    k = max(1, int(math.ceil(tail * n)))
    out = {
        "cagr": cagr,
        "neg_maxdd": float(dd.min()),  # t.ex. -0.38
        # medel av de sämsta 5 % av drawdownobservationerna (sessionsfrekvens anges i rapporten)
        "dd_svans": float(np.sort(dd)[:k].mean()),
    }
    if exp is not None and bench_exp is not None:
        out["neg_underskott_andel"] = -float(np.maximum(0.0, bench_exp - exp).sum() / n)
    return out


# ---------------------------------------------------------------- bootstrap och dominans


def block_indices(n, block, rng):
    """Cirkulär rörlig blockbootstrap: index av längd n."""
    starts = rng.integers(0, n, size=int(math.ceil(n / block)))
    idx = (starts[:, None] + np.arange(block)[None, :]) % n
    return idx.ravel()[:n]


def dominates(mi, mj, keys, margins):
    d = np.array([mi[k] - mj[k] for k in keys])
    m = np.array([margins[k] for k in keys])
    return bool(np.all(d >= 0) and np.any(d > m))


def wilson(p, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


@dataclass
class Config:
    keys: list
    margins: dict
    draws: int = 2000
    block: int = 21
    seed: int = 20261218
    periods_per_year: int = 252
    tail: float = 0.05
    paired: bool = True
    illustrativ_troskel: float = 0.95
    extra: dict = field(default_factory=dict)

    def validate(self):
        miss = [k for k in self.keys if k not in self.margins]
        if miss:
            raise ValueError(f"marginal saknas för mål {miss}; marginaler ska låsas per mål före eval")
        if any(self.margins[k] < 0 for k in self.keys):
            raise ValueError("negativ marginal")

    def hash(self):
        blob = json.dumps(self.__dict__, sort_keys=True, ensure_ascii=False).encode()
        return hashlib.sha256(blob).hexdigest()


def dominance_matrix(returns: dict, cfg: Config, exposures: dict | None = None, bench_exp=None):
    """returns: namn -> avkastningsserie (samma datum). exposures valfritt för underskottsmålet."""
    cfg.validate()
    names = list(returns)
    R = {k: _arr(v, k) for k, v in returns.items()}
    n = _same_len(**R)
    if exposures is not None:
        E = {k: _arr(exposures[k], f"exp_{k}") for k in names}
        B = _arr(bench_exp, "bench_exp")
        _same_len(n=np.zeros(n), b=B, **E)
    rng = np.random.default_rng(cfg.seed)
    K = len(names)
    hits = np.zeros((K, K))
    for _ in range(cfg.draws):
        if cfg.paired:
            idx_all = {k: block_indices(n, cfg.block, rng) for k in ["_"]}
            idx = {k: idx_all["_"] for k in names}
        else:
            idx = {k: block_indices(n, cfg.block, rng) for k in names}
        m = {}
        for k in names:
            ix = idx[k]
            if exposures is not None:
                m[k] = objectives(R[k][ix], E[k][ix], B[ix], cfg.periods_per_year, cfg.tail)
            else:
                m[k] = objectives(R[k][ix], periods_per_year=cfg.periods_per_year, tail=cfg.tail)
        for i, a in enumerate(names):
            for j, b in enumerate(names):
                if i != j and dominates(m[a], m[b], cfg.keys, cfg.margins):
                    hits[i, j] += 1
    S = hits / cfg.draws
    point = {}
    for k in names:
        if exposures is not None:
            point[k] = objectives(R[k], E[k], B, cfg.periods_per_year, cfg.tail)
        else:
            point[k] = objectives(R[k], periods_per_year=cfg.periods_per_year, tail=cfg.tail)
    return {
        "namn": names,
        "stod": S.round(4).tolist(),
        "wilson95_montecarlo": [[wilson(S[i, j], cfg.draws) if i != j else None for j in range(K)] for i in range(K)],
        "punktmal": point,
        "transitivitet": transitivity_report(names, S, cfg.illustrativ_troskel),
        "config_sha256": cfg.hash(),
        "parad": cfg.paired,
    }


def transitivity_report(names, S, t):
    """Kedjor i>j>k över tröskeln där i>k inte når tröskeln. Per drag är Pareto-dominans
    transitiv, så S_ik >= S_ij + S_jk - 1 (Fréchet); tröskelrelationen är det inte."""
    K = len(names)
    viol = []
    for i in range(K):
        for j in range(K):
            for k in range(K):
                if len({i, j, k}) == 3 and S[i, j] >= t and S[j, k] >= t and S[i, k] < t:
                    viol.append({
                        "kedja": [names[i], names[j], names[k]],
                        "S_ij": float(S[i, j]), "S_jk": float(S[j, k]), "S_ik": float(S[i, k]),
                        "frechet_undre": float(S[i, j] + S[j, k] - 1),
                    })
    return {"troskel_illustrativ": t, "brott": viol}


# ---------------------------------------------------------------- motexempel


def motexempel():
    out = {}

    # M1. Tröskelrelationen är inte transitiv fast varje drag är det.
    N = 20
    draws = []
    for d in range(N):
        if d == 0:
            A, B, C = (-1, 5), (1, 1), (0, 0)  # A≻B nej, B≻C ja, A≻C nej
        elif d == 1:
            A, B, C = (1, 1), (0, 0), (2, -5)  # A≻B ja, B≻C nej, A≻C nej
        else:
            A, B, C = (2, 2), (1, 1), (0, 0)
        draws.append({"A": dict(zip("xy", A)), "B": dict(zip("xy", B)), "C": dict(zip("xy", C))})
    mg = {"x": 0.0, "y": 0.0}
    sup = lambda a, b: sum(dominates(dr[a], dr[b], ["x", "y"], mg) for dr in draws) / N
    out["M1_icke_transitiv_troskel"] = {
        "S_AB": sup("A", "B"), "S_BC": sup("B", "C"), "S_AC": sup("A", "C"),
        "lasning": "A≻B och B≻C når 95 %, A≻C gör det inte. Godkännande på 95 % kan inte kedjas.",
    }

    # M2. Arean är blind för tidpunkt: samma area, motsatt ekonomiskt utfall.
    r = np.full(100, 0.0005)
    r[50] = -0.20
    r[20] = 0.02
    b = np.ones(100)
    eA = np.ones(100); eA[50] = 0.0  # missar kraschdagen
    eB = np.ones(100); eB[20] = 0.0  # missar en uppgångsdag
    dA = exposure_deficit(b, eA, eA * r, r)
    dB = exposure_deficit(b, eB, eB * r, r)
    e99 = np.full(100, 0.99)
    d99 = exposure_deficit(b, e99)
    out["M2_area_tidsblind"] = {
        "area_A": dA["underskott_area"], "netto_A": round(dA["netto_mot_benchmark_log"], 4),
        "area_B": dB["underskott_area"], "netto_B": round(dB["netto_mot_benchmark_log"], 4),
        "area_100x99pct": round(d99["underskott_area"], 6),
        "lasning": "Lika area (1 exponeringsdag), netto +0,22 mot -0,02 i log. Arean får aldrig stå utan netto-PnL.",
    }

    # M3. Underskott som dominansmål gör benchmark odominerbar.
    rng = np.random.default_rng(1)
    rr = rng.normal(0.0003, 0.012, 1000)
    rr[400:460] = -0.01  # utdragen nedgång
    timing = np.where((np.arange(1000) >= 395) & (np.arange(1000) < 470), 0.0, 1.0)
    bench = np.ones(1000)
    m_b = objectives(rr, bench, bench)
    m_t = objectives(timing * rr, timing, bench)
    keys3 = ["cagr", "neg_maxdd", "dd_svans"]
    keys4 = keys3 + ["neg_underskott_andel"]
    mg4 = {"cagr": 0.0, "neg_maxdd": 0.0, "dd_svans": 0.0, "neg_underskott_andel": 0.0}
    out["M3_underskott_som_mal"] = {
        "timing_domin_utan_underskott": dominates(m_t, m_b, keys3, mg4),
        "timing_domin_med_underskott": dominates(m_t, m_b, keys4, mg4),
        "lasning": ("En strategi med exponering <= benchmark kan aldrig dominera benchmark om underskottet "
                    "är ett mål: benchmark har underskott 0. Med målet blir varje timingstrategi i bästa fall "
                    "ojämförbar. Rapportera underskottet som sidovillkor eller ersätt det med netto mot "
                    "benchmark; använd det inte som dominansmål mot benchmark självt."),
    }

    # M4. Gemensam marginal över mål i olika enheter.
    mi = {"cagr": 0.0010, "neg_underskott_andel": -0.10}
    mj = {"cagr": 0.0000, "neg_underskott_andel": -0.10}
    try:
        Config(keys=list(mi), margins={"cagr": 0.002}).validate()
        stoppad = False
    except ValueError:
        stoppad = True
    out["M4_marginal_per_mal"] = {
        "config_utan_alla_marginaler_stoppas": stoppad,
        "dominans_med_gemensam_0_0005": dominates(mi, mj, list(mi), {k: 0.0005 for k in mi}),
        "dominans_med_cagr_0_002": dominates(mi, mj, list(mi), {"cagr": 0.002, "neg_underskott_andel": 0.01}),
        "lasning": "0,1 pp CAGR räcker med en gemensam marginal satt i fel enhet; marginalen måste låsas per mål.",
    }

    # M5. Syntetiskt kontra realiserat gap: exponering bokförd på målbasis.
    r = np.array([0.0, 0.0, -0.10, -0.01, 0.0])  # beslut stängning dag 1, gap ned dag 2
    target = np.array([1.0, 1.0, 0.0, 0.0, 0.0])  # beslutet "gäller" från dag 2
    actual = np.array([1.0, 1.0, 1.0, 0.0, 0.0])  # fylls först vid stängning dag 2
    bench = np.ones(5)
    dt = exposure_deficit(bench, target, target * r, r)
    da = exposure_deficit(bench, actual, actual * r, r)
    out["M5_gap_malbas_mot_faktisk"] = {
        "netto_malbas": round(dt["netto_mot_benchmark_log"], 4),
        "netto_faktisk": round(da["netto_mot_benchmark_log"], 4),
        "area_malbas": dt["underskott_area"], "area_faktisk": da["underskott_area"],
        "lasning": ("Målbas krediterar gapet som undviket (+10 %). Faktisk fill ger +1 %. Gapet hör till "
                    "marknadsrörelsen under faktisk exponering och ska inte dras igen som kostnad."),
    }

    # M6. Parning: nästan identiska kandidater.
    rng = np.random.default_rng(2)
    r = rng.normal(0.0003, 0.012, 750)
    r2 = r + 0.00002  # 0,5 pp per år bättre, samma risk
    cfgP = Config(keys=["cagr", "neg_maxdd"], margins={"cagr": 0.0, "neg_maxdd": 0.0}, draws=300, block=21)
    cfgU = Config(keys=["cagr", "neg_maxdd"], margins={"cagr": 0.0, "neg_maxdd": 0.0}, draws=300, block=21,
                  paired=False)
    P = dominance_matrix({"X": r2, "Y": r}, cfgP)["stod"][0][1]
    U = dominance_matrix({"X": r2, "Y": r}, cfgU)["stod"][0][1]
    out["M6_parning"] = {
        "stod_parad": P, "stod_oparad": U,
        "lasning": "Utan parning drunknar en verklig, liten skillnad i dragbrus.",
    }

    # M7. PIT: lika tidpunkt underkänns, okänd publicering blir EJ MÄTT.
    try:
        pit_check(["2026-12-15T21:00:00Z"], ["2026-12-15T21:00:00Z"])
        lika = "godkänd"
    except ValueError:
        lika = "underkänd"
    out["M7_pit"] = {
        "available_lika_decision": lika,
        "okand_publicering": pit_check([None], ["2026-12-15T21:00:00Z"])[0],
    }
    return out


# ---------------------------------------------------------------- självtest


def selftest():
    res = []

    def ok(name, cond):
        res.append((name, bool(cond)))

    b = np.ones(100)
    ok("100 dagar à 99 % = 1 exponeringsdag", abs(exposure_deficit(b, np.full(100, 0.99))["underskott_area"] - 1) < 1e-9)
    a1 = exposure_deficit(np.ones(4), [0.5, 1, 0.5, 1])
    a2 = exposure_deficit(np.ones(4), [0.5, 0.5, 1, 1])
    ok("50/100/50/100 och 50/50/100/100 samma area", a1["underskott_area"] == a2["underskott_area"] == 1.0)
    ok("men olika perioder (2 mot 1)", a1["antal_perioder"] == 2 and a2["antal_perioder"] == 1)
    ok("men olika omsättning (1,5 mot 0,5)", a1["omsattning"] == 1.5 and a2["omsattning"] == 0.5)
    ok("överexponering separat", exposure_deficit([1, 1], [1.5, 1])["overexponering_area"] == 0.5)
    ok("blankning separat", exposure_deficit([1, 1], [-0.5, 1])["blankning_area"] == 0.5)
    for bad in ([1, float("nan")], [1, float("inf")], []):
        try:
            exposure_deficit([1] * max(1, len(bad)), bad)
            ok(f"saknat värde stoppas {bad}", False)
        except ValueError:
            ok(f"saknat värde stoppas {bad}", True)
    try:
        exposure_deficit([1, 1, 1], [1, 1])
        ok("olika radantal stoppas", False)
    except ValueError:
        ok("olika radantal stoppas", True)
    mi = {"x": 1.0, "y": 1.0}
    ok("lika kandidater dominerar inte", not dominates(mi, dict(mi), ["x", "y"], {"x": 0, "y": 0}))
    ok("marginal krävs strikt", not dominates({"x": 1.5, "y": 1}, mi, ["x", "y"], {"x": 0.5, "y": 0}))
    ok("över marginal dominerar", dominates({"x": 1.2, "y": 1}, mi, ["x", "y"], {"x": 0.1, "y": 0}))
    ok("korsning (en bättre, en sämre) dominerar inte", not dominates({"x": 2, "y": 0.9}, mi, ["x", "y"], {"x": 0, "y": 0}))
    rng = np.random.default_rng(0)
    r = rng.normal(0, 0.01, 300)
    cfg = Config(keys=["cagr", "neg_maxdd"], margins={"cagr": 0, "neg_maxdd": 0}, draws=50, block=10)
    M = dominance_matrix({"A": r, "B": r.copy()}, cfg)
    ok("identiska serier: stöd 0 båda håll", M["stod"][0][1] == 0 and M["stod"][1][0] == 0)
    M1 = dominance_matrix({"A": r, "B": r}, cfg)
    M2 = dominance_matrix({"A": r, "B": r}, cfg)
    ok("deterministisk given seed", M1["stod"] == M2["stod"] and M1["config_sha256"] == M2["config_sha256"])
    ix = block_indices(10, 4, np.random.default_rng(0))
    ok("blockindex längd n och inom 0..n-1", len(ix) == 10 and ix.min() >= 0 and ix.max() < 10)
    ok("drawdown: -50 % efter +100 %", abs(drawdown_path(np.array([1.0, -0.5]))[-1] + 0.5) < 1e-12)
    try:
        pit_check(["2026-12-16T00:00:00Z"], ["2026-12-15T00:00:00Z"])
        ok("PIT-brott stoppas", False)
    except ValueError:
        ok("PIT-brott stoppas", True)
    mx = motexempel()
    ok("M1 S_AB=S_BC=0,95, S_AC=0,90",
       mx["M1_icke_transitiv_troskel"]["S_AB"] == 0.95 and mx["M1_icke_transitiv_troskel"]["S_AC"] == 0.90)
    ok("M3 underskottsmålet blockerar dominans", not mx["M3_underskott_som_mal"]["timing_domin_med_underskott"])
    ok("M6 parad > oparad", mx["M6_parning"]["stod_parad"] > mx["M6_parning"]["stod_oparad"])
    return res


# ---------------------------------------------------------------- CLI


def _read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    cols = [c for c in rows[0] if c != "datum"]
    return [r["datum"] for r in rows], {c: [float(r[c]) if r[c] not in ("", "NA") else float("nan") for r in rows] for c in cols}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--selftest", action="store_true")
    p.add_argument("--motexempel", action="store_true")
    p.add_argument("--avkastning", help="CSV: datum, en kolumn avkastning per kandidat")
    p.add_argument("--exponering", help="CSV: datum, samma kolumner, faktisk exponering")
    p.add_argument("--benchmark", help="kolumn som är benchmark (exponering 1 om inte i exponeringsfilen)")
    p.add_argument("--mal", default="cagr,neg_maxdd,dd_svans")
    p.add_argument("--marginaler", default="cagr=0.005,neg_maxdd=0.02,dd_svans=0.02")
    p.add_argument("--drag", type=int, default=2000)
    p.add_argument("--block", type=int, default=21)
    p.add_argument("--perioder_per_ar", type=int, default=252)
    p.add_argument("--seed", type=int, default=20261218)
    a = p.parse_args(argv)
    if a.selftest:
        res = selftest()
        for n, o in res:
            print(("OK  " if o else "FEL ") + n)
        print(f"{sum(o for _, o in res)}/{len(res)}")
        return 0 if all(o for _, o in res) else 1
    if a.motexempel:
        print(json.dumps(motexempel(), ensure_ascii=False, indent=2))
        return 0
    dates, R = _read_csv(a.avkastning)
    cfg = Config(keys=a.mal.split(","), margins={k: float(v) for k, v in (s.split("=") for s in a.marginaler.split(","))},
                 draws=a.drag, block=a.block, seed=a.seed, periods_per_year=a.perioder_per_ar)
    out = {"version": VERSION, "rader": len(dates), "fran": dates[0], "till": dates[-1]}
    if a.exponering:
        _, E = _read_csv(a.exponering)
        B = np.ones(len(dates)) if a.benchmark not in E else np.asarray(E[a.benchmark])
        out["underskott"] = {k: exposure_deficit(B, E[k], R[k], R[a.benchmark]) for k in R}
        out["dominans"] = dominance_matrix(R, cfg, E, B)
    else:
        out["dominans"] = dominance_matrix(R, cfg)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
