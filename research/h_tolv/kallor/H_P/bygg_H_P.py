#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bygger underlaget för tillstånden H och P (axlarna H och PSTOP) ur raw/.

Körs:  python3 -I bygg_H_P.py      (kräver numpy, pandas och openpyxl)
Läser: raw/ i samma mapp som filen. Inget hämtas från nätet.
Skriver: dos_H_P.csv, prov_H_P.csv, prov_H_P_PSTOP.csv,
         handelser_PSTOP.csv, handelser_valuta_hor_till_E.csv, tackning_H_P.json

H      Corporate Bond Market Distress Index (CMDI), New York Fed.
       dos = 10 x max(0, CMDI - medianen av alla veckovärden som var kända då)
       Enhet: tiondelar av indexet över det egna normalläget.
       Medianen kräver 104 veckor (2005-2006), samma startfönster som källan.
PSTOP  Antal stängda handelsdagar så långt i det pågående oplanerade stoppet
       på New York-börsen. Alla andra vardagar är uppmätt noll.

Skriptet jämför aldrig dosen med BNP, recessioner, kurser eller andra tillstånd.
Ur Yahoos fil används bara DATUM (var det handel den dagen), aldrig kurser.
Fenomenproven (prov_*.csv) sparas bara. De jämförs inte med dosen här.
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from pandas import DateOffset
from pandas.tseries.holiday import (AbstractHolidayCalendar, GoodFriday, Holiday,
                                    USLaborDay, USThanksgivingDay,
                                    nearest_workday, sunday_to_monday)
from dateutil.relativedelta import MO, TU

ROT = Path(__file__).resolve().parent
RAW = ROT / "raw"
START = pd.Timestamp("1970-01-01")
HAMTAD = pd.Timestamp("2026-12-24")          # dagen då raw/ hämtades
FORSTA_PUBLICERING = pd.Timestamp("2022-06-29")  # New York Feds första månadsrelease
STARTFONSTER = 104                           # veckor, 2005-01-07 till 2006-12-29


# --------------------------------------------------------------------------- H
def las_cmdi(fil):
    x = pd.read_excel(RAW / fil, sheet_name="Index Data", header=None)
    rad = x.index[x[0].astype(str).str.strip() == "eow_friday"][0]
    d = x.iloc[rad + 1:, [0, 1]].dropna()
    s = pd.Series(d[1].astype(float).values, index=pd.to_datetime(d[0].values)).sort_index()
    assert s.index.is_unique
    assert (s.index.dayofweek == 4).all(), "alla värden ska gälla en fredag"
    assert (np.diff(s.index.values) == np.timedelta64(7, "D")).all(), "luckor i veckoserien"
    assert s.between(0, 1).all()
    return s


def sista_onsdag(ar, manad):
    d = pd.Timestamp(year=ar, month=manad, day=1) + pd.offsets.MonthEnd(0)
    return d - pd.Timedelta(days=(d.dayofweek - 2) % 7)


