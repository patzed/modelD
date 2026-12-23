"""Q-FENOMEN-2 (CLAUDE-CODE 2026-12-23): F prövat mot daglig tulluppbörd (DTS) och TPU; A_fysisk beskrivs mot WHO WER.
Förregistrerad: koden och FORREG_Q_FENOMEN_2.md hashas och committas före första körning.
Inga krisfönster, inga börskurser, ingen avkastning. Månads-/årsdata görs aldrig dagliga; dagliga states aggregeras upp.
Samma hjälpfunktioner och domregel som Q-FENOMEN-1, med episodräkningen rättad (alltid fältet 'episoder').
python3 -I test_fenomen_v2.py <q_fenomen-katalog> <ut.json>"""
import sys, os, json, bisect
import numpy as np, pandas as pd

R = sys.argv[1]; P = lambda *a: os.path.join(R, *a)

def auc(x_on, x_off):
    x_on, x_off = np.asarray(x_on, float), np.asarray(x_off, float)
    x_on, x_off = x_on[~np.isnan(x_on)], x_off[~np.isnan(x_off)]
    if len(x_on) == 0 or len(x_off) == 0: return float("nan")
    r = pd.Series(np.concatenate([x_on, x_off])).rank().values
    return float((r[:len(x_on)].sum() - len(x_on) * (len(x_on) + 1) / 2) / (len(x_on) * len(x_off)))

def placebo(act, x, step, minshift):
    act = np.asarray(act, bool); x = np.asarray(x, float); n = len(act)
    obs = auc(x[act], x[~act]); shifts = range(minshift, n - minshift + 1, step)
    sims = np.array([auc(x[np.roll(act, s)], x[~np.roll(act, s)]) for s in shifts]); sims = sims[~np.isnan(sims)]
    return obs, float((1 + (sims >= obs).sum()) / (1 + len(sims))), len(sims)

def episodes(dates, gap):
    out = []
    for d in sorted(dates):
        if not out or (d - out[-1][-1]).days > gap: out.append([d])
        else: out[-1].append(d)
    return out

def exp_pct(s, minobs):
    v = s.values; out = np.full(len(v), np.nan); hist = []
    for i, x in enumerate(v):
        if np.isnan(x): continue
        bisect.insort(hist, x)
        if len(hist) >= minobs: out[i] = bisect.bisect_right(hist, x) / len(hist)
    return pd.Series(out, index=s.index)

S = pd.read_csv(P("data", "states_v1.csv"), index_col=0, parse_dates=True)
Fsc = pd.to_numeric(S["F"].replace("UNKNOWN", np.nan))
res = {}

# Villkor från granskning/F2_rodteam.md är inarbetade. Känslighetsrader (_K) ingår inte i Holm och får ingen dom.
def rad_dag(namn, x, idx_, step, minshift, extra=None):
    a_ = (Fsc.reindex(idx_) >= 50).values; obs, p, ns = placebo(a_, x, step, minshift)
    r = dict(dagar_aktiva=int(a_.sum()), episoder=len(episodes([t for t, b in zip(idx_, a_) if b], 30)),
             AUC=round(obs, 3), placebo_p=round(p, 4), n_placebo=ns); r.update(extra or {}); res[namn] = r

# ===== F3: DTS tullinbetalningar, DTS-dagar (federala arbetsdagar). Huvud: fönster från dag t+1 t.o.m. tredje PMS-dagen
# (månadens största insättning = periodic monthly statement) efter t, mot samma fönster från samma kalenderläge 364 dagar tidigare.
d = pd.read_csv(P("data", "F", "dts", "dts_customs_daily.csv"), parse_dates=["record_date"])
d = d[d["record_date"] <= "2025-11-07"]                     # kategoribytet 2025-11-10 breddar innehållet: utesluts
v = d.set_index("record_date")["today_musd"].astype(float).sort_index()
pms = v.groupby(v.index.to_period("M")).transform(lambda s_: s_.index == s_.idxmax()).astype(bool).values
pi = np.flatnonzero(pms); vals = v.values
def win(i):
    k = np.searchsorted(pi, i, side="right") + 2
    return vals[i + 1:pi[k] + 1].sum() if k < len(pi) else np.nan
