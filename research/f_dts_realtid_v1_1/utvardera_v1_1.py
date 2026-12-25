"""Framåtprövning av F_DTS realtid, v1.1 (förregistrerad 2026-12-24, ersätter utvardera_v1.py). Enda ändringen i sak: sista månad
2030-02 i stället för 2029-12. V1 rymde 35 månader men krävde 36 och kunde därför aldrig ge någon dom.
Fenomenmått: antal Federal Register-dokument (presidentdokument om tulltaxan ∪ USTR Section 301, samma frågor som F1 i
Q-FENOMEN-1), publicerade under kalendermånaderna m-5..m. Prövning: AUC för HIGH- mot NORMAL-månader, cirkulär placebo.
Bara månader 2027-02..2030-02 (framåt; allt före är sett). UNKNOWN-månader ligger kvar på axeln men utvärderas inte.
Körs endast på datumen i KORNINGAR; dom bara vid slutprövningen.
python3 -I utvardera_v1_1.py <f_dts_state.csv> <fr_presdoc_hts.csv> <fr_ustr_301.csv> <ut.json>"""
import sys, json
import numpy as np, pandas as pd

KORNINGAR = {"2028-03-15": "mellanrapport, deskriptiv, ingen dom", "2030-03-15": "slutprövning (månader 2027-02..2030-02)"}
SLUT = pd.Period("2030-02", "M")
assert len(pd.period_range("2027-02", SLUT, freq="M")) >= 36, "perioden rymmer färre månader än domregeln kräver"
st = pd.read_csv(sys.argv[1]); st["m"] = pd.PeriodIndex(st["manad"], freq="M")
st = st[(st["m"] >= pd.Period("2027-02", "M")) & (st["m"] <= SLUT)].set_index("m")
axel = pd.period_range("2027-02", min(st.index.max(), SLUT), freq="M") if len(st) else pd.period_range("2027-02", "2027-02", freq="M")
st = st.reindex(axel); giltig = st["state"].isin(["HIGH", "NORMAL"]).values; a = (st["state"] == "HIGH").values
fr = pd.concat([pd.read_csv(f) for f in sys.argv[2:4]]).drop_duplicates("document_number")
per = pd.to_datetime(fr["publication_date"]).dt.to_period("M").value_counts()
cnt = per.reindex(pd.period_range("2026-01", axel.max(), freq="M"), fill_value=0).rolling(6).sum()
x = cnt.reindex(axel).values.astype(float)

def auc(on, off):
    if len(on) == 0 or len(off) == 0: return float("nan")
    r = pd.Series(np.concatenate([on, off])).rank().values
    return float((r[:len(on)].sum() - len(on) * (len(on) + 1) / 2) / (len(on) * len(off)))
def auc_r(aa): return auc(x[aa & giltig], x[~aa & giltig])     # placebo rullas på hela månadsaxeln, utvärderas på giltiga månader
obs = auc_r(a); sims = [auc_r(np.roll(a, s)) for s in range(3, len(a) - 2)]
sims = [s for s in sims if not np.isnan(s)]; p = (1 + sum(s >= obs for s in sims)) / (1 + len(sims)) if sims else float("nan")
starter = [m for i, m in enumerate(axel) if a[i] and (i == 0 or not a[i - 1])]
handelse = {str(m): bool(x[list(axel).index(m)] > 0) for m in starter}
n = int(giltig.sum()); ep = len(starter)
if n < 36 or ep < 3: dom = f"OAVGJORT (låg styrka: {n} giltiga månader, {ep} HIGH-episoder; kräver >= 36 och >= 3)"
elif obs >= 0.70 and p <= 0.05: dom = "STÖDD"
elif obs < 0.60 or p > 0.10: dom = "EJ STÖDD"
else: dom = "OAVGJORT"
res = dict(version="1.1", korningar=KORNINGAR, giltiga_manader=n, high_manader=int((a & giltig).sum()), episoder=ep,
           AUC=None if np.isnan(obs) else round(obs, 3), placebo_p=None if np.isnan(p) else round(p, 4), dom=dom,
           handelseniva_k_av_K=f"{sum(handelse.values())} av {len(handelse)} HIGH-starter har minst ett FR-dokument m-5..m", handelser=handelse,
           not_="FR-måttet är oriktat (räknar även lättnader). Samma kausalkedja som F1/F3: ingen oberoende bekräftelse ihop med dem.")
json.dump(res, open(sys.argv[4], "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
