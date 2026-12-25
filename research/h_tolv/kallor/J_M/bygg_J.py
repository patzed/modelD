#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bygger dos_J.csv (axel J, Lokal bankkris). Kör: python3 -I bygg_J.py

Dos(dag) = 100 * inlåning i banker och sparkassor som FDIC räknar som stängda
           (RESTYPE = FAILURE) de senaste 365 dagarna / USA:s personinkomster (årstakt).
Enheten är källans egen: Ashcraft (2003, NY Fed SR 176), θ = inlåning i fallerade
banker genom personinkomsten.

- Ett fallissemang räknas från dagen efter stängningen (FAILDATE + 1) och faller ur
  fönstret 366 dagar efter stängningen.
- Personinkomsten (FRED PI) för månad m används från den första i månad m + 3, alltså två
  hela månader efter månadens slut. Det täcker även de publiceringar som blev försenade.
- Noll = ingen stängning på 365 dagar. Det är uppmätt, eftersom FDIC:s lista är en
  totallista. Undantag: FSLIC-försäkrade sparkassor (S&L) finns i listan först från 1980.
"""
import json
from pathlib import Path

import pandas as pd

HAR = Path(__file__).resolve().parent
RAW = HAR / "raw"
START = pd.Timestamp("1970-01-01")
SLUT = pd.Timestamp("2026-12-24")   # dagen då rådata hämtades
FONSTER = 365


def las_fallissemang():
    with open(RAW / "fdic_failures_full.json", encoding="utf-8") as f:
        d = json.load(f)
    r = pd.DataFrame([x["data"] for x in d["data"]])
    if len(r) != d["meta"]["total"]:
        raise SystemExit("FDIC-filen är inte komplett")
    r["dag"] = pd.to_datetime(r["FAILDATE"], format="%m/%d/%Y")
    r["inl_mdr"] = pd.to_numeric(r["QBFDEP"], errors="coerce") / 1e6   # tusen dollar -> miljarder
    r = r[(r["RESTYPE"] == "FAILURE") & (r["dag"] >= START - pd.Timedelta(days=FONSTER + 1))]
    if r["inl_mdr"].isna().any():
        raise SystemExit("Stängd bank utan uppgift om inlåning")
    return r[["dag", "inl_mdr"]].sort_values("dag").reset_index(drop=True)


def las_personinkomst():
    p = pd.read_csv(RAW / "fred" / "PI.csv")
    p.columns = ["manad", "pi"]
    p["manad"] = pd.to_datetime(p["manad"])
    p["pi"] = pd.to_numeric(p["pi"], errors="coerce")
    p = p.dropna()
    p["fran"] = p["manad"] + pd.DateOffset(months=3)
    return p[["fran", "pi"]].sort_values("fran").reset_index(drop=True)


def main():
    f = las_fallissemang()
    p = las_personinkomst()
    en_dag = pd.Timedelta(days=1)
    in_dag = f["dag"] + en_dag                              # blir känt
    ut_dag = f["dag"] + pd.Timedelta(days=FONSTER + 1)      # faller ur fönstret
    dagar = sorted(set(in_dag) | set(ut_dag) | set(p["fran"]) | {START})
    dagar = [t for t in dagar if START <= t <= SLUT]
    rader = []
    for t in dagar:
        aktiva = f.loc[(in_dag <= t) & (ut_dag > t), "inl_mdr"]
        pi = p.loc[p["fran"] <= t, "pi"].iloc[-1]
        dos = 100.0 * aktiva.sum() / pi if len(aktiva) else 0.0
        rader.append(("J", t.strftime("%Y-%m-%d"), round(float(dos), 6),
                      (t - en_dag).strftime("%Y-%m-%d"), "publicerad"))
    ut = pd.DataFrame(rader, columns=["axel", "fran", "dos", "period_slut", "klocka"])
    ut.to_csv(HAR / "dos_J.csv", index=False)

    # Bara täckning och storlek, viktat per kalenderdag.
    s = pd.Series(ut["dos"].values, index=pd.to_datetime(ut["fran"]))
    d = s.reindex(pd.date_range(START, SLUT), method="ffill")
    print(f"J: {len(ut)} rader, {ut.fran.min()} till {ut.fran.max()}")
    print(f"  median {d.median():.4f}  andel över noll {100 * (d > 0).mean():.1f} %"
          f"  max {d.max():.3f} ({d.idxmax().date()})  senaste {d.iloc[-1]:.4f} ({d.index[-1].date()})")


if __name__ == "__main__":
    main()
