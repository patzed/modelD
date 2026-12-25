"""Fristående omräkning av H:s känslighet ur den publicerade H-TOLV-1-serien, utan motorn. Effekt = dos x tal minus det som redan räknats i C, K och J.
Ägarregeln: A går före alla andra 2020-01-21..2020-12-10. python3 -I omrakning_h_v1.py <valjare_dag_id.csv.gz> <varianter.json>"""
import sys, json
import numpy as np, pandas as pd
G = pd.read_csv(sys.argv[1], low_memory=False); R = json.load(open(sys.argv[2])); h = G[G.state_id == 'H'].set_index('date'); fel = 0
E = G.pivot(index='date', columns='state_id', values='assoc_12m_pp').drop(columns=['H', 'P+7']).abs(); agar = (E.index >= '2020-01-21') & (E.index <= '2020-12-10')
for v, b in (('h_lagst', .23), ('h_mitt', .72), ('h_hogst', 1.47)):
    e = (h.dose * b - h.channel_deduction_pp.fillna(0)).round(9).clip(lower=0); on = e > 0; n = E.gt(e, axis=0).sum(axis=1) + 1; n = n.mask(agar & (n == 1), 2)
    t = dict(dagar_etta=int((n[on] == 1).sum()), dagar_topp2=int((n[on] <= 2).sum()), plats_idag=int(n.iloc[-1]), storsta=round(-float(e.max()), 4), effekt_idag=round(-float(e.iloc[-1]), 3)); s = {k: round(R[v][k], 4) if isinstance(R[v][k], float) else R[v][k] for k in t}; fel += t != s; print(v, t, 'lika med motorn' if t == s else f'SKILJER: {s}', '| dagar med utslag', int(on.sum()), 'motorn', R[v]['dagar_med_rang'])
sys.exit(fel)
