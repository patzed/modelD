"""Q-FENOMEN-1 (CLAUDE-CODE 2026-12-22): prövning av Claudes states mot oberoende fenomenmått, bara på aktivering.
Förregistrerad: koden och FORREG_Q_FENOMEN_1.md hashas och committas före första körning.
Inga krisfönster, inga börskurser, ingen avkastning. Års-/månadsdata görs aldrig dagliga; dagliga states aggregeras upp.
python3 -I test_fenomen_v1.py <q_fenomen-katalog> <ut.json>"""
import sys, os, json, glob, math, datetime as dt
import numpy as np, pandas as pd

R = sys.argv[1]; P = lambda *a: os.path.join(R, *a)
rng = np.random.default_rng(20261222)

def auc(x_on, x_off):
    x_on, x_off = np.asarray(x_on, float), np.asarray(x_off, float)
    x_on, x_off = x_on[~np.isnan(x_on)], x_off[~np.isnan(x_off)]
    if len(x_on) == 0 or len(x_off) == 0: return float("nan")
    r = pd.Series(np.concatenate([x_on, x_off])).rank().values
    return float((r[:len(x_on)].sum() - len(x_on) * (len(x_on) + 1) / 2) / (len(x_on) * len(x_off)))

def placebo(act, x, step, minshift):
    """Cirkulär förskjutning av aktiveringsserien; p = andel förskjutningar med AUC >= observerad."""
    act = np.asarray(act, bool); x = np.asarray(x, float); n = len(act)
    obs = auc(x[act], x[~act]); shifts = range(minshift, n - minshift + 1, step)
    sims = np.array([auc(x[np.roll(act, s)], x[~np.roll(act, s)]) for s in shifts])
    sims = sims[~np.isnan(sims)]
    return obs, float((1 + (sims >= obs).sum()) / (1 + len(sims))), len(sims)

def episodes(dates, gap=30):
    ds = sorted(dates); out = []
    for d in ds:
        if not out or (d - out[-1][-1]).days > gap: out.append([d])
        else: out[-1].append(d)
    return out

def exp_pct(s, minobs):
    """Expanderande percentil: andel av historiken t.o.m. t som är <= värdet vid t (bara känd historik)."""
    v = s.values; out = np.full(len(v), np.nan); hist = []
    import bisect
    for i, x in enumerate(v):
        if np.isnan(x): continue
        bisect.insort(hist, x)
        if len(hist) >= minobs: out[i] = bisect.bisect_right(hist, x) / len(hist)
    return pd.Series(out, index=s.index)

# --- statets aktivering (states_v1.csv, rekonstruerad SEL-CLAUDE-1 v1.1) ---
S = pd.read_csv(P("data", "states_v1.csv"), index_col=0, parse_dates=True)
num = lambda c: pd.to_numeric(S[c].replace("UNKNOWN", np.nan))
Dsc, Fsc = num("D"), num("F")
res = {}

# ===== D1: daglig GPRD_ACT =====
g = pd.read_excel(P("data", "D", "data_gpr_daily_recent.xls"))
g = g.set_index(pd.to_datetime(g["date"]))["GPRD_ACT"].astype(float).replace(0, np.nan)
g = g.asfreq("D").rolling(7, min_periods=4).mean()          # bakåtblickande 7-dagarsmedel
gp = exp_pct(g, 3 * 365).shift(-1)                          # D dag t jämförs mot GPR dag t+1
idx = pd.date_range("1988-01-01", "2026-11-20")
x = gp.reindex(idx).values; a = (Dsc.reindex(idx) >= 50).values
obs, p, ns = placebo(a, x, 30, 365)
canon = ((idx >= "2001-09-01") & (idx <= "2001-11-30")) | ((idx >= "2003-02-01") & (idx <= "2003-04-30"))
p99 = x >= 0.99; on_any = (Dsc.reindex(idx) > 0).values
res["D1_GPRD_ACT_daglig"] = dict(period="1988-01-01..2026-11-20", dagar_aktiva=int(a.sum()),
    episoder=len(episodes([d for d, b in zip(idx, a) if b])), AUC=round(obs, 3), placebo_p=round(p, 4), n_placebo=ns,
    AUC_utan_2001_2003=round(auc(x[a & ~canon], x[~a & ~canon]), 3),
    recall_p99_dagar_med_D_score_gt0=round(float((p99 & on_any).sum() / max(1, p99.sum())), 3), p99_dagar=int(p99.sum()))

