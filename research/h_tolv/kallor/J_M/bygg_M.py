#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bygger dos_M.csv (axel M, Belåning och kort finansiering). Kör: python3 -I bygg_M.py

Dos = räntan på företagscertifikat minus räntan på statsskuldväxlar med samma löptid,
      den del som ligger över gapets egen median de senaste 120 månaderna. Annars noll.
Effekten är SAKNAS (se effekt_M.json). Dosen är alltså uppmätt men ska inte rangordnas.

Skarv. Varje löptid jämförs med sin egen median:
- till och med augusti 1997: månadssnitt, sex månaders löptid. CP6M minus TB6MS. Före 1970
  NBER:s M13002 (identisk med CP6M i överlappet 1970-71), bara för att räkna fram medianen.
- därefter: dagsvärden, tre månaders löptid. DCPN3M (AA, icke-finansiella bolag) minus DTB3.
  Medianen bygger på CP3M minus TB3MS till och med augusti 1997, sedan på dagsseriens månadssnitt.
  Dagar då Fed inte kunde räkna fram en ränta saknar värde. Senast kända värde gäller.
Fördröjning:
- månadssnitt: den 8 i nästa månad (H.15 kom varje måndag med föregående vecka)
- dagsvärden: nästa bankdag
"""
from pathlib import Path

import numpy as np
import pandas as pd

HAR = Path(__file__).resolve().parent
FRED = HAR / "raw" / "fred"
SLUT = pd.Timestamp("2026-12-24")
SKARV = pd.Timestamp("1997-09-01")
MANADER = 120
MINST = 100


def las(namn):
    d = pd.read_csv(FRED / f"{namn}.csv")
    d.columns = ["d", "v"]
    s = pd.Series(pd.to_numeric(d["v"], errors="coerce").values, index=pd.to_datetime(d["d"]))
    return s.dropna().sort_index()


def main():
    # Månadsdelen
    nber, cp6, tb6 = las("M13002US35620M156NNBR"), las("CP6M"), las("TB6MS")
    cp = pd.concat([nber[nber.index < cp6.index[0]], cp6])
    man = (cp - tb6).dropna()
    man = man[man.index < SKARV]

    # Dagsdelen
    vaxel = las("DTB3")
    dag = (las("DCPN3M") - vaxel).dropna()
    dag = dag[dag.index >= SKARV]

    # Tremånadersgapets månadssnitt, bara till dagsdelens jämförelseläge
    tre = (las("CP3M") - las("TB3MS")).dropna()
    tre = pd.concat([tre[tre.index < SKARV],
                     dag.groupby(dag.index.to_period("M").to_timestamp()).mean()])

    def normal(snitt, fore_manad, t):
        """Median av de senaste 120 månaderna före observationsmånaden som var kända dag t."""
        kand = snitt.index + pd.DateOffset(months=1) + pd.Timedelta(days=7)
        fonster = snitt[(snitt.index < fore_manad) & (kand <= t)
                        & (snitt.index >= fore_manad - pd.DateOffset(months=MANADER))]
        return float(np.median(fonster.values)) if len(fonster) >= MINST else np.nan

    rader = []
    for m, v in man.items():
        t = m + pd.DateOffset(months=1) + pd.Timedelta(days=7)
        if t < pd.Timestamp("1969-12-01"):
            continue                       # bara det värde som gällde den 1 januari 1970 och framåt
        n = normal(man, m, t)
        rader.append((t, max(0.0, v - n), m + pd.offsets.MonthEnd(0)))
    sista_manad = rader[-1][0]

    bankdagar = vaxel.index
    for d, v in dag.items():
        nasta = bankdagar[bankdagar > d]
        t = nasta[0] if len(nasta) else d + pd.offsets.BDay(1)
        if t <= sista_manad or t > SLUT:
            continue
        n = normal(tre, d.to_period("M").to_timestamp(), t)
        rader.append((t, max(0.0, v - n), d))

    ut = pd.DataFrame(rader, columns=["fran", "dos", "period_slut"])
    if ut["dos"].isna().any() or ut["fran"].duplicated().any():
        raise SystemExit("Saknat jämförelseläge eller dubbla datum")
    ut["axel"], ut["klocka"] = "M", "publicerad"
    ut["dos"] = ut["dos"].round(4)
    for k in ("fran", "period_slut"):
        ut[k] = ut[k].dt.strftime("%Y-%m-%d")
    ut = ut[["axel", "fran", "dos", "period_slut", "klocka"]]
    ut.to_csv(HAR / "dos_M.csv", index=False)

    # Bara täckning och storlek, viktat per kalenderdag. Äldre än 45 dagar räknas som saknat.
    s = pd.Series(ut["dos"].values, index=pd.to_datetime(ut["fran"]))
    kal = pd.date_range("1970-01-01", SLUT)
    d = s.reindex(s.index.union(kal)).ffill().reindex(kal)
    alder = pd.Series(s.index, index=s.index).reindex(s.index.union(kal)).ffill().reindex(kal)
    for_gammal = (kal.to_series() - alder).dt.days > 45
    d = d.mask(for_gammal)
    print(f"M: {len(ut)} rader, {ut.fran.min()} till {ut.fran.max()}")
    print(f"  median {d.median():.4f}  andel över noll {100 * (d.dropna() > 0).mean():.1f} %"
          f"  max {d.max():.3f} ({d.idxmax().date()})  senaste {d.iloc[-1]:.4f} ({d.index[-1].date()})"
          f"  dagar utan färskt värde {int(for_gammal.sum())}")


if __name__ == "__main__":
    main()
