#!/usr/bin/env python3
"""Bygger dos_GFIN.csv och prov_GFIN.csv ur raw/. Kör: python3 -I bygg_GFIN.py

Dos för G-FIN, Överinvestering, som stockmått (kapitalöverhäng):
  dos = max(0, K - snittet av K under de 40 föregående kvartalen)
  K = icke-finansiella bolags maskiner och utrustning till dagens priser (Fed Z.1), i procent av de senaste
      fyra kvartalens BNP. Källan (Caballero, Engel och Haltiwanger 1995) använder årsdata. Med ett enda kvartals
      BNP skulle ett tillfälligt BNP-fall ensamt se ut som för mycket kapital.
Enhet: procent av BNP. Noll = maskinkapitalet är uppmätt och inte större än de tio åren före.
"""
import os
import pandas as pd

HAR = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HAR, "raw")
SLUT = pd.Timestamp("2026-12-24")
FONSTER = 40       # kvartal; tioårssnitt är projektets befintliga normalläge för B och D
Z1_DAGAR = 75      # Z.1 publiceras cirka 75 dagar efter kvartalet; verkliga dagar från 2003 kv4


def fred(namn):
    d = pd.read_csv(os.path.join(RAW, "fred_%s.csv" % namn), parse_dates=[0], index_col=0)
    return pd.to_numeric(d.iloc[:, 0], errors="coerce")


# 1. Maskinkapital i procent av BNP (miljoner dollar genom miljarder dollar i årstakt, snitt av fyra kvartal)
k = (fred("ESABSNNCB") / 1000 / fred("GDP").rolling(4).mean() * 100).dropna().loc["1951-10-01":]
k.index = k.index.to_period("Q")
assert (k.index == pd.period_range(k.index[0], k.index[-1], freq="Q")).all(), "lucka i kvartalen"

# 2. Avvikelse från de tio föregående årens snitt; bara värden som redan fanns
normal = k.shift(1).rolling(FONSTER, min_periods=FONSTER).mean()
dos = (k - normal).clip(lower=0).where(normal.notna()).dropna()

# 3. Publiceringsdag
z1 = pd.read_csv(os.path.join(RAW, "z1_publiceringsdagar.csv"), parse_dates=["period_slut", "fran"])
z1 = dict(zip(z1["period_slut"], z1["fran"]))
slut = dos.index.end_time.normalize()
fran = pd.DatetimeIndex([z1.get(d, d + pd.Timedelta(days=Z1_DAGAR)) for d in slut])
ut = pd.DataFrame({"axel": "GFIN", "fran": fran, "dos": dos.round(4).values, "period_slut": slut,
                   "klocka": "rekonstruerad"})
ut = ut[ut["fran"] <= SLUT]
ut.assign(fran=ut["fran"].dt.strftime("%Y-%m-%d"), period_slut=ut["period_slut"].dt.strftime("%Y-%m-%d")
          ).to_csv(os.path.join(HAR, "dos_GFIN.csv"), index=False)

# 4. Fenomenprov: ledig kapacitet i tillverkningsindustrin (Fed G.17), snittet sedan 1948 som var känt då minus nivån.
#    Samma uppsats som visar kapitalkvoten (French, Klier, Oppedahl 2002) använder detta som sitt första överhängsmått.
u = fred("CUMFNS").dropna()
u.index = u.index.to_period("M")
kv = u.groupby(u.index.asfreq("Q")).agg(["mean", "count"])
kv = kv[kv["count"] == 3]["mean"]
ledig = (kv.expanding(min_periods=40).mean() - kv).dropna()
pd.DataFrame({"datum": ledig.index.end_time.strftime("%Y-%m-%d"), "varde": ledig.round(4).values}
             ).to_csv(os.path.join(HAR, "prov_GFIN.csv"), index=False)

if __name__ == "__main__":
    d = ut.set_index("fran")["dos"].loc["1969-12-01":]
    print("dos_GFIN: %d rader från %s till %s, saknas %d" % (len(ut), ut["fran"].iloc[0].date(), ut["fran"].iloc[-1].date(), ut["dos"].isna().sum()))
    print("från 1970: min %.2f median %.2f max %.2f (%s) senaste %.2f andel över noll %.2f"
          % (d.min(), d.median(), d.max(), d.idxmax().date(), d.iloc[-1], (d > 0).mean()))
    print("senaste kvot %.2f procent av BNP, normalt %.2f" % (k.iloc[-1], normal.iloc[-1]))
