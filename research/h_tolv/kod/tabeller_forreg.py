"""Skriver förregistreringens tabeller direkt ur axlar.json och källagenternas effektfiler, så att inget tal skrivs av för hand. python3 -I tabeller_forreg.py <axlar.json> <katalog med källagenternas mappar>"""
import sys, json
T = json.load(open(sys.argv[1], encoding='utf-8')); kat = sys.argv[2]
def eff(r): j = json.load(open(f"{kat}/{r['mapp']}/{r['effektfil']}")); return {x['axel']: x for x in (j if isinstance(j, list) else [j])}[r['axel']]
def tal(x): return ('−' if x < 0 else '') + f'{abs(x):g}'.replace('.', ',')
NAMN = dict(STODD='', HARLEDD='härledd', GROV='grov', PUBLICERAD='publicerad')
def lank(e): return ' '.join(f'[{i + 1}]({u.strip()})' for i, u in enumerate(x for x in e['kalla_url'].replace(' | ', '\n').replace('övre änden: ', '').split('\n') if x.strip().startswith('http')))
print('| ID | En enhet av dosen är | Effekt per enhet, procentenheter BNP | 10–90 % | Etikett | Dras av | Källa |\n|---|---|---:|---|---|---|---|')
for r in T:
    if r['median'] is None or r.get('villkorad'): continue
    s = '+' if r['tecken'] > 0 else '−'; a = r['median'] * 1; print(f"| {r['state_id']}{' (nedåt)' if r['axel'] == 'P7N' else ''} | {r['enhet']} | {s}{tal(r['median'])} | {tal(r['p10'])} till {tal(r['p90'])} | {NAMN[r['etikett']]} | {r['avdrag'].replace(';', ', ') or 'inget'} | {lank(eff(r))} |")
print('\n| ID | Dos | Vad som visas | Kod för skälet |\n|---|---|---|---|')
for r in T:
    if r['median'] is not None and not r.get('villkorad'): continue
    v = f"kandidat utan rang: {tal(r['median'])} ({tal(r['p10'])} till {tal(r['p90'])}) per enhet" if r['median'] is not None else 'bara dosen'
    if r.get('noll_galler'): v += ', och noll de dagar tillståndet är uppmätt inaktivt'
    print(f"| {r['state_id']}{' (nedåt)' if r['axel'] == 'P2N' else ' (uppåt)' if r['axel'] == 'P2' else ''} | {r['enhet']} | {v} | {r['orsak']} |")
print('\n| ID | Oberoende serie | Väntat tecken | Period |\n|---|---|---|---|')
for r in T:
    f = r['fenomen']
    if not f: continue
    print(f"| {r['state_id']}{' (nedåt)' if r['axel'] == 'P7N' else ''} | {f['beskrivning']} | {'–' if not f.get('fil') else '+' if f['tecken'] > 0 else '−'} | {'EJ PRÖVBAR' if not f.get('fil') else f['fran'] + '–' + f['till']} |")
print('\n**Rättelser mot källagenternas tal**\n')
S, BANKD = {}, []                                                              # per tillstånd: samma skäl skrivs en gång, även när det gäller båda riktningarna. Bankdagsregeln samlas i en egen rad
for r in T:
    e = eff(r); G = {}
    for k, v in r['rattat'].items(): G.setdefault(v, []).append(k)
    for v, ks in G.items():
        if 'bankdag' in v and r['state_id'] not in BANKD: BANKD.append(r['state_id'])
        v = v.replace('. Dessutom bankdagsregeln i v1.4', '')
        if v.startswith('samma regel som i väljaren'): continue
        gr, _, v = v.partition(': '); g = ', '.join('dosen' if k == 'dosfil' else 'etiketten' if k == 'etikett' else {'p10': 'nedre gränsen', 'p90': 'övre gränsen', 'median': 'medianen'}[k] + (f" {tal(e[k])} → {tal(r[k])}" if r[k] is not None else ' stryks') for k in ks)
        if ks == ['median', 'p10', 'p90', 'etikett']: g = 'talet stryks'
        if ks == ['median', 'p10', 'p90', 'etikett', 'dosfil']: g = 'talet stryks och dosen är v1.4:s'
        S.setdefault((r['state_id'], gr), {}).setdefault((g, v.split('; källans egen mätning av nedgången')[0]), [v])[0] = v
for (s_, gr), d in S.items(): print(f"- **{s_}** ({gr}). " + ' '.join(f"{g[0].upper() + g[1:]}: {v}." for (g, _), (v,) in d.items()))
print(f"- **Publiceringsdagar** flyttade till nästa bankdag (regel 8 ovan): {', '.join(BANKD)}.")
