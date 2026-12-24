"""H-TOLV-1, dosrättelser v1 (CLAUDE-CODE, fenomensessionen). Läser källagenternas dosfiler och gör de rättelser som granskarna krävde, en i taget och med kontroll av att raden såg ut som väntat.
Bankdagsregeln är samma som i väljaren v1.4: ett tal med antagen publiceringsdag får inte bli känt på en helg eller federal helgdag, utan nästa bankdag. Rader med verklig dag är orörda.
Källfilerna rörs inte. python3 -I ratta_doser_v1.py <katalog med källagenternas mappar> <utkatalog>"""
import sys, hashlib
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar
HELG = set(USFederalHolidayCalendar().holidays('1900-01-01', '2028-12-31'))

kat, ut = sys.argv[1:3]


def las(p): return pd.read_csv(f'{kat}/{p}', dtype=str, keep_default_na=False)


def bankdag(d, alla=False):
    """Flyttar antagna publiceringsdagar till nästa federala bankdag. Kalenderns första rad utan värde (1970-01-01) är ingen publicering och ligger kvar."""
    d = d.copy(); t = pd.to_datetime(d.fran); m = ((d.klocka != 'som_publicerad') | alla) & (d.fran != '1970-01-01')
    while True:
        h = m & ((t.dt.dayofweek > 4) | t.isin(HELG))
        if not h.any(): break
        t = t + pd.to_timedelta(h.astype(int), unit='D')
    n = int((t != pd.to_datetime(d.fran)).sum()); assert ((t - pd.to_datetime(d.fran)).dt.days <= 4).all(); d['fran'] = t.dt.strftime('%Y-%m-%d'); return d, n


def skriv(d, namn, text):
    d = d.sort_values('fran', kind='stable'); assert not d.fran.duplicated().any(); p = f'{ut}/{namn}'; d.to_csv(p, index=False); print(hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16], namn, len(d), 'rader:', text)


# J, granskare A: BEA gav ut personinkomsten för september 2025 först 5 december och för oktober 2025 först 22 januari 2026 (nedstängningen). Kvoten räknas därför om de dagarna med den inkomst som faktiskt var känd.
d = las('J_M/dos_J.csv'); r = pd.read_csv(f'{kat}/granskning/A/kopia/J_ratt/dos_J.csv', dtype=str, keep_default_na=False)
a = set(map(tuple, d.values)); b = set(map(tuple, r.values)); assert a - b == {('J', '2025-12-01', '0.000429', '2025-11-30', 'publicerad'), ('J', '2026-01-01', '0.000429', '2025-12-31', 'publicerad')} and b - a == {('J', '2025-12-06', '0.000429', '2025-12-05', 'publicerad'), ('J', '2026-01-23', '0.000268', '2026-01-22', 'publicerad')}
skriv(r, 'dos_J.csv', 'två publiceringsdagar hösten 2025 rättade')

# VARD, granskare A: Feds Z.1 för tredje kvartalet 2003 kom 15 januari 2004, inte 14 december 2003
d = las('G_GFIN/dos_VARD.csv'); m = d.fran == '2004-01-01'; assert m.sum() == 1 and d.loc[m, 'dos'].iloc[0] == '54.9747'; d.loc[m, 'dos'] = '54.1321'; d = d[d.axel == 'VARD']
r = pd.read_csv(f'{kat}/granskning/A/kopia/G_ratt/dos_VARD.csv', dtype=str, keep_default_na=False); assert (d.values == r.values).all()
skriv(d, 'dos_VARD.csv', 'ett värde 2004-01-01 rättat från 54,97 till 54,13')

# P3, granskare C: BLS gav ut tredje kvartalets produktivitet 8 januari 2026 och den reviderade 29 januari 2026 (nedstängningen). Samma regel som övriga rader, andra utgåvan, plus en vecka.
d = las('P3_P8/dos_P3.csv'); m = d.fran == '2025-12-11'; assert m.sum() == 1 and d.loc[m, 'period_slut'].iloc[0] == '2025-09-30' and d.loc[m, 'dos'].iloc[0] == '0.0'; d.loc[m, 'fran'] = '2026-02-05'; d, n = bankdag(d[d.axel == 'P3'])
skriv(d, 'dos_P3.csv', f'raden för tredje kvartalet 2025 flyttad från 2025-12-11 till 2026-02-05, {n} rader flyttade till nästa bankdag')

