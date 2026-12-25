"""H-TOLV-1, underlag till tak_v1.py (CLAUDE-CODE, fenomensessionen). Skriver tak.csv och en dosfil med exakt de doser som taket gäller.
Gränserna är de största tal, åt båda håll, som källorna eller granskarna nämner per enhet dos. De ger ingen rang. Ett tillstånd som har fått ett eget tal i nya_axlar.csv får inget tak. python3 -I gor_tak.py <katalog tolv> <doser_nya.csv> <nya_axlar.csv> <ut tak.csv> <ut doser_tak.csv>"""
import sys
import pandas as pd
kat, fd, fa, ut, utd = sys.argv[1:6]
K = ('axel', 'state_id', 'lag', 'hog', 'alder', 'kalla')
T = [
 ('VARD', 'G', -.0022, .0013, 45, 'granskare A: källans egen mätning av hela kedjan, 10-90 procent'),
 ('G', 'G-FIN', -1.5, -1., 184, 'v1.4:s kandidat och dos, 10-90 procent'),
 ('PSTOP', 'P', -.008, 0., 4, 'källagenten: Feds skattning av alla störningar efter 11 september 2001, per stängd dag'),
 ('P2N', 'P+2', -.08, 0., 430, 'källagentens övre gräns. Granskare B: det stöds inte på fyra kvartal; rimliga val ger 0 till 0,34 för hela fallet 2025'),
 ('P5S', 'P+5', -.2, .3, 184, 'granskare C: skuldtjänst och nya lån tillsammans. Dosen är låg skuldtjänst, inte v1.4:s dos'),
 ('P8', 'P+8', -.34, .76, 75, 'källans två metoder: fria regressionens undre gräns och modellens övre'),
 ('M', 'M', -1.3, .5, 45, 'källagenten: Lown, Morgan och Rohatgi 2000, tabell 3, omräknat till fyra kvartal; perioderna ger motsatt tecken'),
]
A = pd.read_csv(fa); T = pd.DataFrame(T, columns=K); T = T[~T.state_id.isin(A[A['median'].notna() & (A.villkorad != 1)].state_id)]; X = pd.read_csv(fd); kol = ['axel', 'fran', 'dos', 'period_slut', 'klocka']
g = pd.read_csv(f'{kat}/in15/doser.csv'); s = pd.read_csv(f'{kat}/P5_P7/dos_P5.csv'); s['axel'] = 'P5S'
X = pd.concat([X[X.axel.isin(T.axel)][kol], g[g.axel == 'G'][kol], s[kol]], ignore_index=True); assert set(X.axel) == set(T.axel), set(T.axel) ^ set(X.axel)
T.to_csv(ut, index=False); X.to_csv(utd, index=False); print(T.drop(columns='kalla').to_string(index=False)); print(X.groupby('axel').agg(rader=('dos', 'size'), sista=('fran', 'last'), dos=('dos', 'last')).to_string())