def bygg_H():
    s = las_cmdi("nyfed_market_cmdi.xlsx")
    # Kontroll 1: en äldre kopia (30 september 2025) ska ha samma värden, alltså ingen revidering.
    g = las_cmdi("egjl_market_cmdi_20250930.xlsx")
    gem = s.index.intersection(g.index)
    assert len(gem) == len(g)
    storsta_revidering = float((s[gem] - g[gem]).abs().max())
    assert storsta_revidering <= 0.0051, "större skillnad än avrundning"
    # Normalläget: medianen av allt som var känt då.
    normal = s.expanding(min_periods=STARTFONSTER).median()
    # Kontroll 2: New York Feds egen p50 i diagramfilen är samma median, avrundad.
    y = pd.read_excel(RAW / "nyfed_cmdi_interactive_data.xlsx", sheet_name="Sheet1")
    p50 = pd.Series(y["p50"].astype(float).values, index=pd.to_datetime(y["eow_friday"]))
    skillnad_p50 = float((normal.dropna() - p50.reindex(normal.dropna().index)).abs().max())
    assert skillnad_p50 <= 0.0101
    dos = (10 * (s - normal)).clip(lower=0).round(2)

    rader = [("H", START, np.nan, START, "rekonstruerad")]   # inte mätt före första raden nedan
    for p in pd.period_range("2005-01", "2026-12", freq="M"):
        fran = sista_onsdag(p.year, p.month)
        if fran > HAMTAD:
            # December 2026: sista onsdagen är den 30, men filen låg ute den 24 med data till den 18.
            fran = HAMTAD
        slut = s.index[s.index < fran].max()      # senaste fredag före publiceringen
        assert 5 <= (fran - slut).days <= 6
        v = dos.get(slut)
        if pd.isna(v):
            continue
        klocka = "publicerad" if fran >= FORSTA_PUBLICERING else "rekonstruerad"
        rader.append(("H", fran, float(v), slut, klocka))
    d = pd.DataFrame(rader, columns=["axel", "fran", "dos", "period_slut", "klocka"])
    info = {"storsta_revidering_sedan_2025-09-30": round(storsta_revidering, 4),
            "storsta_skillnad_mot_New_York_Feds_p50": round(skillnad_p50, 4),
            "cmdi_senaste": float(s.iloc[-1]), "median_senaste": float(normal.iloc[-1]),
            "cmdi_max": float(s.max()), "cmdi_max_vecka": str(s.idxmax().date()),
            "veckor": int(len(s))}
    return d, info


