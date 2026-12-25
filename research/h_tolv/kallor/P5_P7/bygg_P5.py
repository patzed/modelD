"""Bygger dos_P5.csv och prov_P5.csv ur raw/. Körs: python3 -I bygg_P5.py
Dos P5 = hur många procentenheter av disponibel inkomst hushållens skuldtjänstkvot (ränta + amortering) ligger UNDER sitt eget snitt för de senaste 40 kvartalen.
Kvoten mäts som medel av de fyra senaste kvartalen, eftersom effektstudien (BIS WP 1098) mäter skuldtjänst per helår.
Två serier som aldrig skarvas: Feds arkiverade serie 1980:1-2024:1 och den nya, kreditupplysningsbaserade serien från 2024:2. Varje serie jämförs bara med sitt eget snitt.
Snittet använder bara kvartal till och med det egna (minst 30 kvartal = 90 månader). Inget läggs in före första möjliga kvartal: då är dosen okänd, inte noll."""
import re, html, pathlib
import numpy as np, pandas as pd

HAR = pathlib.Path(__file__).resolve().parent; RAW = HAR / 'raw'
FONSTER, MINST, AR = 40, 30, 4
# Verkliga publiceringsdagar, avlästa ur FRED:s utgivningskalender (raw/kal/fred_kal_rid89_2025.html och _2026.html).
UTGIVEN = {'2024Q4': '2025-03-21', '2025Q1': '2025-06-26', '2025Q2': '2025-09-19', '2025Q3': '2026-01-13', '2025Q4': '2026-03-20', '2026Q1': '2026-06-22', '2026Q2': '2026-09-22', '2026Q3': '2026-12-16'}
FORDROJNING = 90          # dagar efter kvartalets slut före 2024Q4. De kända dagarna 2025-2026 ger 77-87 dagar utom efter nedstängningen hösten 2025 (105).
FORSTA_PA_WEBBEN = pd.Timestamp('2000-03-01')   # dagens metod publicerades först omkring årsskiftet 1999/2000 (FEDS 2000-12, s. 19-20). Tidigare rader är rekonstruerade.


def gamla():
    """Arkivsidans tabell: kvartal, FOR, DSR totalt, bolån, konsumtionslån. Läses cell för cell, eftersom första raden saknar egen radtagg."""
    t = (RAW / 'dsr/housedebt_default.htm').read_text('utf8', 'replace'); U = {}
    c = [html.unescape(re.sub(r'<[^>]+>', '', x)).replace('\xa0', ' ').strip() for x in re.findall(r'(?is)<td[^>]*>(.*?)</td>', t)]
    for i, x in enumerate(c):
        m = re.fullmatch(r'(\d{4}):(\d)', x)
        if m: U[pd.Period(f'{m[1]}Q{m[2]}', 'Q')] = float(c[i + 2])
    return pd.Series(U).sort_index()


def nya():
    d = pd.read_csv(RAW / 'fred_TDSP.csv'); return pd.Series(pd.to_numeric(d.TDSP, errors='coerce').values, pd.PeriodIndex(pd.to_datetime(d.observation_date), freq='Q')).dropna()


def under_snitt(s):
    s = s.reindex(pd.period_range(s.index.min(), s.index.max(), freq='Q')); assert s.notna().all(), 'lucka i serien'
    return (s.rolling(FONSTER, min_periods=MINST).mean() - s.rolling(AR).mean()).clip(lower=0)


def main():
    g, n = gamla(), nya(); assert len(g) == 177 and str(g.index[-1]) == '2024Q1' and str(n.index[0]) == '2005Q1', (len(g), g.index[-1], n.index[0])
    d = pd.concat([under_snitt(g), under_snitt(n).loc['2024Q2':]]).dropna(); R = []
    for q, v in d.items():
        slut = q.end_time.normalize(); fran = pd.Timestamp(UTGIVEN[str(q)]) if str(q) in UTGIVEN else slut + pd.Timedelta(days=FORDROJNING); assert str(q) in UTGIVEN or q <= pd.Period('2024Q3', 'Q'), f'publiceringsdag saknas för {q}'
        R.append(('P5', fran.date().isoformat(), round(float(v), 4), slut.date().isoformat(), 'publicerad' if fran >= FORSTA_PA_WEBBEN else 'rekonstruerad'))
    U = pd.DataFrame(R, columns=['axel', 'fran', 'dos', 'period_slut', 'klocka']); assert U.fran.is_monotonic_increasing and U.fran.is_unique and (U.dos >= 0).all() and (U.fran > U.period_slut).all()
    U.to_csv(HAR / 'dos_P5.csv', index=False)
    p = pd.read_csv(RAW / 'fred_DRCLACBS.csv'); p['varde'] = pd.to_numeric(p.DRCLACBS, errors='coerce'); p['datum'] = [pd.Period(x, 'Q').end_time.date().isoformat() for x in p.observation_date]; p.dropna(subset=['varde'])[['datum', 'varde']].to_csv(HAR / 'prov_P5.csv', index=False)
    x = U.assign(ar=U.fran.str[:4]); i = U.dos.idxmax(); print(f'P5: {len(U)} rader, {U.fran.iloc[0]} till {U.fran.iloc[-1]}, median {U.dos.median():.4f}, median av aktiva {U.dos[U.dos > 0].median():.4f}, andel över noll {(U.dos > 0).mean():.3f}, max {U.dos[i]:.4f} (publicerad {U.fran[i]}, kvartal till {U.period_slut[i]}), senaste {U.dos.iloc[-1]:.4f} ({U.fran.iloc[-1]}), rekonstruerade {(U.klocka == "rekonstruerad").sum()}')


if __name__ == '__main__': main()
