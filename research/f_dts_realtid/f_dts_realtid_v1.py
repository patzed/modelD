"""F_DTS realtid v1 (förregistrerad 2026-12-23, se FORREG_F_DTS_REALTID_1.md). Forskning, inte produktion.
State per kalendermånad m, känt först när månaden är komplett i DTS:
  M(m) = log(tullinsättningar månad m-2..m) - log(samma tre månader ett år tidigare)
  HIGH om expanderande percentil av M (historik i samma regim, minst 60 mån) >= 0,90 OCH M >= log(1,15); annars NORMAL.
  UNKNOWN om något av de sex månaderna saknas, är ofullständigt (summa av dagar avviker > 5 MUSD från sista MTD),
  har okänt kategorinamn, eller korsar kategoribytet 2025-11-10. Statet hålls som trappsteg från kand_fran till nästa månads kand_fran.
  Känslighetskolumn K_state_ny_niva (ingen dom): HIGH kräver dessutom ny högsta 3-månaderssumma i regimen (mot baseffekter som 2021).
Regim A: t.o.m. 2025-10 (de två första kategorinamnen, kontrollerat kontinuerliga). November 2025 är blandmånad och utesluts.
Regim B: från 2025-12 ("DHS - Customs Duties, Taxes, and Fees", bredare innehåll). Percentilen i regim B jämförs mot
regim A:s historik av M (tillväxttal, inte nivåer) plus regim B:s egna värden.
Känt-datum: första DTS-postdatum i månad m+1 plus en kalenderdag (sista posten i m publiceras nästa arbetsdag).
python3 -I f_dts_realtid_v1.py <dts_customs_daily.csv> <ut.csv>"""
import sys, bisect, math
import pandas as pd

d = pd.read_csv(sys.argv[1], parse_dates=["record_date"]).sort_values("record_date")
d["m"] = d["record_date"].dt.to_period("M")
REGIM = {"Customs and Certain Excise Taxes": "A", "DHS - Customs and Certain Excise Taxes": "A", "DHS - Customs Duties, Taxes, and Fees": "B"}
d["r"] = d["transaction_catg"].map(REGIM).fillna("X")         # okänt kategorinamn = X (UNKNOWN)
reg = d.groupby("m")["r"].agg(lambda s: s.iloc[0] if s.nunique() == 1 else "X")
summa = d.groupby("m")["today_musd"].sum().astype(float)
sista_mtd = d.groupby("m")["mtd_musd"].last().astype(float)
mtd_ok = (summa - sista_mtd).abs() <= 5                       # månaden saknar inga dagar (summa av dagar = sista MTD)
sista = d["record_date"].max()
# komplett månad: det finns en post i en senare månad (månadens sista arbetsdag är då publicerad)
komplett = pd.Series({m: d["record_date"].dt.to_period("M").gt(m).any() for m in summa.index})
forsta_nasta = {m: d.loc[d["m"] > m, "record_date"].min() for m in summa.index}

out = []; hist = []; maxniva = {}
for m in summa.index:
    fon = [m - 2, m - 1, m]; bas = [p - 12 for p in fon]; alla = fon + bas
    ok = all(p in summa.index and komplett.get(p, False) and bool(mtd_ok[p]) for p in alla)
    regimer = {reg.get(p, "X") for p in alla}
    känd = forsta_nasta[m] + pd.Timedelta(days=1) if pd.notna(forsta_nasta[m]) else pd.NaT
    if not ok or len(regimer) != 1 or "X" in regimer:
        out.append(dict(manad=str(m), M="", percentil="", state="UNKNOWN", kand_fran=känd.date() if pd.notna(känd) else "", regim="".join(sorted(regimer))))
        continue
    s1, s0 = sum(summa[p] for p in fon), sum(summa[p] for p in bas)
    if s1 <= 0 or s0 <= 0:
        out.append(dict(manad=str(m), M="", percentil="", state="UNKNOWN", kand_fran=känd.date(), regim=regimer.pop())); continue
    r_ = regimer.pop(); M = math.log(s1 / s0); bisect.insort(hist, M)
    ny_niva = s1 > maxniva.get(r_, -1); maxniva[r_] = max(maxniva.get(r_, -1), s1)
    pct = bisect.bisect_right(hist, M) / len(hist) if len(hist) >= 60 else float("nan")
    st = "UNKNOWN" if math.isnan(pct) else ("HIGH" if pct >= 0.90 and M >= math.log(1.15) else "NORMAL")
    rad = dict(manad=str(m), M=round(M, 4), percentil="" if math.isnan(pct) else round(pct, 3), state=st, kand_fran=känd.date(), regim=r_,
               K_state_ny_niva=("HIGH" if st == "HIGH" and ny_niva else st))   # känslighet: HIGH kräver också ny högsta 3-mån-summa i regimen
    if st == "UNKNOWN": rad["M"] = ""; rad["percentil"] = ""
    out.append(rad)
pd.DataFrame(out).to_csv(sys.argv[2], index=False)
print(pd.DataFrame(out).tail(6).to_string(index=False))
