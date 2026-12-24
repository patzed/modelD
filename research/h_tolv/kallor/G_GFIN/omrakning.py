#!/usr/bin/env python3
"""Räknar om källornas tal till procentenheter BNP på fyra kvartal per enhet dos. Kör: python3 -I omrakning.py
Alla ingångstal är avskrivna ur källorna i raw/ (sida anges). Inget jämförs med utfallet i BNP."""
import io, os, zipfile
import numpy as np
import pandas as pd

HAR = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HAR, "raw")
Z = 1.28


def fred(n):
    d = pd.read_csv(os.path.join(RAW, "fred_%s.csv" % n), parse_dates=[0], index_col=0)
    return pd.to_numeric(d.iloc[:, 0], errors="coerce")


print("=== VARD ===")
# Steg 1: López-Salido, Stein, Zakrajšek, FEDS 2015-028r1, tabell B-2 s. 50, 1952-2015
b, se = 0.108, 0.031
# Steg 2: Greenbook 16 aug 2001, "P-E ratio adjustment", tabell s. I-15, text s. I-17
bnp4 = (0.1 + 0.5) / 2                         # lägre BNP på fyra kvartal (två halvårstal i årstakt)
hela = -np.log(18 / 26) * 100                  # P/E från 26 till 18, log-procent
manader_till_juni, manader_till_dec = 10.5, 16.5  # mitten av augusti 2001 till juni resp. december 2002
fall4 = hela * manader_till_juni / manader_till_dec
per_logp = bnp4 / fall4
V = fred("NCBEILQ027S") / 1000 / fred("GDP")
v01 = V["2001-04-01"]
per_bnp = per_logp / v01
print("hela fallet %.1f log-procent, inom fyra kvartal %.1f, BNP -%.2f => %.4f pp per log-procent" % (hela, fall4, bnp4, per_logp))
print("börsvärde 2001 kv2 = %.3f BNP => %.4f pp per 1 procent av BNP i förlorat börsvärde" % (v01, per_bnp))
# Övre änden: Greenbook 20 juni 2002, "Stock market decline" s. I-14/15: -20 procent till årets slut, -0,40 pp på fyra kvartal
per_logp_hog = 0.40 / (-np.log(0.8) * 100)
per_bnp_hog = per_logp_hog / V["2002-01-01"]
print("övre: %.4f pp per log-procent, börsvärde 2002 kv1 %.3f BNP => %.4f per procent av BNP" % (per_logp_hog, V["2002-01-01"], per_bnp_hog))
med, p90 = b * per_bnp, (b + Z * se) * per_bnp_hog
print("MEDIAN %.5f  P10 0  P90 %.5f pp per 1 procent av BNP" % (med, p90))
D = pd.read_csv(os.path.join(HAR, "dos_VARD.csv"))
print("senaste dos %.1f => %.2f pp (0 till %.2f); högsta dos %.1f => %.2f" % (D.dos.iloc[-1], -med * D.dos.iloc[-1], -p90 * D.dos.iloc[-1], D.dos.max(), -med * D.dos.max()))
# Kontroll A: tre cent konsumtion per dollar (Tealbook 9 mars 2018 s. 40-41). Jämnt fall under året ger i snitt halva förlusten.
print("kontroll A: 3 cent per dollar, halva året i snitt: %.4f pp per procent av BNP" % (0.03 / 2))
# Kontroll B: FCI-G (FEDS Note 30 juni 2023, tabell 1): plötsligt, varaktigt kursfall 1 procent = 0,0213 pp
print("kontroll B: FCI-G 0.0213 per procent, börsvärde 2023 kv1 %.2f BNP => %.4f" % (V["2023-01-01"], 0.02132 / V["2023-01-01"]))
# Kontroll C: Fed-modellens offentliga version, konsumtionsekvationerna, jämnt kursfall 1 procent under fyra kvartal
z = zipfile.ZipFile(os.path.join(RAW, "frbus_data_only_package_202610.zip"))
h = pd.read_csv(io.BytesIO(z.read("data_only_package/HISTDATA.TXT")), index_col="OBS")
for kv in ("2001Q2", "2026Q2"):
    r = h.loc[kv]
    andel = r.WPS / (r.WPS + r.WPO)
    q = [0.187 * andel * -0.25 * j for j in range(5)]          # önskad konsumtion, procent
    y = [0.0, 0.0]; d = [0.0, 0.0]
    for j in range(1, 5):
        dy = 0.692 * (0.158 * (q[j - 1] - y[j - 1 + 1]) + 0.412 * d[-1]); d.append(dy); y.append(y[-1] + dy)
    e = [0.0, 0.0]; de = [0.0, 0.0]
    for j in range(1, 5):
        dx = 0.156 * (q[j - 1] - e[-1]) - 0.06 * de[-1]; de.append(dx); e.append(e[-1] + dx)
    c = (0.735 * y[-1] + 0.106 * e[-1]) * r.ECNIAN / r.XGDPN
    bv = V["2001-04-01" if kv == "2001Q2" else "2026-04-01"]
    print("kontroll C %s: aktiernas andel %.3f, bara konsumtionen, utan följdverkningar: %.4f pp per procent kursfall = %.4f per procent av BNP" % (kv, andel, -c, -c / bv))
