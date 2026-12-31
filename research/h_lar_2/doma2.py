"""H-LAR-2, steg 3: domen. Samma mått, osäkerhet och domregel som H-LAR-1.
python3 -I doma2.py <pylib> <h_lar_1> <utmapp för H-LAR-1> <utmapp för H-LAR-2> [panel.pkl]"""
import os, sys
if __name__ == '__main__': sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
import json, numpy as np, pandas as pd, lar, doma
AR0 = 2010; MINST = {'N1': 0.01, 'N2': 0.01}
def huvud(U1, U2):
    T0 = pd.read_pickle(U1 + '/tabell.pkl'); i = np.where(T0.datum >= '%d-01-01' % AR0)[0]; T = T0.iloc[i].reset_index(drop=True); s = T.s.values.astype(str); IND = np.array([x.startswith('_') or x in ('FTSEMIB.MI', '000001.SS') for x in s]); nara = T.nara.values.astype(bool)
    g, n, u = np.load(U1 + '/motor-HV.npz'), np.load(U2 + '/ny-motor.npz'), np.load(U2 + '/ny-kontroll-motor.npz'); GAM, KON, NY, W = {}, {}, {}, {}      # motorn i dag, kontrollen (samma extra modeller utan de nya talen), utmanaren
    Y = {h: np.where(np.isfinite(T['y%d' % h].values), np.clip(T['y%d' % h].values / T.V.values, 1e-3, 200), np.nan) for h in lar.H}
    for h in lar.H:
        a, b, c = [np.column_stack([z['%d|%s%d' % (h, *k)][i] for k in lar.KAND]).astype(float) for z in (g, n, u)]; facit = np.clip(g['fri|%d' % h][i].astype(float), 1e-3, 200)
        GAM[h], _ = doma.blanda(a, facit, T, h); KON[h], _ = doma.blanda(np.column_stack([a, c]), facit, T, h); NY[h], W[h] = doma.blanda(np.column_stack([a, b]), facit, T, h)          # utmanaren har kvar de gamla kandidaterna
    f, q, r = np.load(U1 + '/fall-HV.npz'), np.load(U2 + '/ny-fall.npz'), np.load(U2 + '/ny-kontroll-fall.npz'); L = lambda *Z: np.mean([z['fall21|' + m][i] for z in Z for m in ('lin', 'trad')], axis=0); pg, pk, pn = L(f), L(f, r), L(f, q)
    s0 = T0.s.values.astype(str); ind0 = np.array([x.startswith('_') or x in ('FTSEMIB.MI', '000001.SS') for x in s0]); bas = doma.basfall(T0, 'fall21', 21, ind0 & T0.nara.values.astype(bool))[i]; basA = doma.basfall(T0, 'fall21', 21, ind0)[i]
    P = {'N1': doma.jamfor(NY, KON, Y, T, IND, 'Ny information mot samma motor utan'), 'N2': doma.varning(T, pn, 'fall21', pk, IND & nara, doma.BLOCK_FALL, 'Varning före fall med ny information mot utan')}
    pj = doma.holm({k: P[k]['p'] for k in P})
    for k in P: P[k].update(p_holm=pj[k], minst=MINST[k], DOM=doma.dom(P[k], MINST[k], pj[k]))
    S = {'varning nära toppen, ny information mot marknadens egen andel': doma.varning(T, pn, 'fall21', bas, IND & nara, doma.BLOCK_FALL, ''), 'mot motorn som körs i dag': doma.jamfor(NY, GAM, Y, T, IND, ''), 'kontrollen mot motorn som körs i dag': doma.jamfor(KON, GAM, Y, T, IND, ''), 'varning mot motorn som körs i dag': doma.varning(T, pn, 'fall21', pg, IND & nara, doma.BLOCK_FALL, ''), 'neutralt mått': doma.neutral(NY, KON, T, IND), 'fonderna': doma.jamfor(NY, KON, Y, T, ~IND, ''), 'S&P 500': doma.jamfor(NY, KON, Y, T, s == '_GSPC', ''), 'motorn utan ny information, varning nära toppen, samma dagar': doma.varning(T, pg, 'fall21', bas, IND & nara, doma.BLOCK_FALL, ''), 'varning, alla dagar, ny mot marknadens andel': doma.varning(T, pn, 'fall21', basA, IND, doma.BLOCK_FALL, ''), 'varning, S&P 500 nära toppen': doma.varning(T, pn, 'fall21', bas, (s == '_GSPC') & nara, doma.BLOCK_FALL, '')}
    S['vikt på de nya kandidaterna'] = {h: {int(a): round(float(v), 3) for a, v in W[h].iloc[:, 4:].sum(1).groupby(W[h].index.year).mean().items()} for h in lar.H}
    if os.path.exists(U2 + '/ny-grupper.npz'):
        z = np.load(U2 + '/ny-grupper.npz'); G = lambda g: {h: z['%d|%s' % (h, g)][i].astype(float) for h in lar.H}; S['grupp för grupp (bara linjär modell)'] = {}
        for grupp in sorted({k.split('|')[1] for k in z.files} - {'ingen'}): r = doma.jamfor(G(grupp), G('ingen'), Y, T, IND, ''); S['grupp för grupp (bara linjär modell)'][grupp] = {k: r[k] for k in ('effekt', 'lo', 'hi', 'p', 'marknader_battre')} | {'per_horisont': {h: v['battre'] for h, v in r['per_horisont'].items()}}
    ut = {'huvud': P, 'bisaker': S}; json.dump(ut, open(U2 + '/dom2.json', 'w'), ensure_ascii=False, indent=1, default=str); np.savez_compressed(U2 + '/blandat2.npz', **{'NY|%d' % h: NY[h].astype(np.float32) for h in lar.H}, **{'GAM|%d' % h: GAM[h].astype(np.float32) for h in lar.H}, **{'KON|%d' % h: KON[h].astype(np.float32) for h in lar.H}, pk=pk.astype(np.float32), pn=pn.astype(np.float32), pg=pg.astype(np.float32), bas=bas); return ut
if __name__ == '__main__':
    u = huvud(sys.argv[3], sys.argv[4])
    for k, r in u['huvud'].items(): print(k, r['namn'], '| effekt %.4f [%.4f, %.4f] p %.4f Holm %.4f sista %.4f →' % (r['effekt'], r['lo'], r['hi'], r['p'], r['p_holm'], r['sista']), r['DOM'])
