# Bygger dos_N.csv (tillståndet N, Bedrägeri) ur raw/. Körs: python3 -I bygg_N.py
#
# Dos  = antal bolag vars SEC-bekräftade felredovisning avslöjades under året, UTÖVER det normala antalet.
# Avslöjandeår = sista felredovisade räkenskapsåret + 1 (kontrolleras i kontroll_N.py).
# Normalt = snittet av de föregående upp till tio åren (minst tre). Bara tidigare år används.
# Noll = uppmätt: antalet ligger inte över vad slumpen ger kring det normala (ensidig 95-procentsgräns för antalshändelser).
# En enda källa och en enda insamlingsmetod för hela perioden, så ingen skarv. Före 1986 års och efter 2011 års värde: inte mätt (NaN), inte noll.
import os
import numpy as np
import pandas as pd

BAS = os.path.dirname(os.path.abspath(__file__))
FORSTA = 1983   # SEC:s numrerade redovisningsmål börjar i maj 1982, så avslöjandeåret 1983 är det första som täcks helt
SISTA = 2011    # databasen är komplett till 2016-09-30, därefter är fallen handplockade och ungefär hälften så täta (jarfraud_README.md punkt 2).
               # 95 % av målen kommer inom 5,6 år från avslöjandeårets början, alltså är 2011 sista kompletta året (kontroll_N.py)
MINST, FONSTER, Z = 3, 10, 1.645

r = pd.read_csv(os.path.join(BAS, 'raw', 'github', 'jarfraud_AAER_firm_year.csv'))
r.columns = [c.strip() for c in r.columns]
fall = r.groupby(['CIK', 'P_AAER'])['YEARA'].max().reset_index()
fall['avslojat'] = fall['YEARA'] + 1
antal = fall.groupby('avslojat')['CIK'].nunique().reindex(range(FORSTA, SISTA + 1), fill_value=0)

rader = []
for ar in range(FORSTA + MINST, SISTA + 1):
    tidigare = antal.loc[max(FORSTA, ar - FONSTER):ar - 1]
    normalt, n = tidigare.mean(), len(tidigare)
    grans = normalt + Z * np.sqrt(normalt * (1 + 1 / n))
    dos = antal[ar] - normalt if antal[ar] > grans else 0.0
    rader.append(dict(axel='N', fran=f'{ar + 1}-01-01', dos=round(float(dos), 2), period_slut=f'{ar}-12-31', klocka='rekonstruerad',
                      _antal=int(antal[ar]), _normalt=round(float(normalt), 2), _grans=round(float(grans), 2)))
d = pd.DataFrame(rader)
slut = pd.DataFrame([dict(axel='N', fran=f'{SISTA + 2}-01-01', dos=np.nan, period_slut=f'{SISTA + 1}-12-31', klocka='rekonstruerad')])  # här tar mätningen slut
ut = pd.concat([d, slut], ignore_index=True)
ut[['axel', 'fran', 'dos', 'period_slut', 'klocka']].to_csv(os.path.join(BAS, 'dos_N.csv'), index=False)
print(d[['period_slut', '_antal', '_normalt', '_grans', 'dos']].to_string(index=False))
