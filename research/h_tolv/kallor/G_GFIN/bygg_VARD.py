#!/usr/bin/env python3
"""Bygger dos_VARD.csv och prov_VARD.csv ur raw/. Kör: python3 -I bygg_VARD.py

Dos för G, Övervärdering:
  dos = max(0, x) * V
  x = ln(CAPE) minus snittet av alla ln(CAPE) sedan 1881 som var kända då (log-enheter)
  V = börsvärdet på icke-finansiella bolag i procent av BNP, senast publicerade kvartal
Enhet: procent av BNP. Noll = aktiemarknaden är uppmätt och inte högre värderad än sitt långa snitt.
"""
import os
import numpy as np
import pandas as pd

HAR = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HAR, "raw")
START, SLUT = pd.Timestamp("1970-01-01"), pd.Timestamp("2026-12-24")
VINSTLAGG = 5      # månader: vinster används först fem månader efter sin månad
PRISLAGG = 1       # månad: konsumentprisindex för månad m-1 är känt i slutet av månad m
Z1_DAGAR = 75      # Z.1 publiceras cirka 75 dagar efter kvartalet; verkliga dagar från 2003 kv4


def fred(namn):
    d = pd.read_csv(os.path.join(RAW, "fred_%s.csv" % namn), parse_dates=[0], index_col=0)
    return pd.to_numeric(d.iloc[:, 0], errors="coerce")


# 1. Månadsdata: pris och vinst (Shillers serier), konsumentpris (BLS från 1913, dessförinnan filens)
s = pd.read_csv(os.path.join(RAW, "datasets_sp500_data.csv"), parse_dates=["Date"], index_col="Date")
s.index = s.index.to_period("M")
pris = pd.to_numeric(s["SP500"], errors="coerce").replace(0, np.nan)
vinst = pd.to_numeric(s["Earnings"], errors="coerce").replace(0, np.nan)
kpi_fil = pd.to_numeric(s["Consumer Price Index"], errors="coerce")
bls = fred("CPIAUCNS")
bls.index = bls.index.to_period("M")
kpi = kpi_fil.where(kpi_fil.index < pd.Period("1913-01", "M"))
kpi = kpi.combine_first(bls.reindex(kpi.index))
kpi = kpi.where(kpi.index <= bls.last_valid_index())   # inga uppskattade värden efter sista officiella
kpi = kpi.ffill()                                      # oktober 2025 publicerades aldrig: senast kända gäller

# 2. CAPE med det som var känt i slutet av månaden
real_vinst = vinst / kpi
snitt10 = real_vinst.rolling(120, min_periods=120).mean().shift(VINSTLAGG)
cape = (pris / kpi.shift(PRISLAGG)) / snitt10
ln_cape = np.log(cape).dropna()
x = ln_cape - ln_cape.expanding().mean()

# 3. Börsvärde i procent av BNP, kvartal, med publiceringsdag
v = (fred("NCBEILQ027S") / 1000 / fred("GDP") * 100).dropna().loc["1951-10-01":]
v.index = v.index.to_period("Q")
z1 = pd.read_csv(os.path.join(RAW, "z1_publiceringsdagar.csv"), parse_dates=["period_slut", "fran"])
z1 = dict(zip(z1["period_slut"], z1["fran"]))
v_tab = pd.DataFrame({"v": v.values, "slut": v.index.end_time.normalize()})
v_tab["kand"] = [z1.get(d, d + pd.Timedelta(days=Z1_DAGAR)) for d in v_tab["slut"]]
v_tab = v_tab.sort_values("kand")

# 4. Dosen per månad: gäller från första dagen i nästa månad
m = pd.DataFrame({"x": x})
m["period_slut"] = m.index.to_timestamp(how="end").normalize()
m["fran"] = m["period_slut"] + pd.Timedelta(days=1)
m = pd.merge_asof(m.sort_values("period_slut"), v_tab[["kand", "v"]], left_on="period_slut", right_on="kand")
m["dos"] = m["x"].clip(lower=0) * m["v"]
ut = m[(m["fran"] >= START) & (m["fran"] <= SLUT)]
pd.DataFrame({"axel": "VARD", "fran": ut["fran"].dt.strftime("%Y-%m-%d"), "dos": ut["dos"].round(4),
              "period_slut": ut["period_slut"].dt.strftime("%Y-%m-%d"), "klocka": "publicerad"}
             ).to_csv(os.path.join(HAR, "dos_VARD.csv"), index=False)

# 5. Fenomenprov: Tobins q = börsvärde genom bolagens nettoförmögenhet till återanskaffningsvärde (Fed Z.1)
q = (fred("NCBEILQ027S") / fred("TNWMVBSNNCB")).dropna().loc["1951-10-01":]
pd.DataFrame({"datum": q.index.to_period("Q").end_time.strftime("%Y-%m-%d"), "varde": q.round(4).values}
             ).to_csv(os.path.join(HAR, "prov_VARD.csv"), index=False)

if __name__ == "__main__":
    d = ut.set_index("fran")["dos"]
    print("dos_VARD: %d rader, %s till %s, saknas %d" % (len(d), d.index[0].date(), d.index[-1].date(), d.isna().sum()))
    print("min %.2f median %.2f max %.2f (%s) senaste %.2f andel över noll %.2f"
          % (d.min(), d.median(), d.max(), d.idxmax().date(), d.iloc[-1], (d > 0).mean()))
    u = ut.iloc[-1]
    print("senaste: x = %.1f log-procent, börsvärde %.0f procent av BNP" % (100 * u["x"], u["v"]))