# ===== D2: månatlig GPRHA (från 1950, historik från 1900) =====
m = pd.read_excel(P("data", "D", "data_gpr_export.xls")); m = m.set_index(pd.to_datetime(m["month"]))
mp = exp_pct(m["GPRHA"].astype(float), 120)
Dm = (Dsc >= 50).resample("MS").max()
mi = pd.date_range("1950-01-01", "2026-11-01", freq="MS")
x = mp.reindex(mi).values; a = Dm.reindex(mi).fillna(False).values.astype(bool)
obs, p, ns = placebo(a, x, 1, 12)
res["D2_GPRHA_manad"] = dict(period="1950-01..2026-11", manader_aktiva=int(a.sum()), AUC=round(obs, 3), placebo_p=round(p, 4), n_placebo=ns)

# ===== F1: Federal Register, presidentdokument tulltaxa + USTR Section 301, publiceringsdag, alla dokument =====
fr = pd.concat([pd.read_csv(P("data", "F", f)) for f in ("fr_presdoc_hts.csv", "fr_ustr_301.csv")])
fr = fr.drop_duplicates("document_number"); cnt = pd.to_datetime(fr["publication_date"]).value_counts()
idx = pd.date_range("1994-01-01", "2026-11-30")
daily = cnt.reindex(pd.date_range("1994-01-01", "2026-12-31"), fill_value=0)
fwd = daily[::-1].rolling(31, min_periods=1).sum()[::-1]   # dokument publicerade dag t..t+30
x = fwd.reindex(idx).values.astype(float); a = (Fsc.reindex(idx) >= 50).values
obs, p, ns = placebo(a, x, 30, 365)
res["F1_FederalRegister_daglig"] = dict(period="1994-01-01..2026-11-30", dokument=int(len(fr)), dagar_aktiva=int(a.sum()),
    episoder=len(episodes([d for d, b in zip(idx, a) if b])), AUC=round(obs, 3), placebo_p=round(p, 4), n_placebo=ns)

# ===== F2: USITC årlig tullsats (tullpliktig import), deskriptiv, låg styrka =====
t = pd.read_csv(P("data", "F", "usitc_tariff-rate.csv")).set_index("year")["duties_to_dutiable_pct"].astype(float)
d2 = (t.shift(-1) - t.shift(1)).dropna()                    # förändring år t-1 -> t+1 (efterhandsfacit)
Fy = (Fsc >= 50).groupby(Fsc.index.year).max()
yrs = [y for y in d2.index if y in Fy.index and Fy[y]]
res["F2_USITC_ar"] = dict(period=f"{int(d2.index.min())}..{int(d2.index.max())}", aktiva_ar=yrs,
    percentil_per_ar={int(y): round(float((d2 <= d2[y]).mean()), 3) for y in yrs},
    AUC=round(auc(d2[[y in yrs for y in d2.index]], d2[[y not in yrs for y in d2.index]]), 3), not_="n<5: oavgjort per regel")

# ===== TECH-P2: BEA Y034-state -> CHAT-komposit utan dator, år 1952-2002 =====
def fred(f): s = pd.read_csv(P("data", "TECH", "fred", f)); return pd.to_numeric(s.set_index(pd.to_datetime(s.iloc[:, 0])).iloc[:, 1], errors="coerce")
real, nom, eq = fred("Y034RA3Q086SBEA.csv"), fred("Y034RC1Q027SBEA.csv"), fred("Y033RC1Q027SBEA.csv")
yoy = np.log(real).diff(4); share = nom / eq
qp = exp_pct(yoy.dropna(), 20).reindex(yoy.index)
near_max = share >= 0.95 * share.cummax().shift(1)
tq = (qp >= 0.8) & near_max
tq = tq[tq.index >= "1952-01-01"]
Ty = tq.groupby(tq.index.year).sum() >= 2
c = pd.read_csv(P("data", "TECH", "chat", "historical-adoption-of-technology.csv"), low_memory=False)
us = c[c["country_name"] == "United States"].set_index("year").apply(pd.to_numeric, errors="coerce")
us.loc[us.index < 1938, "radio"] = np.nan
pop = us["xlpopulation"]; skip = {"computer", "xlpopulation", "xlrealgdp"} | {k for k in us if k.startswith("pctiv")}
z = []
for k in us.columns:
    if k in skip or k == "country_name": continue
    s = (us[k] / pop if not k.startswith("pct") else us[k]).where(lambda v: v > 0)
    dl = np.log(s).diff().loc[1952:2002].dropna()
    if dl.notna().sum() >= 20 and dl.std() > 0: z.append(((dl - dl.mean()) / dl.std()).rename(k))
