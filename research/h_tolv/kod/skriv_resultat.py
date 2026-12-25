"""H-TOLV-1, resultattabeller (CLAUDE-CODE, fenomensessionen). Skriver tabellerna direkt ur utfilerna så att inget tal skrivs av för hand. Räknar inget nytt. python3 -I -W ignore skriv_resultat.py <paketmapp> <utmapp>"""
import sys, json
import numpy as np, pandas as pd
P, U = sys.argv[1:3]; L = lambda f: json.load(open(f'{U}/{f}.json')); A = {a['axel']: a for a in json.load(open(f'{P}/axlar.json', encoding='utf-8'))}
DOM, VP, TK, EK = L('domar'), L('valjarprov'), L('tak'), L('efterkoll'); KT = json.load(open(f'{U}/dag/kontroller.json'))['kontroller']
def k(x, d=2, plus=False): return '–' if x is None or (isinstance(x, float) and np.isnan(x)) else ('+' if plus and round(x, d) > 0 else '−' if round(x, d) < 0 else '') + f'{abs(x):.{d}f}'.replace('.', ',')
def h(n): return f'{int(n):,}'.replace(',', ' ')
namn = lambda a: A[a]['state_id'] + (' (nedåt)' if a in ('P7N', 'P2N') else ' (uppåt)' if a in ('P7', 'P2') else ''); ORD = dict(STODD='**STÖDD**', SVAG='**SVAG**')
ORD['EJ STODD'], ORD['EJ PROVBAR'] = '**EJ STÖDD**', 'EJ PRÖVBAR'
D = pd.read_csv(f'{U}/dag/valjare_dag_id.csv.gz', low_memory=False); s = D[D.date == D.date.max()].copy(); T = EK['per_tillstand']
print('### Provet mot det egna fenomenet\n\n| Tillstånd | Jämfört med | Perioder | Samband | p | Holm-p | Dom |\n|---|---|---|---:|---:|---:|---|')
for u in DOM:
    e = {'Q': 'kvartal', 'Y': 'år', 'M': 'månader'}.get(u['frekvens'], ''); print(f"| {namn(u['axel'])} | {u['beskrivning']} | {'–' if not u['n'] else str(u['n']) + ' ' + e + ', ' + u['fran'] + '–' + u['till']} | {k(u['rangkorr'])} | {k(u['p'], 3)} | {k(u['p_holm'], 3)} | {ORD[u['dom']]} |")
for u in DOM:
    if 'utan_flytt' in u: v = u['utan_flytt']; print(f"\n{namn(u['axel'])} med kalenderkvartal i stället för enkätens månader, ingen egen dom: samband {k(v['rangkorr'])}, p {k(v['p'], 3)}, {v['n']} kvartal.")
