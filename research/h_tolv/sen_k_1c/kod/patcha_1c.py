"""H-TOLV-1c (CLAUDE-CODE, fenomensessionen, 2026-12-25). Bygger valjare_tolv_1c.py ur den låsta motorn i H-TOLV-1 med samma fyra ändringar som skiljer väljarens motor v1.5 från v1.3 (motorn i v1.4): K räknas på skuldökningar som slutade 1, 2 och 3 år tidigare.
De nya raderna läses ur v1.5:s egen fil, inte ur den här texten. Avdragsregeln för H och J är orörd. python3 -I patcha_1c.py <valjare_v1_3.py> <valjare_v1_5.py> <valjare_tolv_v1.py> <ut>"""
import sys, hashlib
HASH = ('f7aad3e66b6d3d2b11a64371ca8b53a851541a40994fde22b8633f83ac61543a', 'cf3fb99a0e676d9e0af4e8a1f80b3c0cd109e2ddbd382f9d53148a591ee2f296', '535256fbc327e85c31e2c4d928060d3a529896964f5a4d8a46269fcde8c0813d')
g, n, t = (open(p, encoding='utf-8').read() for p in sys.argv[1:4])
assert tuple(hashlib.sha256(x.encode()).hexdigest() for x in (g, n, t)) == HASH, 'fel utgångsfil'
G, N = g.split('\n'), n.split('\n'); rad = lambda L, bit: [x for x in L if bit in x]
def en(L, bit):
    r = rad(L, bit); assert len(r) == 1, (len(r), bit); return r[0]
par_g, par_n = en(G, "('K', 'P5')]; K.append"), en(N, "par = [('B', 'P1'), ('I', 'P4'), ('D', 'P6')]; K.append")
BYT = [(en(G, "L_, S_, H_ = "), en(N, "L_, S_, H_, O_ = ")),                                         # 1. etiketten för K:s nya tal
       (en(G, "        'K': ('K', -1, "), en(N, "        'K': ('K', -1, ")),                        # 2. K:s tal: -0,153 (0,076-0,191) i stället för -0,11 (0,08-0,15)
       ("df.loc[k('klocka') == 'lucka', 'data_status']", "df.loc[k('klocka') == 'forst_publicerad', 'data_status'] = 'AS_FIRST_PUBLISHED_1_TO_3_YEARS_EARLIER'; df.loc[k('klocka') == 'lucka', 'data_status']"),   # 3. K:s klocka
       ("('D', 'P6')] + ([] if 'P5' in NYA else [('K', 'P5')]) + [", "('D', 'P6')] + [")]            # 4. K och P+5 mäter olika år och får gälla samtidigt
assert "'forst_publicerad', 'data_status'] = 'AS_FIRST_PUBLISHED_1_TO_3_YEARS_EARLIER'" in en(N, "kb = (k('klocka') == 'kort_bas')"), 'v1.5 har en annan text för klockan'
# inget annat än dokumentationen och de fyra ställena skiljer v1.3 från v1.5
a, b = set(G) - set(N), set(N) - set(G); assert len(a) == 5 and len(b) == 6 and {BYT[0][0], BYT[1][0], par_g} < a and {BYT[0][1], BYT[1][1], par_n} < b, 'v1.5 har fler ändringar än väntat'
BYT.append(('"""H-TOLV-1, kandidat (CLAUDE-CODE, fenomensessionen, 2026-12-24).', '"""H-TOLV-1c, skugga (CLAUDE-CODE, fenomensessionen, 2026-12-25): motorn i H-TOLV-1 med K från väljaren v1.5. Med --utan-nya blir utfilerna identiska med v1.5.\nH-TOLV-1, kandidat (CLAUDE-CODE, fenomensessionen, 2026-12-24).'))
for x, y in BYT:
    assert t.count(x) == 1, (t.count(x), x[:80]); t = t.replace(x, y)
open(sys.argv[4], 'w', encoding='utf-8').write(t); print(hashlib.sha256(t.encode()).hexdigest(), sys.argv[4], '|', len(BYT), 'ersättningar')
