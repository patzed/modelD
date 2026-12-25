"""Bygger dos_P7.csv (axlarna P7 och P7N) och prov_P7.csv ur raw/. Körs: python3 -I bygg_P7.py
FRÅGA: hur fort växer antalet människor som kan arbeta, jämfört med de senaste tio åren?
MÅTT: arbetsviktad befolkning. Fem åldersgrupper (16-19, 20-24, 25-54, 55-64, 65+) vägs med hur stor del av gruppen som arbetade året innan. Tillväxten på tolv månader är alltså den ökning av sysselsättningen
som fler människor ensamma skulle ge om varje åldersgrupp arbetade lika mycket som förut. Ett vanligt antal 16-64-åringar vore missvisande: den som fyller 16 eller 65 byter sida i statistiken utan att arbetsinsatsen ändras lika mycket.
DOS: tillväxten minus dess eget snitt för de senaste 120 månaderna, i procentenheter. P7 = delen över noll, P7N = delen under noll med omvänt tecken.
NIVÅHOPPEN I JANUARI: BLS byter befolkningsskattning varje januari och räknar inte om äldre månader. Hoppen är inte verklig tillväxt. Därför används Federal Reserves harmoniserade serie (HPLFS), där alla månader
1948-2025 står på samma befolkningsskattning (Census årgång 2025). För 2026 används BLS egna månader, som bygger på samma årgång 2025 (infördes i januari 2026). Skarven december 2025/januari 2026 ligger alltså på samma bas.
Oktober 2025 mättes aldrig (nedstängningen). Den månaden får ingen rad. Som jämförelsebas för oktober 2026 används medlet av september och november 2025."""
import json, pathlib
import numpy as np, pandas as pd

HAR = pathlib.Path(__file__).resolve().parent; RAW = HAR / 'raw'
FONSTER, MINST = 120, 90
GRUPP = ['19', '23', '53', '64', '65']      # HPLFS beteckningar: 16-19, 20-24, 25-54, 55-64, 65 år och äldre
P = lambda s: pd.Period(s, 'M')
# Verkliga publiceringsdagar för Employment Situation, avlästa ur FRED:s utgivningskalender (raw/kal/fred_kal_rid50_2025.html och _2026.html).
UTGIVEN = {'2024-12': '2025-01-10', '2025-01': '2025-02-07', '2025-02': '2025-03-07', '2025-03': '2025-04-04', '2025-04': '2025-05-02', '2025-05': '2025-06-06', '2025-06': '2025-07-03', '2025-07': '2025-08-01', '2025-08': '2025-09-05',
           '2025-09': '2025-11-20', '2025-11': '2025-12-16', '2025-12': '2026-01-09', '2026-01': '2026-02-11', '2026-02': '2026-03-06', '2026-03': '2026-04-03', '2026-04': '2026-05-08', '2026-05': '2026-06-05', '2026-06': '2026-07-02',
           '2026-07': '2026-08-07', '2026-08': '2026-09-04', '2026-09': '2026-10-02', '2026-10': '2026-11-06', '2026-11': '2026-12-04'}
# Före 2025: den 12:e i månaden efter mätmånaden. Stickprov på 29 utgåvor hos FRASER 1969-2024: alla kom senast den 12:e utom under nedstängningarna 1996 och 2013, som har sina verkliga dagar här. (FRASER anger 2000-01-19 för december 1999, men dokumentet självt säger 7 januari.)
UNDANTAG = {'1995-12': '1996-01-19', '2013-09': '2013-10-22'}
DAG = 12


def fred(s):
    d = pd.read_csv(RAW / f'fredkat/{s}.csv'); return pd.Series(pd.to_numeric(d.iloc[:, 1], errors='coerce').values, pd.PeriodIndex(pd.to_datetime(d.iloc[:, 0]), freq='M'))