# ----------------------------------------------------------------------- PSTOP
HELDAG = [  # (första dag, sista dag, orsak, textrad som måste finnas i källan)
    ("1977-07-14", "1977-07-14", "Strömavbrott i New York",
     "Closed on July 14, 1977 (Thu): Power failure in NYC"),
    ("1985-09-27", "1985-09-27", "Orkanen Gloria",
     "Closed on Sep 27, 1985 (Fri): Hurricane Gloria"),
    ("2001-09-11", "2001-09-14", "Terrorattackerna den 11 september",
     "Closed on Sep 11-14, 2001 (Tue-Fri): Terrorist attack on World Trade Center"),
    ("2012-10-29", "2012-10-30", "Orkanen Sandy",
     "Closed on 10/29/2012 and 10/30/2012 due to Hurricane Sandy."),
]
SORGDAG = [
    ("1972-12-28", "Harry S. Truman", "Closed on Dec 28, 1972 (Thu): Former President Harry S. Truman funeral"),
    ("1973-01-25", "Lyndon B. Johnson", "Closed on Jan 25, 1973 (Thu): Former President Lyndon B. Johnson funeral"),
    ("1994-04-27", "Richard M. Nixon", "Closed on Apr 27, 1994 (Wed): Former President Richard M. Nixon"),
    ("2004-06-11", "Ronald Reagan", "Closed on Jun 11, 2004 (Fri): Former President Ronald Reagan National Day of Mourning"),
    ("2007-01-02", "Gerald Ford", "Closed on Jan 2, 2007 (Tue): Former President Gerald Ford National Day of Mourning"),
    ("2018-12-05", "George H.W. Bush", "Closed on 12/5/2018 due to George H.W. Bush's death."),
    ("2025-01-09", "Jimmy Carter", None),    # finns i den andra kalendern
]
# Delar av dagar: (datum, borta från, borta till, typ, orsak, textrad i källan)
DELAR = [
    ("1973-12-17", "10:00", "11:00", "oplanerat", "Isstorm", "Late Open 11am on Dec 17, 1973 (Mon): ice storm"),
    ("1974-01-16", "10:00", "10:15", "oplanerat", "Datorfel hos Merrill Lynch", "Late Open 10:15 on Jan 16, 1974 (Wed): Merrill Lynch computer trouble"),
    ("1974-04-10", "11:09", "11:35", "oplanerat", "Datorfel", "Break 11:09-11:35 on Apr 10, 1974 (Wed): computer malfunction"),
    ("1974-10-15", "11:46", "12:22", "oplanerat", "Kursbandet nere", "Break 11:46-12:22 on Oct 15, 1974 (Wed): Ticker down"),
    ("1974-11-22", "10:00", "10:15", "ovning", "Brandövning", "Late Open 10:15 on Nov 22, 1974 (Fri): Fire drill"),
    ("1975-01-07", "10:07", "10:50", "oplanerat", "Datorfel", "Break 10:07-10:50 on Jan 7, 1975 (Tue): Computer stopped"),
    ("1975-01-15", "13:24", "13:45", "oplanerat", "Datorfel", "Break 13:24-13:45 on Jan 15, 1975 (Wed): Computer stopped"),
    ("1975-02-07", "10:24", "11:00", "oplanerat", "Datorfel", "Break 10:24-11:00 on Feb 7, 1975 (Fri): Computer failure"),
    ("1975-02-12", "14:30", "16:00", "oplanerat", "Snöstorm", "Early Close 14:30 on Feb 12, 1975 (Wed): snowstorm"),
    ("1975-04-09", "10:09", "10:35", "oplanerat", "Datorfel", "Break 10:09-10:35 on Apr 9, 1975 (Wed): Computer stopped"),
    ("1976-02-02", "10:00", "11:15", "oplanerat", "Storm", "Late Open 11:15 on Feb 2, 1976 (Mon): storm"),
    ("1976-06-08", None, None, "ovning", "Brandövning, klockslag okänt i källan", "Late Open UNKNOWN (coded as 10:15) on Jun 8, 1976 (Tue): fire drill"),
    ("1976-08-09", "15:00", "16:00", "oplanerat", "Orkanvarning", "Early Close 15:00 on Aug 9, 1976 (Mon): hurricane watch"),
    ("1977-03-01", "10:24", "11:45", "oplanerat", "Brand", "Break 10:24-11:45 on Mar 1, 1977 (Tue): Fire on moving ramp"),
    ("1978-01-20", "10:00", "12:00", "oplanerat", "Snöstorm", "Late Open 12pm on Jan 20, 1978 (Fri): snowstorm"),
    ("1978-02-06", "14:00", "16:00", "oplanerat", "Snöstorm", "Early Close 2pm on Feb 6, 1978 (Mon): snowstorm"),
    ("1978-02-07", "10:00", "11:00", "oplanerat", "Snöstorm", "Late Open 11am on Feb 7, 1978 (Tue): snowstorm"),
    ("1980-10-13", "11:11", "12:04", "oplanerat", "Datorfel", "Break 11:11-12:04 on Oct 13, 1980 (Mon): Computer malfunction"),
    ("1981-03-30", "15:17", "16:00", "oplanerat", "Attentatet mot president Reagan", "Early Close 3:17pm on Mar 30, 1981 (Mon): President Reagan assassination attempt"),
    ("1981-09-09", "15:28", "16:00", "oplanerat", "Strömavbrott", "Early Close 3:28pm on Sep 9, 1981 (Wed): Con Edison power failure"),
    ("1981-09-16", "12:26", "12:45", "oplanerat", "Fel på brandlarm", "Break 12:26-12:45pm on Sep 16, 1981 (Wed): Fire alarm malfunction"),
    ("1982-12-28", "10:25", "11:00", "oplanerat", "Mindre brand", "Break 10:25-11:00am on Dec 28, 1982 (Tue): small fire"),
    ("1983-10-13", "13:51", "15:30", "oplanerat", "Kursbandet nere", "Break 13:51-15:30 on Oct 13, 1983 (Thu): low speed ticker malfunction"),
    ("1989-11-10", "09:30", "11:00", "oplanerat", "Elbrand", "Late Open 11am on Nov 10, 1989 (Fri): Electrical fire"),
    ("1990-11-23", "09:41", "11:15", "oplanerat", "Strömavbrott", "Break 9:41-11:15 on Nov 23, 1990 (Fri): Internal power failure"),
    ("1990-12-27", "09:30", "11:00", "oplanerat", "Transformatorexplosion", "Late Open 11am on Dec 27, 1990 (Thu): explosion of Con Edison transformer"),
    ("1991-10-22", "10:21", "10:45", "oplanerat", "Spänningsfall", "Break 10:21-10:45am on Oct 22, 1991 (Tue): power dip"),
    ("1994-02-11", "14:30", "16:00", "oplanerat", "Snöstorm", "Early Close 14:30 on Feb 11, 1994 (Fri): snowstorm"),
    ("1995-12-18", "09:30", "10:30", "oplanerat", "Datorfel", "Late Open 10:30am on Dec 18, 1995 (Mon): Computer system troubles"),
    ("1996-01-08", "09:30", "11:00", "oplanerat", "Snöstorm (sen öppning)", "Late Open 11am AND Early Close 2pm on Jan 8, 1996 (Mon): snowstorm"),
    ("1996-01-08", "14:00", "16:00", "oplanerat", "Snöstorm (tidig stängning)", "Late Open 11am AND Early Close 2pm on Jan 8, 1996 (Mon): snowstorm"),
    ("1997-10-27", "14:35", "15:05", "kursspärr", "Kursspärr, första stoppet", "Break 14:35-15:05 on Oct 27, 1997 (Mon): Circuit breaker triggered"),
    ("1997-10-27", "15:30", "16:00", "kursspärr", "Kursspärr, resten av dagen", "Early Close 3:30pm on Oct 27, 1997 (Mon): Circuit breaker triggered"),
    ("1998-10-26", "13:16", "14:15", "oplanerat", "Datorfel", "Break 13:16-14:15 on Oct 26, 1998 (Mon): Computer switch malfunction"),
    ("2001-06-08", "10:10", "11:35", "oplanerat", "Datorfel", "Break 10:10-11:35 on Jun 8, 2001 (Fri): computer systems connectivity problem"),
    ("2005-06-01", "15:56", "16:00", "oplanerat", "Kommunikationsfel", "Early Close 3:56pm on Jun 1, 2005 (Wed): Systems communication problem"),
    ("2015-07-08", "11:32", "15:10", "oplanerat", "Datorfel, bara NYSE (andra börser öppna)", "SEC:sec_data_highlight_2016-01"),
    ("2020-03-09", "09:34", "09:49", "kursspärr", "Kursspärr nivå 1, hela marknaden, 15 minuter", "SEC:sec_mwcb_report_2021"),
    ("2020-03-12", "09:35", "09:50", "kursspärr", "Kursspärr nivå 1, hela marknaden, 15 minuter", "SEC:sec_mwcb_report_2021"),
    ("2020-03-16", "09:30", "09:45", "kursspärr", "Kursspärr nivå 1, hela marknaden, 15 minuter", "SEC:sec_mwcb_report_2021"),
    ("2020-03-18", "12:56", "13:11", "kursspärr", "Kursspärr nivå 1, hela marknaden, 15 minuter", "SEC:sec_mwcb_report_2021"),
]
# Planerade förkortade dagar på grund av orderberg: (första, sista, stängde, orsak, textrad)
FORKORTAT = [
    ("1970-01-02", "1970-05-01", "15:00", "Orderberget (papperskrisen), förkortat sedan 1969-09-29", "Early Closes 15:00 on Sep 29, 1969 to May 1, 1970: Paperwork Crisis"),
    ("1987-10-23", "1987-10-30", "14:00", "Orderberg efter den 19 oktober", "Early Closes 2pm on Oct 23-30, 1987 (Fri-Fri): October 19th break volume"),
    ("1987-11-02", "1987-11-04", "14:30", "Orderberg", "Early Closes 2:30pm on Nov 2-4, 1987 (Mon-Wed)"),
    ("1987-11-05", "1987-11-06", "15:00", "Orderberg", "Early Closes 3pm on Nov 5-6, 1987 (Thu-Fri)"),
    ("1987-11-09", "1987-11-11", "15:30", "Orderberg", "Early Closes 3:30pm on Nov 9-11, 1987 (Mon-Wed)"),
    ("2002-09-11", "2002-09-11", None, "Årsdagen av den 11 september, öppnade 12:00", "Late Opening 12:00pm on Sep 11, 2002 (Wed): 1 year anniversary of 9/11 attack"),
]
VALUTA = [  # hör till E enligt katalogen, ingår aldrig i PSTOP
    ("1971-08-15", "löpande", "Dollarns inlösen mot guld stoppas (söndag kväll)",
     "New York Fed, Monthly Review, mars 1972, s. 43 (pdf-sida 1): \"On Sunday, August 15, President Nixon announced\" ... suspenderade \"convertibility of the dollar into gold and other reserve assets\"",
     "raw/nyfed_mr_1972_03_1.pdf"),
    ("1971-08-16", "1971-08-20", "De stora europeiska valutamarknaderna stängda, öppnade 23 augusti",
     "Samma sida: \"The major European governments kept their exchange markets closed all of the following week\"",
     "raw/nyfed_mr_1972_03_1.pdf"),
    ("1973-02-09", "1973-02-14", "Valutamarknader stängda i den meningen att centralbankerna inte ingrep, öppnade 14-15 februari",
     "FOMC, Record of policy actions 20 mars 1973 (pdf-sida 4): \"since February 9 had been closed in the sense that central banks had not intervened--reopened on February 14 and 15\"",
     "raw/fomcropa19730320.pdf"),
    ("1973-03-01", "1973-03-18", "Valutamarknader i Europa och Japan stängda, öppnade 19 mars",
     "FOMC, Record of policy actions 17 april 1973 (pdf-sida 4): \"had officially closed on March 1 and 2--reopened on March 19\"",
     "raw/fomcropa19730417.pdf"),
]