j = np.searchsorted(v.index.values, (v.index - pd.Timedelta(days=364)).values, side="right") - 1
fw = np.array([win(i) for i in range(len(v))]); lg = np.array([win(k) if k >= 0 else np.nan for k in j])
x3 = pd.Series(np.log(np.where(fw > 0, fw, np.nan)) - np.log(np.where(lg > 0, lg, np.nan)), index=v.index)
x3 = x3[v.index >= v.index[0] + pd.Timedelta(days=366)].dropna()
rad_dag("F3_DTS_tull_PMS_matchad", x3.values, x3.index, 21, 252,
        dict(period=f"{x3.index.min().date()}..{x3.index.max().date()} (DTS-dagar)", dts_dagar=len(x3)))
# Känslighet F3_K: 63 DTS-dagar framåt mot samma fönster 252 DTS-dagar tidigare
s63 = v.rolling(63).sum(); fwd = s63.shift(-63)
x3k = (np.log(fwd.where(fwd > 0)) - np.log(fwd.shift(252).where(fwd.shift(252) > 0))).dropna()
rad_dag("F3_K_DTS_63_252", x3k.values, x3k.index, 21, 252, dict(period=f"{x3k.index.min().date()}..{x3k.index.max().date()} (DTS-dagar)"))

# ===== F4: TPU daglig (TPUD_index), 7-dagarsmedel dag t-5..t+1 (delvis före händelsen), expanderande percentil (minst 365 dagar)
td = pd.read_excel(P("data", "F", "tpu", "tpu_web_latest.xlsx"), sheet_name="TPU_DAILY")
td = td.set_index(pd.to_datetime(td["DATE"]))["TPUD_index"].astype(float).asfreq("D")
idx = pd.date_range("2016-01-01", "2026-11-20")              # sista 30 dagarna utesluts (revidering)
tdp = exp_pct(td.rolling(7, min_periods=4).mean(), 365).shift(-1)
rad_dag("F4_TPU_daglig", tdp.reindex(idx).values, idx, 30, 365, dict(period="2016-01-01..2026-11-20", fonster="t-5..t+1"))
# Känslighet F4_K: framåtfönster t..t+6 (percentil räknad på det bakåtblickande medlet, sedan förskjutet)
tdk = exp_pct(td.rolling(7, min_periods=4).mean(), 365).shift(-6)
rad_dag("F4_K_TPU_framat", tdk.reindex(idx).values, idx, 30, 365, dict(period="2016-01-01..2026-11-20", fonster="t..t+6"))

# ===== F5: TPU månad, lokal överraskning log(TPU) minus median av 36 föregående månader, expanderande percentil (minst 120 mån)
tm = pd.read_excel(P("data", "F", "tpu", "tpu_web_latest.xlsx"), sheet_name="TPU_MONTHLY")
tm = tm.set_index(pd.to_datetime(tm["DATE"]))["TPU"].astype(float)
lm = np.log(tm.where(tm > 0)); base = lm.shift(1).rolling(36, min_periods=24).median()
Fm = (Fsc >= 50).resample("MS").max()
mi = pd.date_range("1970-01-01", "2026-10-01", freq="MS")
def rad_man(namn, serie, extra):
    x_ = exp_pct(serie, 120).reindex(mi).values; a_ = Fm.reindex(mi).fillna(False).values.astype(bool)
    obs, p, ns = placebo(a_, x_, 1, 12)
    r = dict(period="1970-01..2026-10", manader_aktiva=int(a_.sum()), episoder=len(episodes([t for t, b in zip(mi, a_) if b], 31)),
             AUC=round(obs, 3), placebo_p=round(p, 4), n_placebo=ns); r.update(extra); res[namn] = r
rad_man("F5_TPU_manad_lokal", (lm - base).dropna(), dict(matt="log(TPU) - median 36 föregående mån"))
rad_man("F5_K_TPU_manad_niva", tm, dict(matt="nivå"))

