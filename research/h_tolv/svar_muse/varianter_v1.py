"""H-TOLV-1b (CLAUDE-CODE, fenomensessionen, 2026-12-24). Känslighetskörning på Muses begäran, EFTER resultatet: inget nytt prov och inga nya domar.
Samma låsta motor och kontroller som i H-TOLV-1. Bara två saker ändras i nya_axlar.csv: P+7 visas som kandidat utan rang, och H får källornas lägsta, mittersta eller högsta tal.
python3 -I varianter_v1.py <låst paketmapp> <utfallsmapp från H-TOLV-1> <ny utmapp>"""
import sys, os, json, shutil, subprocess, hashlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd

P, U0, UT = (os.path.abspath(x) for x in sys.argv[1:4]); K = f'{P}/kod'; PY = [sys.executable, '-B', '-I', '-W', 'ignore']
assert not os.path.exists(UT), 'utmappen finns redan'
subprocess.run(['sha256sum', '-c', '--quiet', 'LAST.sha256'], cwd=P, check=True)                    # låst kod, orörd
VAR = {'h_lagst': 'p10', 'h_mitt': 'median', 'h_hogst': 'p90'}


def kor(namn):
    d = f'{UT}/{namn}'; shutil.copytree(f'{U0}/in', f'{d}/in'); os.mkdir(f'{d}/dag'); n = pd.read_csv(f'{d}/in/nya_axlar.csv')
    p7 = n.state_id == 'P+7'; h = n.axel == 'H'; assert p7.sum() == 2 and h.sum() == 1
    n['orsak'] = n['orsak'].astype(object); n.loc[p7, 'villkorad'] = 1; n.loc[p7, 'orsak'] = 'PHENOMENON_MEASURE_NOT_INDEPENDENT'; n.loc[h, 'median'] = n.loc[h, VAR[namn]]; n.to_csv(f'{d}/in/nya_axlar.csv', index=False)
    r = subprocess.run(PY + [f'{K}/valjare_tolv_v1.py', 'dag', f'{d}/in', f'{d}/dag'], capture_output=True, text=True); open(f'{d}/dag.txt', 'w').write(r.stdout + r.stderr); s = f'{d}/dag/valjare_dag_id.csv.gz'; assert os.path.getsize(s) > 1e6, r.stderr[-800:]
    b = f'{P}/bas/valjare_dag_id.csv.gz'; jobb = [PY + [f'{K}/prova_tolv_v1.py', 'valjare', f'{K}/jamfor_v1.py', b, s] + [f'{P}/bas/{x}' for x in ('facit_guardian.csv', 'bnp.csv', 'larm.csv')] + [f'{d}/valjarprov.json'], PY + [f'{K}/efterkoll_v1.py', 'kor', b, s, f'{d}/efterkoll.json']]
    for q in [subprocess.Popen(j, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE) for j in jobb]:
        fel = q.communicate()[1]; assert q.returncode == 0, fel[-800:]
    return namn, r.stdout


os.makedirs(UT)
with ThreadPoolExecutor(3) as e: logg = dict(e.map(kor, VAR))
las = lambda p: pd.read_csv(p, low_memory=False); G = las(f'{U0}/dag/valjare_dag_id.csv.gz'); B = las(f'{P}/bas/valjare_dag_id.csv.gz'); R = {}
for v in VAR:
    D = las(f'{UT}/{v}/dag/valjare_dag_id.csv.gz'); prov = json.load(open(f'{UT}/{v}/valjarprov.json'))['kandidat']; ek = json.load(open(f'{UT}/{v}/efterkoll.json')); h = D[D.state_id == 'H']; idag = h.iloc[-1]; akt = h[h.rank_among_rated.notna()]
    R[v] = dict(tal=float(pd.read_csv(f'{UT}/{v}/in/nya_axlar.csv').set_index('axel').loc['H', 'median']), effekt_idag=float(idag.assoc_12m_pp), plats_idag=int(idag.rank_abs_effect), dagar_med_rang=len(akt), dagar_etta=int((akt.rank_abs_effect == 1).sum()), dagar_topp2=int((akt.rank_abs_effect <= 2).sum()), storsta=float(akt.assoc_12m_pp.min()), storsta_dag=str(akt.loc[akt.assoc_12m_pp.idxmin(), 'date']),
                T1=prov['T1']['alla'], T2_utan_2020=prov['T2_utan_2020']['rangkorr'], T2_med_2020=prov['T2_med_2020']['rangkorr'], T3=prov['T3'], T4=prov['T4'], tretton=ek['tretton_skillnader'], kontroller_roda=[r for r in logg[v].splitlines() if r.startswith('FEL')], kontroller_grona=sum(r.startswith('OK') for r in logg[v].splitlines()),
                underlag_i_snitt=ek['underlag']['i_snitt_per_dag_efter'], ettan_byter=ek['ettan']['dagar_byter'], tar_over=ek['ettan']['tar_over'], rang_id=sorted(D[D.rank_among_rated.notna()].state_id.unique().tolist()), sista_dagen=[{k: x[k] for k in ('state_id', 'assoc_12m_pp', 'spread80_low_pp', 'spread80_high_pp', 'rank_abs_effect')} for x in ek['sista_dagen']['lista'] if x['status'] == 'RATED'])
    if v == 'h_mitt':                                                                              # bara P+7 och platserna får skilja sig från H-TOLV-1
        assert (D.date.values == G.date.values).all() and (D.state_id.values == G.state_id.values).all(); m = (D.state_id != 'P+7').values; R[v]['skillnad_mot_h_tolv_1_utanfor_p7'] = {k: int((~((D[k] == G[k]) | (D[k].isna() & G[k].isna())) & m).sum()) for k in D.columns if (~((D[k] == G[k]) | (D[k].isna() & G[k].isna())) & m).any()}
        p = D[~m]; q = G[G.state_id == 'P+7']; R[v]['p7'] = dict(status=p.status.value_counts().to_dict(), orsaker={k: int(x) for k, x in p.unknown_or_zero_reason.value_counts().items()}, rang=int(p.rank_among_rated.notna().sum()), kandidattal_lika_med_tidigare_effekt=bool(np.allclose(p.candidate_effect_pp.values[q.assoc_12m_pp.notna().values], q.assoc_12m_pp.dropna().values)), kandidat_idag=float(p.candidate_effect_pp.iloc[-1]))
        c = G.merge(B[['date', 'state_id', 'rank_abs_effect']], on=['date', 'state_id'], suffixes=('', '_v14')); R[v]['mot_v14'] = dict(dagar_ny_etta=int((D[D.rank_abs_effect == 1].set_index('date').state_id.reindex(D.date.unique()).fillna('') != B[(B.rank_abs_effect == 1) & (B.state_id != 'N')].set_index('date').state_id.reindex(D.date.unique()).fillna('')).sum()))
i = G[(G.state_id == 'H')].iloc[-1]; a = G[(G.date == G.date.iloc[-1]) & G.state_id.isin(['B', 'I'])].set_index('state_id').assoc_12m_pp.abs(); R['brytpunkter_idag'] = {p: round(float((a[s] + i.channel_deduction_pp if pd.notna(i.channel_deduction_pp) else a[s]) / i.dose), 3) for p, s in (('plats_2', 'I'), ('plats_1', 'B'))}
json.dump(R, open(f'{UT}/varianter.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False, indent=1)); print('sha256', hashlib.sha256(open(f'{UT}/h_mitt/dag/valjare_dag_id.csv.gz', 'rb').read()).hexdigest())