class NyseHelg(AbstractHolidayCalendar):
    """Ordinarie helgdagar. Används bara för att förklara vardagar utan handel."""
    rules = [
        Holiday("Nyår", month=1, day=1, observance=sunday_to_monday),
        Holiday("Martin Luther King", month=1, day=1, offset=DateOffset(weekday=MO(3)), start_date="1998-01-01"),
        Holiday("Washington 1970", month=2, day=22, observance=nearest_workday, end_date="1970-12-31"),
        Holiday("Presidents day", month=2, day=1, offset=DateOffset(weekday=MO(3)), start_date="1971-01-01"),
        GoodFriday,
        Holiday("Memorial Day", month=5, day=31, offset=DateOffset(weekday=MO(-1)), start_date="1971-01-01"),
        Holiday("Juneteenth", month=6, day=19, observance=nearest_workday, start_date="2022-01-01"),
        Holiday("4 juli", month=7, day=4, observance=nearest_workday),
        USLaborDay,
        USThanksgivingDay,
        Holiday("Jul", month=12, day=25, observance=nearest_workday),
    ]


def valdagar():
    # Valdagen var ordinarie helgdag på börsen presidentvalsåren till och med 1980.
    return [pd.Timestamp(year=a, month=11, day=2) + DateOffset(weekday=TU(1)) for a in (1972, 1976, 1980)]