def underlag():
    """Befolkning N och sysselsatta E per åldersgrupp, tusental. E behövs bara till och med 2025, eftersom vikterna gäller året innan."""
    h = pd.read_csv(RAW / 'hplfs_time_series.csv', usecols=['year', 'month'] + [v + g for v in ('pn', 'en') for g in GRUPP]); h.index = pd.PeriodIndex([f'{a}-{b:02d}' for a, b in zip(h.year, h.month)], freq='M'); h = h.sort_index()
    N, E = (h[[v + g for g in GRUPP]].set_axis(GRUPP, axis=1) for v in ('pn', 'en')); assert str(N.index[0]) == '1948-01' and str(N.index[-1]) == '2025-12' and [str(m) for m in N.index[N.isna().any(axis=1)]] == ['2025-10']
    aldre = sum(fred(s) for s in ('LNU05075379', 'LNU05075600', 'LNU01075379', 'LNU01075600'))     # 65 år och äldre: utanför och i arbetskraften, utan och med funktionsnedsättning
    b = pd.DataFrame({'19': fred('LNU00000012'), '23': fred('LNU00000036'), '53': fred('LNU00000060'), '64': fred('LNU00024230') - aldre, '65': aldre}).loc['2026-01':].dropna(); return pd.concat([N, b]), E


def avvikelse(N, E):
    grad = (E.rolling(12, min_periods=11).sum() / N.loc[:E.index[-1]].rolling(12, min_periods=11).sum()).reindex(N.index)      # andel som arbetade, tolv månader till och med basmånaden
    bas = N.copy(); bas.loc[P('2025-10')] = (N.loc[P('2025-09')] + N.loc[P('2025-11')]) / 2
    q, b = grad.shift(12), bas.shift(12); g = 100 * ((q * N).sum(axis=1, min_count=5) / (q * b).sum(axis=1, min_count=5) - 1); return g, g.rolling(FONSTER, min_periods=MINST).mean()


def fran(m):
    s = str(m)
    if s in UTGIVEN or s in UNDANTAG: return UTGIVEN.get(s) or UNDANTAG[s]
    assert m < P('2024-12'), f'publiceringsdag saknas för {s}'; return f'{m + 1}-{DAG:02d}'


def main():
    N, E = underlag(); assert N.index.is_monotonic_increasing and N.index.is_unique and len(N) == len(pd.period_range(N.index[0], N.index[-1], freq='M')); g, s = avvikelse(N, E); a = (g - s).dropna(); R = []
    for m, v in a.items():
        for axel, x in (('P7', max(v, 0.)), ('P7N', max(-v, 0.))): R.append((axel, fran(m), round(float(x), 4), m.end_time.date().isoformat(), 'rekonstruerad'))
    U = pd.DataFrame(R, columns=['axel', 'fran', 'dos', 'period_slut', 'klocka']).sort_values(['axel', 'fran'], kind='stable').reset_index(drop=True)
    for _, d in U.groupby('axel'): assert d.fran.is_monotonic_increasing and d.fran.is_unique and (d.dos >= 0).all() and (d.fran > d.period_slut).all()
    v = U.pivot(index='fran', columns='axel', values='dos'); assert not ((v.P7 > 0) & (v.P7N > 0)).any(); U.to_csv(HAR / 'dos_P7.csv', index=False)
    w = json.loads((RAW / 'wb_SP.POP.1564.TO_USA.json').read_text('utf8'))[1]; w = pd.Series({int(x['date']): x['value'] for x in w if x['value'] is not None}, dtype=float).sort_index(); assert (np.diff(w.index) == 1).all(); wg = 100 * (w / w.shift(1) - 1); wa = (wg - wg.rolling(10).mean()).dropna()
    pd.DataFrame(dict(datum=[f'{y}-07-01' for y in wa.index], varde=wa.round(4).values)).to_csv(HAR / 'prov_P7.csv', index=False)
    for axel, d in U.groupby('axel'):
        d = d[d.fran >= '1969-12-01']; i = d.dos.idxmax(); print(f'{axel} från 1970: {len(d)} rader, {d.fran.iloc[0]} till {d.fran.iloc[-1]}, median {d.dos.median():.4f}, median av aktiva {d.dos[d.dos > 0].median():.4f}, andel över noll {(d.dos > 0).mean():.3f}, max {d.dos[i]:.4f} (publicerad {d.fran[i]}, månad till {d.period_slut[i]}), senaste {d.dos.iloc[-1]:.4f} ({d.fran.iloc[-1]})')
    print(f'hela filen: {len(U)} rader, första {U.fran.min()}; senaste tillväxt {g.iloc[-1]:.4f} procent mot normalt {s.iloc[-1]:.4f}; prov_P7 {len(wa)} år {wa.index[0]}-{wa.index[-1]}')


if __name__ == '__main__': main()