# P5, granskare C: den nya dosen (skuldtjänst) föll. Dosen i v1.4 (skuldminskning på tre år) visas oförändrad.
d = las('in15/doser.csv'); d = d[d.axel == 'P5'][['axel', 'fran', 'dos', 'period_slut', 'klocka']]; assert len(d) == 293
skriv(d, 'dos_P5.csv', 'raderna ur v1.4, oförändrade')

# P7 och P7N, granskare C: BLS egna månader till och med 1989, tomt till juni 2026, därefter källagentens rader. Här kontrolleras skarvarna; talen till och med 1989 räknas om av källagenten med egen kod.
d = las('granskning/C/forslag/dos_P7_forslag.csv'); a = las('P5_P7/dos_P7.csv'); r = []
for x in ('P7', 'P7N'):
    b, g = d[d.axel == x].reset_index(drop=True), a[a.axel == x]; tomma = b.dos == ''; assert len(b) == 683 and tomma.sum() == 436 and b.fran[tomma].min() == '1990-02-12' and b.fran[tomma].max() == '2026-06-05' and set(b.fran) <= set(g.fran)
    s = b[b.fran >= '2026-07-02']; k = g[g.fran >= '2026-07-02']; assert len(s) == len(k) == 6 and (s.fran.values == k.fran.values).all() and (s.period_slut.values == k.period_slut.values).all() and (s.dos.astype(float).values == k.dos.astype(float).values).all(); r += [b]
d, n = bankdag(pd.concat(r, ignore_index=True)[['axel', 'fran', 'dos', 'period_slut', 'klocka']]); assert not d.duplicated(['axel', 'fran']).any(); d.to_csv(f'{ut}/dos_P7.csv', index=False); print(hashlib.sha256(open(f'{ut}/dos_P7.csv', 'rb').read()).hexdigest()[:16], 'dos_P7.csv', len(d), 'rader: BLS egna månader till och med 1989, tomt 1990-02-12 till 2026-06-05, sedan källagentens rader;', n, 'rader flyttade till nästa bankdag')

# H: New York Fed är stängd 25 december, så också de tre senaste årens rad följer bankdagsregeln. P2, P2N och P8: bara antagna dagar flyttas.
d, n = bankdag(las('H_P/dos_H_P.csv').query("axel == 'H'"), alla=True); skriv(d, 'dos_H.csv', f'{n} rader flyttade från 25 december till nästa bankdag')
d, n = bankdag(las('P3_P8/dos_P8.csv').query("axel == 'P8'")); skriv(d, 'dos_P8.csv', f'{n} rader flyttade till nästa bankdag')
r = []
for x in ('P2', 'P2N'): r += [bankdag(las('N_P2/dos_P2.csv').query('axel == @x'))]
d = pd.concat([x for x, _ in r], ignore_index=True); d.to_csv(f'{ut}/dos_P2.csv', index=False); print(hashlib.sha256(open(f'{ut}/dos_P2.csv', 'rb').read()).hexdigest()[:16], 'dos_P2.csv', len(d), 'rader:', sum(n for _, n in r), 'rader flyttade till nästa bankdag')

# M, granskare B: bankdagsregeln. Tre dagar får då två värden; det senaste gäller. Kontrolleras mot granskarens egen fil.
d, n = bankdag(las('J_M/dos_M.csv').query("axel == 'M'")); d = d.sort_values(['fran', 'period_slut'], kind='stable').drop_duplicates('fran', keep='last'); g = las('granskning/B/M/forslag/dos_M_bankdag.csv')
assert len(d) == len(g) and (d.fran.values == g.fran.values).all() and (d.period_slut.values == g.period_slut.values).all() and (pd.to_numeric(d.dos).values == pd.to_numeric(g.dos).values).all(); skriv(d, 'dos_M.csv', f'{n} rader flyttade till nästa bankdag')