print('\n### Besluten\n\n| Krav | Utfall | Håller |\n|---|---|---|'); n0 = EK['tretton_skillnader']['olika_celler']; t2, g2 = VP['kandidat']['T2_utan_2020'], VP['v1.4']['T2_utan_2020']; ja = lambda b: 'ja' if b else '**NEJ**'
C = [('1. De tretton är oförändrade', f"{h(EK['tretton_skillnader']['rader'])} rader jämförda, {h(n0)} skillnader", n0 == 0), ('2. Motorns kontroller', f"{sum(KT.values())} av {len(KT)} gröna", all(KT.values())), ('3. Pandemin först 21 januari–10 december 2020', f"{k(100 * VP['kandidat']['T3'], 0)} procent av dagarna", VP['kandidat']['T3'] == 1), ('4. T2 utan 2020 minst 0,430', f"{k(t2['rangkorr'], 3)} (v1.4: {k(g2['rangkorr'], 3)})", t2['rangkorr'] >= .430)]
[print(f'| {a} | {b} | {ja(c)} |') for a, b, c in C]; print('\nALLA FYRA HÅLLER' if all(c for *_, c in C) else '\nREGEL C HÅLLER INTE: v1.4 ligger kvar, de nya visas i egen kolumn')
print('\n### Väljarprovet\n\n| Prov | v1.4 | Med de nya |\n|---|---:|---:|')
f4 = lambda r, i: f"{r['T4'][i]['ratta']} av {r['T4'][i]['av']} rätta, {r['T4'][i]['falska']} av {r['T4'][i]['av_falska']} falska"; a, b = VP['v1.4'], VP['kandidat']
for t, f in (('T1, andel av krisbevakningen', lambda r: f"{k(r['T1']['alla'], 3)} (p {k(r['T1']['p'], 3)})"), ('T2, samband med svagare BNP, utan 2020', lambda r: f"{k(r['T2_utan_2020']['rangkorr'], 3)} (p {k(r['T2_utan_2020']['p'], 3)})"), ('T2 med 2020', lambda r: f"{k(r['T2_med_2020']['rangkorr'], 3)} (p {k(r['T2_med_2020']['p'], 3)})"), ('T3, pandemin först', lambda r: k(r['T3'])), ('T4, topp två vid säljlarm', lambda r: f4(r, '2')), ('T4, topp tre vid säljlarm', lambda r: f4(r, '3'))): print(f'| {t} | {f(a)} | {f(b)} |')
print('\nT2 utan ett nytt tillstånd i taget: ' + ', '.join(f'{x} {k(v, 3)}' for x, v in VP['T2_utan_ett_i_taget'].items()))
u = EK['underlag']; print(f"\n### Underlag\n\nTillstånd med underlag i snitt per dag: {k(u['i_snitt_per_dag_fore'], 1)} → {k(u['i_snitt_per_dag_efter'], 1)} av {EK['aktiva']}. Sista dagen: {u['sista_dagen_fore']} → {u['sista_dagen_efter']}.\n\n| Årtionde | v1.4 | Med de nya |\n|---|---:|---:|"); [print(f'| {x} | {k(v[0], 1)} | {k(v[1], 1)} |') for x, v in u['per_decennium'].items()]
print('\n### De elva\n\n| Tillstånd | Dagar med underlag | Dagar med rang | Period med rang | Störst effekt | Dagar som etta | Skäl för UNKNOWN (dagar) |\n|---|---:|---:|---|---:|---:|---|'); R = D[D.rank_among_rated.notna()].groupby('state_id').date.agg(['min', 'max'])
for x, t in T.items(): print(f"| {x} | {h(t['dagar_med_underlag'])} | {h((D.state_id.eq(x) & D.rank_among_rated.notna()).sum())} | {R.loc[x, 'min'] + '–' + R.loc[x, 'max'] if x in R.index else '–'} | {k(t['storsta_effekt'])} | {h(t['dagar_etta'])} | {', '.join(f'{o} ({h(n)})' for o, n in t['orsaker_unknown'].items()) or '–'} |")
e = EK['ettan']; print(f"\nEttan byts {h(e['dagar_byter'])} dagar. Tar över: {e['tar_over']}. Från: {e['fran']}. Dagar med minst en halv procentenhet överst: {h(e['minst_en_halv_procentenhet_fore'])} → {h(e['minst_en_halv_procentenhet_efter'])}."); [print(' ', p) for p in e['perioder'][:12]]
print('Känslighet, dagar som etta vid källornas lägsta och högsta tal:', json.dumps(EK['kanslighet_dagar_etta'], ensure_ascii=False)); print('Klocka:', {x: EK['klocka_tolv'][x] for x in ('rader', 'kant_efter_dagen', 'kant_senast_periodens_sista_dag')})
print(f"\n### Listan {s.date.iloc[0]}\n\n| Plats | Tillstånd | Effekt | 10–90 % | Kommentar |\n|---:|---|---:|---|---|"); s['pl'] = s.rank_among_rated.astype(float); pt = TK['per_tillstand']
for r in s.sort_values(['pl', 'state_id'], na_position='last').itertuples():
    if r.status == 'RATED': print(f'| {int(r.pl)} | {r.state_id} | {k(r.assoc_12m_pp, 3, True)} | {k(r.spread80_low_pp, 2, True)} till {k(r.spread80_high_pp, 2, True)} | {r.effect_label} |')
for st, rub in (('INACTIVE_BASELINE', 'Uppmätt inaktiva'), ('CONDITIONAL_ZERO', 'Redan räknade i ett annat tillstånd')): print(f"| – | {rub}: {', '.join(s[s.status == st].state_id) or 'inga'} | 0 | | |")
for r in s[s.status == 'UNKNOWN'].itertuples(): t = pt.get(r.state_id); print(f"| – | {r.state_id} UNKNOWN | – | | {r.unknown_or_zero_reason}{'; kandidat ' + k(r.candidate_effect_pp, 2, True) if not pd.isna(r.candidate_effect_pp) and r.candidate_effect_pp else ''} |")
print('\n### Grov ordinal uppskattning, ingen rang\n\n| Tillstånd | Effekt sista dagen, lägst till högst | Möjlig plats sista dagen | Dagar mätt | Dagar med utslag | Dagar det kunde vara etta | Störst möjliga effekt |\n|---|---|---|---:|---:|---:|---:|')
for x, t in pt.items(): print(f"| {x} | {'inget utslag' if not t['sista_basta'] else k(t['sista_lag'], 2, True) + ' till ' + k(t['sista_hog'], 2, True)} | {'–' if not t['sista_basta'] else str(t['sista_basta']) + ' till ' + str(t['sista_samsta'])} | {h(t['dagar_matt'])} | {h(t['dagar_utslag'])} | {h(t['dagar_kan_vara_etta'])} | {k(t['storsta_tak'])} |")
z = TK['samlat']; print(f"\nNågot av dem kunde vara etta {h(z['dagar_nagon_kan_vara_etta'])} av {h(z['dagar'])} dagar ({k(100 * z['andel'], 0)} procent). Sista dagens etta kan ändras: {'ja' if z['sista_dagen_kan_andras'] else 'nej'}.")
