"""Demo: referensprogrammet på Modell D:s backtest (lib/backtest.json). Förbrukad historik, illustration."""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import quorum_ref as q

root = pathlib.Path(__file__).resolve().parents[2]
bt = json.loads((root / "lib/backtest.json").read_text())
months = bt["months"]

def rets(v):
    v = np.asarray(v, float)
    return np.concatenate([[v[0] - 1], v[1:] / v[:-1] - 1])

R = {"D": rets(bt["D"]), "SPX": rets(bt["SPX"]), "60/40": rets(bt["6040"])}
eD = np.array([bt["alloc"][m]["w"].get("EQ", 0.0) * bt["alloc"][m]["lev"] for m in months])
E = {"D": eD, "SPX": np.ones(len(months)), "60/40": np.full(len(months), 0.6)}
B = E["SPX"]

out = {"kalla": "modelD lib/backtest.json", "fran": months[0], "till": months[-1], "manader": len(months),
       "exponering_D": "aktievikt EQ × hävstång (D håller även kredit, obligationer, guld, kassa)"}
out["underskott"] = {k: q.exposure_deficit(B, E[k], R[k], R["SPX"]) for k in R}
base = dict(draws=2000, block=12, periods_per_year=12)
cfg3 = q.Config(keys=["cagr", "neg_maxdd", "dd_svans"], margins={"cagr": 0.005, "neg_maxdd": 0.02, "dd_svans": 0.02}, **base)
cfg4 = q.Config(keys=cfg3.keys + ["neg_underskott_andel"], margins={**cfg3.margins, "neg_underskott_andel": 0.02}, **base)
out["dominans_3_mal"] = q.dominance_matrix(R, cfg3, E, B)
out["dominans_med_underskott"] = q.dominance_matrix(R, cfg4, E, B)
cfgU = q.Config(keys=cfg3.keys, margins=cfg3.margins, paired=False, **base)
out["dominans_3_mal_oparad"] = q.dominance_matrix(R, cfgU, E, B)
for L in (3, 6, 24):
    c = q.Config(keys=cfg3.keys, margins=cfg3.margins, draws=2000, block=L, periods_per_year=12)
    out[f"kanslighet_block_{L}"] = q.dominance_matrix(R, c, E, B)["stod"]
print(json.dumps(out, ensure_ascii=False, indent=1, default=float))