def normal_tid(dag):
    # Öppettider så som kalendern i raw/ kodar dem. De verkliga skiftena låg inne i åren 1974 och 1985.
    if dag < pd.Timestamp("1974-01-01"):
        return "10:00", "15:30"
    if dag < pd.Timestamp("1985-01-01"):
        return "10:00", "16:00"
    return "09:30", "16:00"


def minuter(a, b):
    h = lambda t: int(t[:2]) * 60 + int(t[3:])
    return h(b) - h(a)


def bygg_PSTOP():
    kal1 = (RAW / "pmc_calendars_nyse.py.txt").read_text(encoding="utf-8")
    kal1_lista = (RAW / "pmc_holidays_nyse.py.txt").read_text(encoding="utf-8")
    kal2 = (RAW / "xc_us_holidays.py.txt").read_text(encoding="utf-8") + \
        (RAW / "xc_xnys.py.txt").read_text(encoding="utf-8")
    j = json.loads((RAW / "yahoo_gspc.json").read_text(encoding="utf-8"))
    ts = j["chart"]["result"][0]["timestamp"]
    handel = set(pd.to_datetime(ts, unit="s", utc=True).tz_convert("America/New_York")
                 .tz_localize(None).normalize())

    vardagar = pd.bdate_range(START, HAMTAD)
    stopp, hand = {}, []
    for a, b, orsak, rad in HELDAG:
        assert rad in kal1, rad
        dagar = pd.bdate_range(a, b)
        for n, d in enumerate(dagar, 1):
            assert re.search(r'Timestamp\("%s"' % d.date(), kal2), f"{d.date()} saknas i kalender 2"
            assert d not in handel, f"handel fanns {d.date()}"
            stopp[d] = n
            hand.append((d, "hel dag, oplanerad", orsak, "", "", 1.0, 1, rad,
                         "raw/xc_us_holidays.py.txt", "ingen handel i raw/yahoo_gspc.json"))
    sorg = []
    for a, namn, rad in SORGDAG:
        d = pd.Timestamp(a)
        assert rad is None or rad in kal1, rad
        assert re.search(r"%d/%d/%d" % (d.month, d.day, d.year), kal2), a
        assert re.search(a, kal1_lista), a
        assert d not in handel
        sorg.append(d)
        hand.append((d, "hel dag, sorgdag aviserad i förväg", namn, "", "", 1.0, 0,
                     rad or "raw/pmc_holidays_nyse.py.txt", "raw/xc_xnys.py.txt", "ingen handel i raw/yahoo_gspc.json"))
    for a, f, t, typ, orsak, rad in DELAR:
        d = pd.Timestamp(a)
        if rad.startswith("SEC:"):
            assert (RAW / (rad[4:] + ".pdf")).exists()
            kalla = "raw/" + rad[4:] + ".pdf"
        else:
            assert rad in kal1, rad
            kalla = rad
        assert d in handel, a
        o, c = normal_tid(d)
        andel = np.nan if f is None else round(minuter(f, t) / minuter(o, c), 3)
        hand.append((d, "del av dag, " + typ, orsak, f or "", t or "", andel, 0, kalla, "", "handel fanns samma dag"))
    for a, b, stangde, orsak, rad in FORKORTAT:
        assert rad in kal1, rad
        for d in pd.bdate_range(a, b):
            if d not in handel:
                continue
            o, c = normal_tid(d)
            f, t = (stangde, c) if stangde else (o, "12:00")
            hand.append((d, "del av dag, planerad förkortning", orsak, f, t,
                         round(minuter(f, t) / minuter(o, c), 3), 0, rad, "", "handel fanns samma dag"))

    # Fullständighetsprov: varje vardag utan handel måste ha en förklaring.
    helg = set(NyseHelg().holidays(START, HAMTAD)) | set(valdagar())
    utan = [d for d in vardagar if d not in handel]
    oforklarade = [d for d in utan if d not in helg and d not in stopp and d not in sorg]
    assert not oforklarade, oforklarade

    d = pd.DataFrame({"axel": "PSTOP", "fran": vardagar,
                      "dos": [float(stopp.get(x, 0)) for x in vardagar],
                      "period_slut": vardagar, "klocka": "publicerad"})
    h = pd.DataFrame(hand, columns=["datum", "typ", "orsak", "borta_fran", "borta_till", "andel_av_dagen",
                                    "i_dosen", "kalla_1", "kalla_2", "kontroll"]).sort_values(["datum", "borta_fran"])
    info = {"vardagar": len(vardagar), "vardagar_med_handel": len(vardagar) - len(utan),
            "ordinarie_helgdagar": len([x for x in utan if x in helg]),
            "sorgdagar": len(sorg), "oplanerade_heldagar": len(stopp), "oforklarade_dagar": len(oforklarade)}
    return d, h, info


