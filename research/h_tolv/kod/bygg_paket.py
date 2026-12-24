"""H-TOLV-1, paketbygge v1 (CLAUDE-CODE, fenomensessionen). Samlar allt som låses i en mapp och skriver LAST.sha256. Räknar inget. python3 -I bygg_paket.py <katalog tolv> <ny paketmapp> [--torr <frö>]
--torr: samma paket men med påhittade effektstorlekar och slumpade provserier, för att pröva själva körskriptet utan att se något utfall."""
import sys, os, json, shutil, subprocess, hashlib
import numpy as np, pandas as pd
T, P = sys.argv[1:3]; torr = '--torr' in sys.argv; K = f'{T}/kod'; assert not os.path.exists(P), 'mappen finns redan'
for m in ('kod', 'in', 'prov', 'tak', 'bas', 'kallor', 'granskning'): os.makedirs(f'{P}/{m}')
py = lambda *a: subprocess.run([sys.executable, '-I', '-W', 'ignore', *a], check=True, capture_output=True, text=True).stdout
py(f'{K}/gor_axlar.py', f'{P}/axlar.json')
if torr: py(f'{K}/torrkorning.py', f'{P}/axlar.json', f'{P}/axlar.json', '/dev/null', sys.argv[-1])
open(f'{P}/foga.txt', 'w').write(py(f'{K}/foga_v1.py', f'{P}/axlar.json', T, f'{P}/in', f'{P}/prov'))
if torr:
    r = np.random.default_rng(int(sys.argv[-1]))
    for f in os.listdir(f'{P}/prov'):
        if f != 'fenomen.csv': d = pd.read_csv(f'{P}/prov/{f}'); d['varde'] = r.standard_normal(len(d)).round(4); d.to_csv(f'{P}/prov/{f}', index=False)
open(f'{P}/tak.txt', 'w').write(py(f'{K}/gor_tak.py', T, f'{P}/in/doser_nya.csv', f'{P}/in/nya_axlar.csv', f'{P}/tak/tak.csv', f'{P}/tak/doser_tak.csv'))
for f in ('doser.csv', 'styrkor.csv'): shutil.copy(f'{T}/in15/{f}', f'{P}/in/')
shutil.copy(f'{T}/ref14/valjare_dag_id.csv.gz', f'{P}/bas/')
for f in ('facit_guardian.csv', 'bnp.csv', 'larm.csv'): shutil.copy(f'{T}/../hv1/h_valjare1/jin/{f}', f'{P}/bas/')
shutil.copy(f'{T}/../metod/jamfor_v1.py', f'{P}/kod/')
for f in sorted(os.listdir(K)):
    if f.endswith(('.py', '.sh')) and f not in ('skriv_forreg.py', 'skriv_resultat.py', 'publik.sh'): shutil.copy(f'{K}/{f}', f'{P}/kod/')
for f in ('BESLUTSREGLER.md', 'KONTRAKT.md', 'GRANSKNINGSKONTRAKT.md', 'OMRAKNING.md'): shutil.copy(f'{T}/{f}', P)
if os.path.exists(f'{T}/omrakning/omrakning.py'): os.makedirs(f'{P}/omrakning'); shutil.copy(f'{T}/omrakning/omrakning.py', f'{P}/omrakning/')
for m in ('J_M', 'H_P', 'G_GFIN', 'N_P2', 'P3_P8', 'P5_P7'):
    os.makedirs(f'{P}/kallor/{m}')
    for f in sorted(os.listdir(f'{T}/{m}')):
        if os.path.isfile(f'{T}/{m}/{f}') and f.endswith(('.md', '.json', '.csv', '.py', '.sh')) and os.path.getsize(f'{T}/{m}/{f}') < 2_000_000: shutil.copy(f'{T}/{m}/{f}', f'{P}/kallor/{m}/')
for a, b in (('J_M/M_v2/RAW_M_v2.csv', 'kallor/J_M'), ('P5_P7/kontroll_v2/egen_P7.py', 'granskning'), ('P5_P7/kontroll_v2/jamforelse_P7.csv', 'granskning'), ('granskning/C/forslag/dos_P7_forslag.csv', 'granskning')):
    if os.path.exists(f'{T}/{a}'): shutil.copy(f'{T}/{a}', f'{P}/{b}/')
for g in 'ABC':
    for f in sorted(os.listdir(f'{T}/granskning/{g}')):
        if f.startswith('granskning_') and f.endswith('.md'): shutil.copy(f'{T}/granskning/{g}/{f}', f'{P}/granskning/{g}_{f}')
L = sorted(os.path.relpath(os.path.join(a, f), P) for a, _, fs in os.walk(P) for f in fs)
open(f'{P}/LAST.sha256', 'w').write(''.join(f"{hashlib.sha256(open(f'{P}/{f}', 'rb').read()).hexdigest()}  {f}\n" for f in L)); print(len(L), 'filer', hashlib.sha256(open(f'{P}/LAST.sha256', 'rb').read()).hexdigest(), 'LAST.sha256')