# ===== A-WER (deskriptiv, ingen dom): andel WER-poster per år vars titel innehåller ett generiskt utbrottsord.
# Villkor från granskning/A2_rodteam.md: rubrikposter (DON-dubblett) och standardposter utesluts; jämförelse bara inom
# samma redaktionella period (1990-2014 för 2003, 2015-2025 för 2020); 2003 märks beroende (A väcks av WHO:s SARS-listor).
w = pd.read_csv(P("data", "A", "wer", "wer_index.csv"))
w = w[w["tidskrift"].fillna("").str.contains("Weekly Epidemiological Record", case=False)]
w["ar_"] = pd.to_numeric(w["ar"].astype(str).str[:4], errors="coerce")
t_ = w["titel"].fillna("")
RUBRIK = r"^\s*(disease\s+)?outbreak news|le point sur les épidémies|health emergencies programme"
w["rubrik"] = t_.str.contains(RUBRIK, case=False, regex=True)
w = w[~t_.str.contains(r"\[full issue\]|^\s*index", case=False, regex=True)]
w = w[~w.duplicated(["ar_", "titel"], keep=False)]            # återkommande standardposter (samma titel flera gånger samma år)
SJUK = r"meningitis|typhus|parotitis|keratoconjunctivitis|dropsy|hepatitis|ha?emorrhagic|cerebrospinal|louse|jaundice|polyarthritis|myalgia|encephalitis|influenza"
LEX = r"outbreak|pandemic|flambée|épidémie|épidémique|pandémie|\bepidemics?\b(?!\s+(" + SJUK + r"))"
def wer_rad(df):
    df = df.assign(hit=df["titel"].fillna("").str.contains(LEX, case=False, regex=True))
    yr = df.groupby("ar_").agg(n=("hit", "size"), k=("hit", "sum")); yr["andel"] = yr["k"] / yr["n"]; out = {}
    for y, (lo, hi), lab in ((2003, (1990, 2014), "beroende (A väcks av WHO:s SARS-listor, samma rapportering som WER)"),
                             (2020, (2015, 2025), "oberoende serie (A från JHU CSSE), men samtidig, inte ledande")):
        g = yr.loc[lo:hi]
        if y in g.index:
            out[int(y)] = dict(andel=round(float(g.loc[y, "andel"]), 4), k=int(g.loc[y, "k"]), n=int(g.loc[y, "n"]),
                               percentil_inom_period=round(float((g["andel"] <= g.loc[y, "andel"]).mean()), 3), period=f"{lo}..{hi}",
                               ar_i_period=len(g), status=lab)
    return out, {int(k): int(v) for k, v in yr.loc[1990:2025, "n"].items()}
huvud, nper = wer_rad(w[~w["rubrik"]])
med_rubrik, _ = wer_rad(w)
res["A_WER_ar_deskriptiv"] = dict(lexikon=LEX, rubrik_uteslutna=RUBRIK, huvud_utan_rubrikposter=huvud,
    variant_med_rubrikposter_DON_dubblett=med_rubrik, poster_per_ar_1990_2025=nper,
    not_="2 väckningar: deskriptiv, ingen dom, ingen rank. Årsvärde inkluderar månader efter väckningen.")

# ===== låst domregel (som Q-FENOMEN-1), Holm över huvudraderna F3, F4, F5 =====
mains = {k: v for k, v in res.items() if "placebo_p" in v and "_K_" not in k}
ps = sorted((v["placebo_p"], k) for k, v in mains.items()); m_ = len(ps); holm = {}; run = 0
for i, (p, k) in enumerate(ps): run = max(run, min(1, (m_ - i) * p)); holm[k] = run
for k, v in res.items():
    if "_K_" in k: v["dom"] = "känslighet (ingen dom)"; continue
    if k not in holm: v["dom"] = "OAVGJORT (deskriptiv)"; continue
    v["holm_p"] = round(holm[k], 4); eff = v["AUC"]
    if v["episoder"] < 5: v["dom"] = "OAVGJORT (färre än 5 episoder)"
    elif eff >= 0.70 and holm[k] <= 0.05: v["dom"] = "STÖDD"
    elif eff < 0.60 or holm[k] > 0.10: v["dom"] = "EJ STÖDD"
    else: v["dom"] = "OAVGJORT"
json.dump(res, open(sys.argv[2], "w"), indent=1, ensure_ascii=False, default=str)
print(json.dumps(res, indent=1, ensure_ascii=False, default=str))