def bygg_prov_PSTOP():
    """Oberoende mätning av samma fenomen: en ANNAN marknadsplats, Nasdaq, via Federal Reserve i St. Louis.
    varde = 1 om Nasdaq saknar notering den vardagen, annars 0. Ordinarie helgdagar ingår (värde 1) och
    ska räknas bort med samma helgregel när provet görs efter låsningen. Kurserna används inte."""
    x = pd.read_csv(RAW / "fred_NASDAQCOM.csv", parse_dates=["observation_date"], index_col=0).iloc[:, 0]
    x = pd.to_numeric(x, errors="coerce")
    dagar = pd.bdate_range(x.index.min(), x.index.max())
    return pd.DataFrame({"datum": dagar, "varde": x.reindex(dagar).isna().astype(int).values})


# ----------------------------------------------------------------- fenomenprov
def bygg_prov_H():
    """Primärhandlarnas egna svar till Federal Reserve (SCOOS), oberoende av CMDI:s handelsdata.
    Nettoandel som säger att likviditet och funktion FÖRSÄMRATS i företagsobligationer de senaste tre
    månaderna, snitt av hög och låg kreditkvalitet. Datum: den 15 i kvartalets andra månad (enkäten görs då)."""
    d = None
    for k in ("EXHE3C5Q55NP", "EXHE3C5Q59NP"):
        x = pd.read_csv(RAW / f"fred_{k}.csv", parse_dates=["observation_date"], index_col=0)
        d = x if d is None else d.join(x, how="outer")
    v = -d.mean(axis=1, skipna=False)
    ut = pd.DataFrame({"datum": v.index + DateOffset(months=1, days=14), "varde": v.round(2).values})
    return ut.dropna()


