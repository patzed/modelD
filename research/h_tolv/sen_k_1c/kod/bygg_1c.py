"""H-TOLV-1c, paketbygge (CLAUDE-CODE, fenomensessionen). Räknar inget. python3 -I bygg_1c.py <1c-mappen> <H-TOLV-1:s låsta paket> <v1.5-serien> <V063-panelen> <1b-serien> <ny paketmapp> [--torr <frö>]
--torr: samma paket men med påhittade doser för H och J, för att pröva hela kedjan utan att se något utfall."""
import sys, os, shutil, hashlib, subprocess
W, G, S15, S63, S1B, P = sys.argv[1:7]; sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest(); assert not os.path.exists(P), 'mappen finns redan'
subprocess.run(['sha256sum', '-c', '--quiet', 'LAST.sha256'], cwd=G, check=True)
VANTAT = {S15: '5f09749e33f881088c4ea4e3ca94fbc49ddee97168dacd0039d33e7fd43fa778', S1B: '4708bef855745ad52f35890b9cc00788eade54830227161a22f604f2e0b9e1f0', S63: 'e0b04902c8a4e674a4f555f8f5c1f04ebd7a0398815a9a547937f2c421237d5e', f'{W}/in/doser.csv': '3b19a2da79f09bdee147b43f1edbe8441f069af4b1889413e40a7f4801bfba5f', f'{W}/in/styrkor.csv': 'f41e33d0c411fe8f07853f13dbfb92486a566b501821727f19fea3d4de1af4e8', f'{W}/in/doser_nya.csv': '646fbd98249db8969cad0dca486784b9180f6314fe980c89a15008dd4a4befd4'}
for f, h in VANTAT.items(): assert sha(f) == h, f
for m in ('kod', 'in', 'bas'): os.makedirs(f'{P}/{m}')
for f in ('patcha_1c.py', 'valjare_tolv_1c.py', 'jamfor_v063.py', 'omrakning_1c.py', 'kor_1c.py', 'bygg_1c.py'): shutil.copy(f'{W}/kod/{f}', f'{P}/kod/')
for f in ('prova_tolv_v1.py', 'efterkoll_v1.py', 'jamfor_v1.py'): shutil.copy(f'{G}/kod/{f}', f'{P}/kod/')
for f in ('doser.csv', 'styrkor.csv', 'doser_nya.csv', 'nya_axlar.csv', 'domar.json'): shutil.copy(f'{W}/in/{f}', f'{P}/in/')
for f in ('bnp.csv', 'facit_guardian.csv', 'larm.csv'): shutil.copy(f'{G}/bas/{f}', f'{P}/bas/')
for a, b in ((S15, 'valjare_dag_id_v1_5.csv.gz'), (S63, 'modern_panel_v063.csv.gz'), (S1B, 'valjare_dag_id_1b.csv.gz')): shutil.copy(a, f'{P}/bas/{b}')
if '--torr' in sys.argv:
    import numpy as np, pandas as pd
    r = np.random.default_rng(int(sys.argv[-1])); d = pd.read_csv(f'{P}/in/doser_nya.csv'); m = d.axel.isin(['H', 'J']) & d.dos.notna(); d.loc[m, 'dos'] = np.where(d.axel[m] == 'J', r.gamma(.5, 20, m.sum()), r.gamma(.5, 2, m.sum())).round(6); d.to_csv(f'{P}/in/doser_nya.csv', index=False)
else: shutil.copy(f'{W}/REGLER_1C.md', P)
F = sorted(os.path.relpath(os.path.join(a, f), P) for a, _, fs in os.walk(P) for f in fs); open(f'{P}/LAST.sha256', 'w').write(''.join(f"{sha(f'{P}/{f}')}  {f}\n" for f in F)); print(len(F), 'filer | LAST.sha256', sha(f'{P}/LAST.sha256'))