Z = pd.concat(z, axis=1); comp = Z.mean(axis=1).where(Z.notna().sum(axis=1) >= 3)
yi = list(range(1952, 2003)); x = comp.reindex(yi).values; a = Ty.reindex(yi).fillna(False).values.astype(bool)
obs, p, ns = placebo(a, x, 1, 3)
res["TECH_P2_BEA_mot_CHAT"] = dict(period="1952..2002", aktiva_ar=[y for y, b in zip(yi, a) if b], serier_i_komposit=len(z),
    AUC=round(obs, 3), placebo_p=round(p, 4), n_placebo=ns)

# ===== INST-A -> FR interimsregler (Fed, FDIC, OCC), stressmatchad kontroll =====
ia = pd.read_csv(P("data", "INST", "derived_INST_A_fed_offhours_mp_releases.csv"))
ia = ia[(ia["weekend"] == 1) | (ia["offhours"] == 1)]
ia_d = sorted(d for d in pd.to_datetime(ia["date"]) if d >= pd.Timestamp("2008-08-26"))
ifr = []
for f in glob.glob(P("data", "INST", "rodteam_fr_ifr", "*.json")):
    if os.path.basename(f).startswith("treasury"): continue
    for r in json.load(open(f)).get("results", []):
        if str(r.get("action") or "").lower().startswith("interim final rule"): ifr.append(pd.Timestamp(r["publication_date"]))
ifr = pd.Series(1, index=pd.DatetimeIndex(ifr)).groupby(level=0).sum()
def hit(d): return int(((ifr.index >= d) & (ifr.index <= d + pd.Timedelta(days=30))).any())
ep = episodes(ia_d); ep_hit = [hit(e[0]) for e in ep]
b = pd.read_csv(P("data", "INST", "rodteam_fred", "BAA10Y.csv")); b = b.set_index(pd.to_datetime(b.iloc[:, 0])).iloc[:, 1]
b = pd.to_numeric(b, errors="coerce").dropna(); bp = exp_pct(b, 2500)
hi = [d for d, v in bp.items() if v >= 0.9 and pd.Timestamp("2008-08-26") <= d <= pd.Timestamp("2026-11-20")
      and all(abs((d - e).days) > 60 for e in ia_d)]
cep = episodes(hi); c_hit = [hit(e[0]) for e in cep]
k1, n1, k0, n0 = sum(ep_hit), len(ep_hit), sum(c_hit), len(c_hit)
pool = np.array(ep_hit + c_hit); diff = k1 / n1 - (k0 / n0 if n0 else 0)
sims = [];
for _ in range(20000):
    rng.shuffle(pool); sims.append(pool[:n1].mean() - pool[n1:].mean())
pperm = float((1 + sum(s >= diff for s in sims)) / (1 + len(sims)))
res["INST_A_mot_FR_IFR"] = dict(period="2008-08-26..2026-11-20", INST_A_dagar=len(ia_d), INST_A_episoder=n1, IFR_dokument=int(ifr.sum()),
    traffandel_INST_A=round(k1 / n1, 3), kontroll_episoder=n0, traffandel_kontroll=round(k0 / n0, 3) if n0 else None,
    permutation_p=round(pperm, 4))

# ===== domregel (låst) =====
mains = {k: v for k, v in res.items() if "placebo_p" in v or "permutation_p" in v}
ps = sorted((v.get("placebo_p", v.get("permutation_p")), k) for k, v in mains.items()); m_ = len(ps); holm = {}; run = 0
for i, (p, k) in enumerate(ps): run = max(run, min(1, (m_ - i) * p)); holm[k] = run
for k, v in res.items():
    nep = v.get("episoder", v.get("INST_A_episoder", len(v.get("aktiva_ar", [])) or v.get("manader_aktiva", 99)))
    if k not in holm: v["dom"] = "OAVGJORT (deskriptiv, låg styrka)"; continue
    v["holm_p"] = round(holm[k], 4); eff = v.get("AUC")
    if eff is None: eff = 0.5 + (v["traffandel_INST_A"] - (v["traffandel_kontroll"] or 0)) / 2
    v["effekt_AUC_ekv"] = round(eff, 3)
    if nep < 5: v["dom"] = "OAVGJORT (färre än 5 episoder)"
    elif eff >= 0.70 and holm[k] <= 0.05: v["dom"] = "STÖDD"
    elif eff < 0.60 or holm[k] > 0.10: v["dom"] = "EJ STÖDD"
    else: v["dom"] = "OAVGJORT"
json.dump(res, open(sys.argv[2], "w"), indent=1, ensure_ascii=False, default=str)
print(json.dumps(res, indent=1, ensure_ascii=False, default=str))