def tackning(d):
    x = d.dropna(subset=["dos"])
    i = x["dos"].idxmax()
    return {"fran": str(x["fran"].min().date()), "till": str(x["fran"].max().date()), "rader": int(len(x)),
            "min": float(x["dos"].min()), "median": round(float(x["dos"].median()), 3),
            "andel_over_noll": round(float((x["dos"] > 0).mean()), 5),
            "max": float(x["dos"].max()), "max_fran": str(x.loc[i, "fran"].date()),
            "max_period_slut": str(x.loc[i, "period_slut"].date()),
            "senaste": float(x["dos"].iloc[-1]), "senaste_fran": str(x["fran"].iloc[-1].date())}


def main():
    H, iH = bygg_H()
    P, hand, iP = bygg_PSTOP()
    ut = pd.concat([H, P], ignore_index=True)
    assert (ut["dos"].dropna() >= 0).all()
    assert not ut.duplicated(["axel", "fran"]).any()
    assert (ut["period_slut"] <= ut["fran"]).all()
    ut.to_csv(ROT / "dos_H_P.csv", index=False, date_format="%Y-%m-%d")
    bygg_prov_H().to_csv(ROT / "prov_H_P.csv", index=False, date_format="%Y-%m-%d")
    bygg_prov_PSTOP().to_csv(ROT / "prov_H_P_PSTOP.csv", index=False, date_format="%Y-%m-%d")
    hand.to_csv(ROT / "handelser_PSTOP.csv", index=False, date_format="%Y-%m-%d")
    pd.DataFrame(VALUTA, columns=["fran", "till", "handelse", "kalla_och_citat", "fil"]) \
        .to_csv(ROT / "handelser_valuta_hor_till_E.csv", index=False)
    t = {"H": {**tackning(H), **iH}, "PSTOP": {**tackning(P), **iP}}
    (ROT / "tackning_H_P.json").write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(t, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
