"""H-LAR-FRAMAT-1: domarna. Samma mått, osäkerhet och domregel som H-LAR-1. Körs i februari, när årets sista dagar är färdigmätta.
python3 -I dom_framat.py <gissningar.csv.gz> <pylib> <h_lar_1> <utfil.json> <sista året>
sista året 2027: bara om utmanaren tar över. 2028: även de tre frågorna F1–F3, en gång.
Provkörning: miljövariabeln PROV="från till sista_perioden"."""
import os, sys; sys.path[:0] = [sys.argv[3], sys.argv[2]]
import json, numpy as np, pandas as pd, lar, doma
AR = int(sys.argv[5]); PROV = os.environ.get('PROV', '').split(); MINST, DAGAR = 0.01, 250; FRAN, TILL, doma.SISTA = [pd.Timestamp(x) for x in (PROV or ('2027-01-01', '%d-12-31' % AR, '%d-07-01' % AR))]
T = pd.read_csv(sys.argv[1], parse_dates=['datum']); T = T[(T.datum >= FRAN) & (T.datum <= TILL)].reset_index(drop=True); alla = np.ones(len(T), bool); G = lambda n: {h: T['%s%d' % (n, h)].values.astype(float) for h in lar.H}; Y = G('Y'); nara = T.nara.astype(str).eq('True').values
ut = {'fran': str(FRAN)[:10], 'till': str(TILL)[:10], 'provkorning': bool(PROV)}; rad = lambda r: 'effekt %.4f [%.4f, %.4f] p %.4f sista %s dagar %d' % (r['effekt'], r['lo'], r['hi'], r['p'], '-' if r['sista'] is None else '%.4f' % r['sista'], r['dagar'])
if AR == 2028:
    F = {'F1': doma.jamfor(G('motor'), G('fryst'), Y, T, alla, 'Omtränad varje månad mot fryst'), 'F2': doma.jamfor(G('motor'), G('logHAR'), Y, T, alla, 'Motorn mot log-HAR'), 'F3': doma.varning(T, T.p21.values, 'fall21', T.bas21.values, nara, doma.BLOCK_FALL, 'Varning före fall, nära toppen')}
    pj = doma.holm({k: F[k]['p'] for k in F})
    for k in F: F[k].update(p_holm=pj[k], minst=MINST, DOM=doma.dom(F[k], MINST, pj[k])); print(k, F[k]['namn'], '|', rad(F[k]), 'Holm %.4f →' % pj[k], F[k]['DOM'])
    ut['huvud'] = F
u = doma.jamfor(G('utm'), G('motor'), Y, T, alla, 'Utmanaren mot motorn'); v = doma.varning(T, T.p21utm.values, 'fall21', T.p21.values, nara, doma.BLOCK_FALL, 'Utmanarens varning mot motorns')
u['TAR_OVER'] = bool(u['dagar'] >= DAGAR and u['effekt'] >= MINST and u['p'] < 0.05); ut['utmanaren'] = {'gissningar': u, 'varning, utan dom': v}; print('Utmanaren mot motorn |', rad(u), '→', 'TAR ÖVER' if u['TAR_OVER'] else 'TAR INTE ÖVER')
json.dump(ut, open(sys.argv[4], 'w'), ensure_ascii=False, indent=1, default=str)
