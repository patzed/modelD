"""Blind torrkörning: verkliga doser, PÅHITTADE effektstorlekar och domar. Skriver bara ut kontroller, aldrig rang. python3 -I torrkorning.py <axlar.json> <ut axlar> <ut domar> <frö>"""
import sys, json, random
T = json.load(open(sys.argv[1], encoding='utf-8')); r = random.Random(int(sys.argv[4])); D = []
for a in T:
    if a['median'] is None: continue
    m = round(a['median'] * r.uniform(.4, 2.5) + 1e-4, 4); a['rattat'].update({k: 'PÅHITTAT FÖR TORRKÖRNING' for k in ('median', 'p10', 'p90')}); lo = a['p10'] < 0
    a['median'], a['p10'], a['p90'] = m, round(-m * .5, 5) if lo else round(m * .31, 5), round(m * 2.13, 5)
    D.append(dict(axel=a['axel'], dom='EJ PROVBAR' if not a['fenomen'].get('fil') else r.choice(['STODD', 'SVAG', 'STODD', 'EJ STODD'])))
json.dump(T, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False); json.dump(D, open(sys.argv[3], 'w'))