# Utdelningarnas del av led 1: källans avkastning räknar in utdelningar, men bara kursen ändrar förmögenheten
s = pd.read_csv(os.path.join(RAW, "datasets_sp500_data.csv"), parse_dates=["Date"], index_col="Date")
da = (pd.to_numeric(s["Dividend"], errors="coerce").replace(0, np.nan) / pd.to_numeric(s["SP500"], errors="coerce")).dropna()
for namn, y in (("snitt 1952-2015", da["1952":"2015"].mean()), ("senaste, %s" % da.index[-1].date(), da.iloc[-1])):
    print("utdelningar (%s): direktavkastning %.2f procent => kursdelen av 0,108 är %.0f procent mindre" % (namn, 100 * y, 100 * y / (1 + y) / b))
# Källans egen direkta mätning med dagens övervärdering: värdering -> väntad avkastning -> BNP-tillväxt (tabell B-2, spalt 4 och 1)
x_nu = D.dos.iloc[-1] / (100 * V["2026-04-01"])
print("dagens övervärdering %.1f log-procent => väntad avkastning %.1f log-procent lägre än normalt" % (100 * x_nu, 100 * b * x_nu))
for namn, k, kse2 in (("ett år", -0.066, 0.055), ("två år", 0.066, 0.036)):
    print("direkt mätning, %s: BNP-tillväxten %+.2f pp (medelfel %.2f, led 1 taget som givet)" % (namn, -100 * b * x_nu * k, 100 * b * x_nu * kse2))

print("\n=== GFIN ===")
lam, lse = 0.93, 0.02      # Tevlin & Whelan, FEDS 2000-11, tabell 1 s. 27 (kvartalsdata 1950-1997)
tw = [1 - (lam + k * lse) ** 4 for k in (Z, 0, -Z)]
print("Tevlin-Whelan: %.3f av gapet stängs på fyra kvartal (10-90: %.3f-%.3f)" % (tw[1], tw[0], tw[2]))
print("Caballero-Engel-Haltiwanger: 0.07-0.12 per år, mitten %.3f" % ((0.07 + 0.12) / 2))
# Desai & Goolsbee tabell 1: -0,084 (0,0693) i investeringar 2000-02 per log-enhet tillväxt 1994-99
dep = 0.13                 # eget antagande om årlig avskrivning på maskiner
over = sum(0.2 * (i + 1) * (1 - dep) ** (4 - i) for i in range(5))
print("Desai-Goolsbee: överhäng %.2f årsinvesteringar per log-enhet; svar per år %.3f (övre 10 procent %.3f)" % (over, 0.084 / 2 / over, (0.084 + Z * 0.0693) / 2 / over))
# Fed-modellen: investeringsekvationen EBFI (model.xml), gapet mellan faktisk och önskad investering


def frbus(k):
    g, d1, d2, s = 1.0, 0.0, 0.0, 0.0
    for _ in range(4):
        dx = (1 - 0.38351) * (-k * g + 0.52226 * d1 + 0.30222 * d2)
        s += dx; g += dx; d2, d1 = d1, dx
    return -s


kse = 0.0735815 / 2.592163
print("Fed-modellen: investeringar över önskad nivå minskar %.3f på fyra kvartal (%.3f-%.3f)" % (frbus(0.0735815), frbus(0.0735815 - Z * kse), frbus(0.0735815 + Z * kse)))
r = h.iloc[-1]
print("Feds egna serier %s: investeringar %.1f procent över önskad nivå = %.2f procent av BNP" % (h.index[-1], 100 * (r.EBFI / r.QEBFI - 1), 100 * np.log(r.EBFI / r.QEBFI) * r.EBFIN / r.XGDPN))
