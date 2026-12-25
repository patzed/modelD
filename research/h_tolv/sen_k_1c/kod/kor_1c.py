"""H-TOLV-1c: den enda körningen efter låsningen (CLAUDE-CODE, fenomensessionen, 2026-12-25). Kontrollerar alla låsta filer mot LAST.sha256, kör motorn med H:s lägsta, mittersta och högsta tal, jämför med V063 och 1b, räknar om H och J med fristående kod och prövar de åtta låsta reglerna.
python3 -B -I -W ignore kor_1c.py <låst paketmapp> <ny utmapp>"""
import sys, os, json, gzip, hashlib, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

T0 = time.time(); P, U = (os.path.abspath(x) for x in sys.argv[1:3]); K, B = f'{P}/kod', f'{P}/bas'; PY = [sys.executable, '-B', '-I', '-W', 'ignore']; H_TAL = {'h_lagst': 'p10', 'h_mitt': 'median', 'h_hogst': 'p90'}
UTAN_RANG = ('P+7', 'M', 'P+3', 'G', 'G-FIN', 'P', 'P+2', 'P+5', 'P+8'); GRANS_T2 = .456
if os.path.exists(U): sys.exit('STOPP: utmappen finns redan. En körning gäller.')
if subprocess.run(['sha256sum', '-c', '--quiet', 'LAST.sha256'], cwd=P).returncode: sys.exit('STOPP: en låst fil är ändrad.')
os.makedirs(U); las = lambda f: json.load(open(f'{U}/{f}', encoding='utf-8'))


def ett(namn, *a, ok=(0,)):
    r = subprocess.run(PY + [f'{K}/{a[0]}', *a[1:]], capture_output=True, text=True); open(f'{U}/{namn}.txt', 'w', encoding='utf-8').write(r.stdout)
    if r.returncode not in ok or 'Traceback' in r.stderr: raise SystemExit(f'STOPP: {namn}\n{r.stderr[-900:]}')
    return r.stdout


def flera(jobb):
    with ThreadPoolExecutor(4) as e: return dict(zip(jobb, e.map(lambda n: ett(n, *jobb[n][0], ok=jobb[n][1]), jobb)))


S = flera({f'selftest_{f}': ((f + '.py', 'selftest'), (0,)) for f in ('valjare_tolv_1c', 'jamfor_v063', 'omrakning_1c', 'prova_tolv_v1', 'efterkoll_v1')})
for v, kol in H_TAL.items():
    shutil.copytree(f'{P}/in', f'{U}/{v}/in'); os.mkdir(f'{U}/{v}/dag'); n = pd.read_csv(f'{U}/{v}/in/nya_axlar.csv'); h = n.axel == 'H'; assert h.sum() == 1; n.loc[h, 'median'] = n.loc[h, kol]; n.to_csv(f'{U}/{v}/in/nya_axlar.csv', index=False)
serie = lambda v: f'{U}/{v}/dag/valjare_dag_id.csv.gz'
M = flera({**{f'motor_{v}': (('valjare_tolv_1c.py', 'dag', f'{U}/{v}/in', f'{U}/{v}/dag'), (0, 1)) for v in H_TAL}, 'motor_utan_nya': (('valjare_tolv_1c.py', 'dag', f'{P}/in', f'{U}/utan_nya', '--utan-nya'), (0, 1))})
bas = f'{B}/valjare_dag_id_v1_5.csv.gz'
flera({**{f'valjarprov_{v}': (('prova_tolv_v1.py', 'valjare', f'{K}/jamfor_v1.py', bas, serie(v), f'{B}/facit_guardian.csv', f'{B}/bnp.csv', f'{B}/larm.csv', f'{U}/valjarprov_{v}.json'), (0,)) for v in H_TAL},
       'jamforelse': (('jamfor_v063.py', 'kor', f'{B}/modern_panel_v063.csv.gz', bas, f'{B}/valjare_dag_id_1b.csv.gz', serie('h_mitt'), f'{B}/bnp.csv', f'{U}/jamforelse.json'), (0,)),
       'omrakning': (('omrakning_1c.py', 'kor', f'{P}/in/doser.csv', f'{P}/in/doser_nya.csv', f'{B}/modern_panel_v063.csv.gz', serie('h_mitt'), f'{U}/omrakning.json'), (0, 1))})
J, O, V = las('jamforelse.json'), las('omrakning.json'), {v: las(f'valjarprov_{v}.json') for v in H_TAL}; ren = lambda f: hashlib.sha256(gzip.open(f).read()).hexdigest(); rak = lambda t, b: sum(r.startswith(b) for r in t.splitlines())
R = [('1. Motorn utan H, J och de andra nya ger väljaren v1.5 tecken för tecken', ren(f'{U}/utan_nya/valjare_dag_id.csv.gz') == ren(bas)),
     ('2. Motorns egna kontroller är gröna för H:s alla tre tal', all(rak(M[f'motor_{v}'], 'FEL') == 0 and rak(M[f'motor_{v}'], 'OK') == 10 for v in H_TAL)),
     ('3. De tretton är lika med V063 i alla fält och platsregeln ger V063:s egna platser', J['tretton_mot_v063']['rader'] == 13 * 20812 and not any(J['tretton_mot_v063']['avvikelser'].values()) and J['regeln_ger_v063'] == dict(platser=112270, avvikelser=0)),
     ('4. Pandemin ligger först alla 325 dagar', all(V[v]['kandidat']['T3'] == 1. for v in H_TAL)),
     ('5. H och J har samma dos, bruttoeffekt och klocka som i 1b', not J['H_mot_1b']['orort_som_ska_vara_orort'] and not J['J_mot_1b']['orort_som_ska_vara_orort']),
     ('6. Ingen annan ny får plats', set(J['utan_rang']) == set(UTAN_RANG) and not any(J['utan_rang'].values())),
     ('7. Den fristående omräkningen ger samma H och J', not any(O['avvikelser'].values()) and O['varden_fore_sin_klocka'] == 0 and O['dagar'] == 20812),
     (f'8. T2 utan pandemin är minst {GRANS_T2}', V['h_mitt']['kandidat']['T2_utan_2020']['rangkorr'] >= GRANS_T2)]
kort = lambda x: dict(T1=round(x['T1']['alla'], 4), T2=round(x['T2_utan_2020']['rangkorr'], 4), T2_med_pandemin=round(x['T2_med_2020']['rangkorr'], 4), T3=x['T3'], T4={k: [w['ratta'], w['av'], w['falska'], w['av_falska']] for k, w in x['T4'].items()})
json.dump(dict(regler={n: bool(v) for n, v in R}, valjarprov={'v1.5/V063': kort(V['h_mitt']['v1.4']), **{v: kort(V[v]['kandidat']) for v in H_TAL}}, serie_sha256={v: hashlib.sha256(open(serie(v), 'rb').read()).hexdigest() for v in H_TAL}), open(f'{U}/utfall.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for n in S: print(n.replace('selftest_', 'självtest '), S[n].strip().splitlines()[-1])
for n, v in R: print('HÅLLER ' if v else 'FALLER ', n)
F = sorted(os.path.relpath(os.path.join(a, f), U) for a, _, fs in os.walk(U) for f in fs); open(f'{U}/UT.sha256', 'w').write(''.join(f"{hashlib.sha256(open(f'{U}/{f}', 'rb').read()).hexdigest()}  {f}\n" for f in F)); print(f'KLAR på {time.time() - T0:.0f} s,', time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())); sys.exit(0 if all(v for _, v in R) else 1)
