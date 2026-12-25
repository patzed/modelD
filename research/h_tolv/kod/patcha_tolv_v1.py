"""Bygger valjare_tolv_v1.py ur väljarens motor (f7aad3e6…, samma fil i v1.3 och v1.4) med namngivna ändringar. Varje ersättning måste träffa exakt en gång. python3 -I patcha_tolv_v1.py <valjare_v1_3.py> <ut>"""
import sys, hashlib
src = open(sys.argv[1], encoding='utf-8').read()
assert hashlib.sha256(src.encode()).hexdigest() == 'f7aad3e66b6d3d2b11a64371ca8b53a851541a40994fde22b8633f83ac61543a', 'fel utgångsfil'
def byt(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a[:90]); src = src.replace(a, b)

# 1. dokumentation
byt('"""H-VALJARE-1 v1.3 (CLAUDE-CODE 2026-12-24). Enda ändringen mot v1.2 (sha256 3933685f361a39f7):',
    '"""H-TOLV-1, kandidat (CLAUDE-CODE, fenomensessionen, 2026-12-24). Ändring mot motorn i v1.4 (valjare_v1_3.py, sha256 f7aad3e66b6d3d2b): underlag för de tolv tillstånd som saknade rang läses ur nya_axlar.csv och doser_nya.csv, och fenomenprovets domar ur domar.json.\n'
    'N är avfört ur den aktiva listan enligt ägarbeslutet Q-STATE-N-REMOVE-20261224: 24 rader per dag. Med --utan-nya återskapas de frysta 25 raderna.\n'
    'De tretton tillstånd som redan hade rang får exakt samma dos, effekt, spann och status som i v1.4. Överskottsregeln: ett nytt tillstånd får bara den del av effekten som överstiger det som redan räknats i samma kanal. Med --utan-nya blir utfilerna identiska med v1.4.\n'
    'v1.3: Enda ändringen mot v1.2 (sha256 3933685f361a39f7):')
byt("python3 -I valjare_v1_2.py selftest | dag <katalog med doser.csv och styrkor.csv> <utkatalog> [--med-kandidater]",
    "python3 -I valjare_tolv_v1.py selftest | dag <katalog med doser.csv, styrkor.csv, nya_axlar.csv, doser_nya.csv och domar.json> <utkatalog> [--med-kandidater] [--utan-nya]")

# 1b. ägarbeslut: N finns inte i den aktiva listan
byt("ID = list(TILLSTAND)\n", "ID = list(TILLSTAND)\nAVFORD = {'N': 'Q-STATE-N-REMOVE-20261224'}                                     # ägarbeslut 24 december 2026: borttaget ur den aktiva listan, frysta resultat rörs inte\n")
byt("K.append(('520 300 rader, 25 ID varje dag, inga dubbletter', len(DF) == len(d) * 25 and", "antal = 25 if '--utan-nya' in sys.argv else 25 - len(AVFORD); K.append((f'{len(d) * antal:,}'.replace(',', ' ') + f' rader, {antal} ID varje dag, inga dubbletter', len(DF) == len(d) * antal and set(DF.state_id) == set(ID) and")

# 2. nya axlar läses in efter de gamla
byt("KANDIDAT = {'G'}  ", "SKAL, NOLL = {}, set()                                                         # SKAL: axel som bara är kandidat -> orsak. NOLL: axel vars dos noll är en uppmätt nolla även när effekttalet saknas eller bara är kandidat\nNYA, UTAN = {}, {}                                                             # ny axel -> avdrag för samma kanal: 'C' = tillståndets hela effekt, 'C*0.56' = 0,56 per enhet av axeln C:s dos. UTAN: axel med dos men utan försvarbart tal -> orsak\nBEVIS = {'PUBLICERAD': 'DOSE_X_PUBLISHED_MULTIPLIER', 'HARLEDD': 'DOSE_X_DERIVED_MULTIPLIER', 'GROV': 'DOSE_X_ROUGH_ESTIMATE'}\nKANDIDAT = {'G'}  ")
byt("def steg(x, dagar, alder=None):", '''def avfor():
    """Tar bort avförda tillstånd ur den aktiva listan. Inget annat tillstånd påverkas, eftersom de avförda aldrig har haft någon effekt i listan."""
    for s in AVFORD: ID.remove(s)


def las_nya(t):
    """Nya axlar ur en tabell. Saknad median betyder att ingen effektstorlek går att försvara: dosen visas, men tillståndet förblir UNKNOWN med orsaken i kolumnen orsak."""
    for r in t.itertuples(index=False):
        har = not pd.isna(r.median); AXEL[r.axel] = (r.state_id, int(r.tecken), (float(r.median), float(r.p10), float(r.p90)) if har else None, None if pd.isna(r.hogsta_alder_dagar) else int(r.hogsta_alder_dagar), r.enhet, r.matomrade, r.datastatus, BEVIS[r.etikett] if har else None)
        if har: NYA[r.axel] = tuple(x for x in str(r.avdrag).split(';') if x and x != 'nan')
        else: UTAN[r.axel] = r.orsak
        if har and int(getattr(r, 'villkorad', 0)): KANDIDAT.add(r.axel); SKAL[r.axel] = r.orsak
        if int(getattr(r, 'noll_galler', 0)): assert not har or r.axel in KANDIDAT, r.axel; NOLL.add(r.axel)
    for s in set(t.state_id): ORSAK.pop(s, None)
    for r in t.itertuples(index=False):                                        # orsak_tom: varför dosen saknas vissa dagar, i stället för standardtexten
        if isinstance(getattr(r, 'orsak_tom', None), str) and r.orsak_tom: ORSAK[r.state_id] = r.orsak_tom
    for a, o in UTAN.items():
        if not any(AXEL[b][0] == AXEL[a][0] and b in NYA for b in AXEL): ORSAK[AXEL[a][0]] = o


def las_domar(t):
    """Domarna ur fenomenprovet. EJ STODD: talet visas som kandidat men rangordnas inte. Varje ny axel med tal måste ha en dom."""
    d = {r['axel']: r['dom'] for r in t}; assert set(NYA) <= set(d) and set(d.values()) <= {'STODD', 'SVAG', 'EJ PROVBAR', 'EJ STODD'}, 'ny axel utan giltig dom'; KANDIDAT.update(a for a in NYA if d[a] == 'EJ STODD')


def steg(x, dagar, alder=None):''')

# 3. slumptal för de nya axlarna, egna frön så att de gamla dragningarna inte rörs
byt("F['P4'] = np.interp(np.random.default_rng(fro + 1).random(n), [0, .1, .5, .9, 1], [0, a, m, b, 1.]); return F",
    "F['P4'] = np.interp(np.random.default_rng(fro + 1).random(n), [0, .1, .5, .9, 1], [0, a, m, b, 1.])\n"
    "    for i, s in enumerate(NYA):                                                # positivt spann: lognormal som för de gamla; annars rät linje mellan gränserna, aldrig under noll\n"
    "        m, a, b = AXEL[s][2]; g = np.random.default_rng(fro + 100 + i); F[s] = np.exp(np.log(m) + np.log(b / a) / (2 * 1.281552) * g.standard_normal(n)) if a > 0 else np.maximum(np.interp(g.random(n), [0, .1, .5, .9, 1], [a - (m - a) / 4, a, m, b, b + (b - m) / 4]), 0)\n"
    "    return F")

# 4. överskottsregeln på medianen
byt("eff['P1'] = np.where(villkor, 0., eff['P1'])\n",
    "eff['P1'] = np.where(villkor, 0., eff['P1'])\n"
    "    brutto, avdrag = {a: (kval[a] if a in KANDIDAT else eff[a]).copy() for a in NYA}, {}\n"
    "    for a in NYA:                                                              # i tabellens ordning: kanalens summa blir den största enskilda skattningen, inte summan av alla\n"
    "        avdrag[a] = sum((float(s.split('*')[1]) * np.nan_to_num(dos[s.split('*')[0]]) if '*' in s else np.max([np.nan_to_num(np.abs(eff[b])) for b in AXEL if AXEL[b][0] == s and AXEL[b][2]], 0) for s in NYA[a]), np.zeros(n)); (kval if a in KANDIDAT else eff)[a] = AXEL[a][1] * np.maximum(np.abs(brutto[a]) - avdrag[a], 0.)\n"
    "    for a in NOLL: eff[a] = np.where(dos[a] == 0, 0., np.nan)                  # noll dos ger noll effekt oavsett effektstorlek; utslag utan godkänt tal förblir UNKNOWN\n")

# 5. spann efter avdrag, och kandidaten hålls isär från en ny axel i samma tillstånd
byt("t, (m, p10, p90) = AXEL[a][1], AXEL[a][2]; bas = np.where(eff[a] == 0, 0., dos[a]); u, v = t * p10 * bas, t * p90 * bas;",
    "t, (m, p10, p90) = AXEL[a][1], AXEL[a][2]; bas = dos[a] if a in NYA else np.where(eff[a] == 0, 0., dos[a]); av = avdrag.get(a, 0.); u, v = (t * (p * bas if p < 0 else np.maximum(p * bas - av, 0.)) for p in (p10, p90)); fore = r['lo'], r['hi'];")
byt("r['klocka'][byt] = Z[a][3][byt]\n",
    "r['klocka'][byt] = Z[a][3][byt]\n"
    "            if a in KANDIDAT:\n"
    "                kl, kh = np.where(har, np.minimum(u, v), np.nan), np.where(har, np.maximum(u, v), np.nan); r['lo'], r['hi'] = fore\n"
    "                if 'keff' not in r: r['keff'], r['klo'], r['khi'], r['kax'] = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan), np.full(n, '', object)\n"
    "                b = har & (np.isnan(r['keff']) | (np.abs(np.nan_to_num(kval[a])) > np.abs(np.nan_to_num(r['keff'])))); r['keff'], r['klo'], r['khi'] = np.where(b, kval[a], r['keff']), np.where(b, kl, r['klo']), np.where(b, kh, r['khi']); r['kax'][b] = a\n"
    "            if a in NOLL:\n"
    "                z = (dos[a] == 0) & (np.isnan(r['eff']) | ((r['eff'] == 0) & np.isnan(r['lo'])))\n"
    "                for f in ('eff', 'lo', 'hi'): r[f] = np.where(z, 0., r[f])\n"
    "        for a in ax:                                                       # nollan gäller bara om inget annat mått på samma tillstånd slår ut\n"
    "            slar = np.nan_to_num(dos[a]) > 0 if a in UTAN else np.nan_to_num(kval[a]) != 0 if a in KANDIDAT and set(ax) & set(NYA) else np.zeros(n, bool); z = slar & ((r['eff'] == 0) | (np.isnan(r['eff']) & (np.nan_to_num(r['dos']) == 0)))   # saknar alla axlar tal visas den som slår ut\n"
    "            for f in ('eff', 'lo', 'hi'): r[f] = np.where(z, np.nan, r[f])\n"
    "            r['dos'] = np.where(z, dos[a], r['dos']); r['axel'][z] = a; r['kand'] = np.where(z, Z[a][1], r['kand']); r['slut'] = np.where(z, Z[a][2], r['slut']); r['klocka'][z] = Z[a][3][z]\n")
byt("        for a in ax:\n            if a in KANDIDAT: r['keff'] = kval[a]; r['klo'], r['khi'], r['lo'], r['hi'] = r['lo'], r['hi'], np.full(n, np.nan), np.full(n, np.nan)\n        st =", "        st =")
byt("if 'keff' in r: r['orsak'][~np.isnan(r['keff'])] = 'CONDITIONAL_CANDIDATE_NOT_RANKED'",
    "if 'keff' in r: r['orsak'][~np.isnan(r['keff']) & np.isnan(r['eff'])] = 'CONDITIONAL_CANDIDATE_NOT_RANKED'\n"
    "        for a in ax:\n"
    "            if a in UTAN: r['orsak'][np.isnan(r['eff']) & (r['axel'] == a) & (np.nan_to_num(dos[a]) > 0)] = UTAN[a]\n"
    "            if a in SKAL and 'kax' in r: r['orsak'][np.isnan(r['eff']) & (r['kax'] == a)] = SKAL[a]\n"
    "        r['brutto'], r['avdrag'] = np.full(n, np.nan), np.full(n, np.nan)\n"
    "        for a in ax:\n"
    "            if a in NYA:\n"
    "                b = r['axel'] == a; r['brutto'] = np.where(b, brutto[a], r['brutto']); r['avdrag'] = np.where(b, avdrag[a], r['avdrag']); z = b & (r['eff'] == 0) & (np.nan_to_num(brutto[a]) != 0); st[z] = 'CONDITIONAL_ZERO'; r['orsak'][z] = 'COUNTED_IN_' + '_AND_'.join(AXEL[s.split('*')[0]][0] if '*' in s else s for s in NYA[a])")

# 6. sannolikheten att vara störst: avdraget räknas i varje dragning
byt("M = np.column_stack([np.nan_to_num(np.where(eff[s] == 0, 0., dos[s])) for s in sx])", "M = np.column_stack([np.nan_to_num(dos[s] if s in NYA else np.where(eff[s] == 0, 0., dos[s])) for s in sx])")
byt("V[:, [sx.index(a) for a in KANDIDAT]] = 0.; m = V.max(1)",
    "V[:, [sx.index(a) for a in KANDIDAT]] = 0.\n"
    "        for a in NYA:\n"
    "            if NYA[a] and u[i][sx.index(a)] > 0: V[:, sx.index(a)] = np.maximum(V[:, sx.index(a)] - sum(float(s.split('*')[1]) * u[i][sx.index(s.split('*')[0])] if '*' in s else V[:, [j for j, b in enumerate(sx) if AXEL[b][0] == s]].max(1) for s in NYA[a]), 0.)\n"
    "        m = V.max(1)")

# 7. egna kolumner och datastatus för de nya
byt("    if KANDIDAT:\n        for f, g in (('keff',",
    "    if NYA:\n"
    "        ny = pd.Series(ax).isin(list(NYA) + list(UTAN)).values; rk = ny & (k('klocka') == 'rekonstruerad'); df.loc[rk, 'data_status'] = REK\n"
    "        for f, g in (('brutto', 'gross_effect_pp'), ('avdrag', 'channel_deduction_pp')): df[g] = np.round(k(f).astype(float), 4)\n"
    "        df['candidate_component'] = np.column_stack([B['R'][s].get('kax', np.full(n, '', object)) for s in ID]).ravel()\n"
    "    if KANDIDAT:\n        for f, g in (('keff',")

# 8. kontroller: fler speglade par, och överskottsregeln
byt("par = [('B', 'P1'), ('I', 'P4'), ('D', 'P6'), ('K', 'P5')];", "par = [('B', 'P1'), ('I', 'P4'), ('D', 'P6')] + ([] if 'P5' in NYA else [('K', 'P5')]) + [(a, b) for a, b in (('P2', 'P2N'), ('P7', 'P7N')) if a in AXEL and b in AXEL];")
byt("    fel = 0\n    for t in (", "    if NYA: K.append(('inget tillstånd kallas noll när ett annat mått på det slår ut', not any(((np.nan_to_num(B['dos'][a]) > 0) & (B['R'][AXEL[a][0]]['eff'] == 0)).any() for a in UTAN) and not ('candidate_effect_pp' in DF and ((DF.assoc_12m_pp == 0) & (DF.candidate_effect_pp.fillna(0) != 0) & DF.state_id.isin([AXEL[a][0] for a in NYA])).any())))\n"
    "    if NYA: K.append(('nettoeffekten är aldrig större än bruttot', all(bool((np.nan_to_num(np.abs(B['eff'][a])) <= np.nan_to_num(np.abs(B['brutto'][a])) + 1e-9).all()) for a in NYA)))\n    fel = 0\n    for t in (")
byt("return dict(dagar=dagar, R=R, E=E,", "return dict(brutto=brutto, avdrag=avdrag, dagar=dagar, R=R, E=E,")

# 9. inläsning
byt("X = pd.read_csv(inn + '/doser.csv', parse_dates=['fran', 'period_slut']); Y =",
    "X = pd.read_csv(inn + '/doser.csv', parse_dates=['fran', 'period_slut'])\n"
    "    if '--utan-nya' not in sys.argv: avfor(); las_nya(pd.read_csv(inn + '/nya_axlar.csv')); '--med-kandidater' in sys.argv or las_domar(json.load(open(inn + '/domar.json'))); X = pd.concat([X[~X.axel.isin(list(NYA) + list(UTAN))], pd.read_csv(inn + '/doser_nya.csv', parse_dates=['fran', 'period_slut'])], ignore_index=True)\n"
    "    Y =")

# 10. självtest för det nya
byt("    D = lang(B); ok += [('en rad per dag och ID',", '''    gamla, kvar = dict(AXEL), dict(ORSAK); las_nya(pd.DataFrame([dict(axel='J', state_id='J', tecken=-1, median=2., p10=1., p90=3., hogsta_alder_dagar=62, enhet='e', matomrade='USA', datastatus=REV, etikett='HARLEDD', avdrag='C', orsak=''), dict(axel='M', state_id='M', tecken=-1, median=1., p10=-.5, p90=2., hogsta_alder_dagar=62, enhet='e', matomrade='USA', datastatus=MRK, etikett='GROV', avdrag='C;J', orsak=''),
        dict(axel='P7', state_id='P+7', tecken=1, median=.6, p10=.3, p90=.9, hogsta_alder_dagar=62, enhet='e', matomrade='USA', datastatus=REV, etikett='PUBLICERAD', avdrag='', orsak=''), dict(axel='P7N', state_id='P+7', tecken=-1, median=.6, p10=.3, p90=.9, hogsta_alder_dagar=62, enhet='e', matomrade='USA', datastatus=REV, etikett='PUBLICERAD', avdrag='', orsak=''),
        dict(axel='GFIN', state_id='G-FIN', tecken=-1, median=.1, p10=0., p90=.2, hogsta_alder_dagar=62, enhet='e', matomrade='USA', datastatus=REV, etikett='PUBLICERAD', avdrag='', orsak=''), dict(axel='H', state_id='H', tecken=-1, median=np.nan, p10=np.nan, p90=np.nan, hogsta_alder_dagar=62, enhet='e', matomrade='USA', datastatus=REV, etikett='SAKNAS', avdrag='', orsak='INGET_TAL')]))
    X1 = x(*man('C', 1.), *man('J', 1.5), *man('M', 4., b='2011-01-01'), *man('M', 0., e='2010-12-31'), *man('P7', 1., e='2010-12-31'), *man('P7N', 0., e='2010-12-31'), *man('P7', 0., b='2011-01-01'), *man('P7N', 2., b='2011-01-01'), *man('G', 1.), *man('GFIN', 1.)); Q = bygg(X1, tom, q); a1, a2 = i('2010-06-01'), i('2011-06-01'); e = lambda s, d: Q['R'][s]['eff'][d]
    ok += [('överskottet: bara delen utöver C', abs(e('J', a1) + 1.3) < 1e-9 and abs(Q['R']['J']['lo'][a1] + 2.8) < 1e-9 and Q['R']['J']['hi'][a1] == 0), ('kedjan C, J, M: summan blir den största skattningen', abs(e('C', a2) + e('J', a2) + e('M', a2) + 4.) < 1e-9), ('två riktningar i samma tillstånd', abs(e('P+7', a1) - .6) < 1e-9 and abs(e('P+7', a2) + 1.2) < 1e-9)]
    ok += [('kandidaten ligger kvar vid sidan av den nya axeln', abs(e('G-FIN', a1) + .1) < 1e-9 and Q['R']['G-FIN']['keff'][a1] == -1.2 and Q['R']['G-FIN']['axel'][a1] == 'GFIN'), ('saknat tal: UNKNOWN med orsak', Q['R']['H']['status'][a1] == 'UNKNOWN' and Q['R']['H']['orsak'][a1] == 'INGET_TAL'), ('uppmätt noll är inte UNKNOWN', Q['R']['M']['status'][a1] == 'INACTIVE_BASELINE')]
    helt, lista = lang(Q), dagslista(Q); avfor(); Q24 = bygg(X1, tom, q); utan, lista24 = lang(Q24), dagslista(Q24); ID[:] = list(TILLSTAND)
    ok += [('N avfört: 24 rader per dag, och alla andra rader är oförändrade', len(utan) == len(q) * 24 and 'N' not in set(utan.state_id) and utan.equals(helt[helt.state_id != 'N'].reset_index(drop=True))), ('N avfört: dagslistan ändras bara i antalet utan underlag', lista24.drop(columns='n_unknown').equals(lista.drop(columns='n_unknown')) and (lista.n_unknown - lista24.n_unknown == 1).all())]
    X3 = x(*man('C', 1.), *man('J', .5), *man('M', 0.)); Q3 = bygg(X3, tom, q); ok += [('allt redan räknat i C: villkorad nolla med orsak', Q3['R']['J']['status'][a1] == 'CONDITIONAL_ZERO' and Q3['R']['J']['orsak'][a1] == 'COUNTED_IN_C' and Q3['R']['J']['brutto'][a1] == -1.), ('utan C räknas hela kanalen', abs(bygg(x(*man('J', .5)), tom, q)['R']['J']['eff'][a1] + 1.) < 1e-9)]
    ok += [('sannolikheterna summerar till ett även med de nya', abs(Q['p'][a2].sum() - 1) < 1e-9), ('de gamla påverkas inte', abs(Q['R']['C']['eff'][a1] - B['R']['C']['eff'][a1]) < 1e-12 and (Q['h3'] == bygg(X1[~X1.axel.isin(NYA)], tom, q)['h3']).all())]; W4 = lang(Q); ok += [('brutto och avdrag i långfilen', {'gross_effect_pp', 'channel_deduction_pp'} <= set(W4.columns))]
    NYA['J'] = ('C*0.5',); Q5 = bygg(x(*man('C', 1.), *man('J', 1.)), tom, q); ok += [('koefficientavdrag per enhet av en annan axels dos', abs(Q5['R']['J']['eff'][a1] + 1.5) < 1e-9 and abs(Q5['R']['J']['lo'][a1] + 2.5) < 1e-9 and abs(Q5['R']['J']['hi'][a1] + .5) < 1e-9 and abs(Q5['p'][a1].sum() - 1) < 1e-9)]
    NYA['J'] = ('C',); ok += [('spann med motsatt tecken: inget avdrag, annars överskottet', abs(Q['R']['M']['hi'][a2] - 2.) < 1e-9 and abs(Q['R']['M']['lo'][a2] + 5.) < 1e-9)]
    ok += [('en kandidat som slår ut gör att tillståndet inte kallas noll', (lambda R: R['status'][a1] == 'UNKNOWN' and R['orsak'][a1] == 'CONDITIONAL_CANDIDATE_NOT_RANKED' and R['axel'][a1] == 'G' and R['keff'][a1] == -1.2 and np.isnan(R['lo'][a1]))(bygg(x(*man('G', 1.), *man('GFIN', 0.)), tom, q)['R']['G-FIN'])), ('men noll när båda är noll', bygg(x(*man('G', 0.), *man('GFIN', 0.)), tom, q)['R']['G-FIN']['status'][a1] == 'INACTIVE_BASELINE')]
    try: las_domar([dict(axel='J', dom='STODD')]); fel = False
    except AssertionError: fel = True
    las_domar([dict(axel=a, dom='EJ STODD' if a in ('J', 'P7N') else 'EJ PROVBAR') for a in NYA]); Q6 = bygg(X1, tom, q); W6 = lang(Q6); w = W6[(W6.date == '2010-06-01') & (W6.state_id == 'J')].iloc[0]; KANDIDAT.difference_update({'J', 'P7N'})
    ok += [('saknad dom stoppar körningen', fel), ('ej stödd: kandidat med netto, utan rang och utan avräkning mot andra', w.status == 'UNKNOWN' and pd.isna(w.rank_among_rated) and w.unknown_or_zero_reason == 'CONDITIONAL_CANDIDATE_NOT_RANKED' and abs(w.candidate_effect_pp + 1.3) < 1e-9 and w.candidate_component == 'J' and abs(Q6['R']['M']['eff'][a2] + 2.3) < 1e-9 and Q6['p'][a2, j('J')] == 0 and abs(Q6['p'][a2].sum() - 1) < 1e-9)]
    ok += [('kandidat i ena riktningen: den andra behåller tal och spann', abs(Q6['R']['P+7']['eff'][a1] - .6) < 1e-9 and abs(Q6['R']['P+7']['hi'][a1] - .9) < 1e-9 and Q6['R']['P+7']['status'][a2] == 'UNKNOWN' and abs(Q6['R']['P+7']['keff'][a2] + 1.2) < 1e-9 and abs(Q6['R']['P+7']['klo'][a2] + 1.8) < 1e-9)]
    las_nya(pd.DataFrame([dict(axel='P2', state_id='P+2', tecken=1, median=np.nan, p10=np.nan, p90=np.nan, hogsta_alder_dagar=62, enhet='e', matomrade='USA', datastatus=REK, etikett='SAKNAS', avdrag='', orsak='TAL_SAKNAS_UPPAT'), dict(axel='P2N', state_id='P+2', tecken=-1, median=.03, p10=0., p90=.08, hogsta_alder_dagar=62, enhet='e', matomrade='USA', datastatus=REK, etikett='GROV', avdrag='D;F', orsak='')]))
    Q7 = bygg(x(*man('P2', 2., e='2010-12-31'), *man('P2N', 0., e='2010-12-31'), *man('P2', 0., b='2011-01-01', e='2011-12-31'), *man('P2N', 0., b='2011-01-01', e='2011-12-31'), *man('P2', 0., b='2012-01-01'), *man('P2N', 100., b='2012-01-01'), *man('D', 2.), *man('F', 1.)), tom, q); r7 = Q7['R']['P+2']; a3 = i('2012-06-01')
    ok += [('riktning utan tal: UNKNOWN med orsak och synlig dos, inte noll', r7['status'][a1] == 'UNKNOWN' and r7['orsak'][a1] == 'TAL_SAKNAS_UPPAT' and r7['dos'][a1] == 2. and r7['axel'][a1] == 'P2'), ('uppmätt noll åt båda håll är nolläge', r7['status'][a2] == 'INACTIVE_BASELINE'), ('flera avdrag läggs ihop', abs(r7['eff'][a3] + 2.2) < 1e-9 and abs(r7['lo'][a3] + 7.2) < 1e-9 and r7['hi'][a3] == 0)]
    AXEL.clear(); AXEL.update(gamla); ORSAK.clear(); ORSAK.update(kvar); NYA.clear(); UTAN.clear(); KANDIDAT.clear(); KANDIDAT.add('G'); las_nya(pd.DataFrame([dict(axel='PSTOP', state_id='P', tecken=-1, median=np.nan, p10=np.nan, p90=np.nan, hogsta_alder_dagar=4000, enhet='e', matomrade='USA', datastatus=MRK, etikett='SAKNAS', avdrag='', orsak='FOR_LITET', villkorad=0, noll_galler=1), dict(axel='VARD', state_id='G', tecken=-1, median=.5, p10=-1., p90=2., hogsta_alder_dagar=4000, enhet='e', matomrade='USA', datastatus=REV, etikett='GROV', avdrag='L', orsak='TECKNET_OKLART', villkorad=1, noll_galler=1),
        dict(axel='M', state_id='M', tecken=-1, median=np.nan, p10=np.nan, p90=np.nan, hogsta_alder_dagar=4000, enhet='e', matomrade='USA', datastatus=MRK, etikett='SAKNAS', avdrag='', orsak='INGET_TAL', villkorad=0, noll_galler=0), dict(axel='H', state_id='H', tecken=-1, median=.7, p10=.2, p90=1.5, hogsta_alder_dagar=4000, enhet='e', matomrade='USA', datastatus=REK, etikett='GROV', avdrag='', orsak='', orsak_tom='FOR_KORT_SERIE', villkorad=0, noll_galler=0)]))
    X8 = x(*man('PSTOP', 0., e='2010-12-31'), *man('PSTOP', 1., b='2011-01-01'), *man('VARD', 0., e='2010-12-31'), *man('VARD', 2., b='2011-01-01'), *man('M', 0.), *man('H', np.nan, e='2010-12-31'), *man('H', 1., b='2011-01-01')); las_domar([dict(axel='VARD', dom='EJ PROVBAR'), dict(axel='H', dom='EJ PROVBAR')]); Q8 = bygg(X8, tom, q); T = lambda s, d: tuple(Q8['R'][s][f][d] for f in ('status', 'eff', 'lo', 'hi', 'orsak')); W8 = lang(Q8); g = W8[(W8.date == '2011-06-01') & (W8.state_id == 'G')].iloc[0]; K8 = kontroller(Q8, W8, dagslista(Q8), X8, tom)
    ok += [('uppmätt inaktivt tillstånd är noll även utan effekttal', T('P', a1) == ('INACTIVE_BASELINE', 0., 0., 0., '') and T('P', a2)[0] == 'UNKNOWN' and T('P', a2)[4] == 'FOR_LITET' and np.isnan(T('P', a2)[1])), ('utan godkänd nolla förblir tillståndet UNKNOWN', T('M', a1)[0] == 'UNKNOWN' and T('M', a1)[4] == 'INGET_TAL')]
    ok += [('kandidat med oklart tecken: noll när den är inaktiv, annars UNKNOWN med eget skäl och spann åt båda håll', T('G', a1)[:4] == ('INACTIVE_BASELINE', 0., 0., 0.) and T('G', a2)[0] == 'UNKNOWN' and T('G', a2)[4] == 'TECKNET_OKLART' and (g.candidate_effect_pp, g.candidate_low_pp, g.candidate_high_pp, g.candidate_component) == (-1., -4., 2., 'VARD') and pd.isna(g.rank_among_rated) and pd.isna(g.assoc_12m_pp)), ('grovt tal som inte går att pröva rangordnas med sin etikett, och saknad dos får sin egen orsak', T('H', a2)[:2] == ('RATED', -.7) and T('H', a1)[0] == 'UNKNOWN' and T('H', a1)[4] == 'FOR_KORT_SERIE' and W8[(W8.date == '2011-06-01') & (W8.state_id == 'H')].effect_label.iloc[0] == 'DOSE_X_ROUGH_ESTIMATE')]
    ok += [('motorns kontroller gäller även här', all(v for n_, v in K8 if n_.startswith(('inget tillstånd', 'nettoeffekten', 'UNKNOWN har', 'nolläge', 'inget värde', 'aldrig båda'))))]
    X9 = X8.copy(); X9.loc[X9.fran > pd.Timestamp('2011-06-01'), 'dos'] = 7.; Q9 = bygg(X9, tom, q); z = q.get_loc(pd.Timestamp('2011-06-01')) + 1; ok += [('ändrade framtida doser ändrar ingen dag före, men dagarna efter', np.array_equal(Q9['E'][:z], Q8['E'][:z], equal_nan=True) and (Q9['rang'][:z] == Q8['rang'][:z]).all() and not np.array_equal(Q9['E'][z + 40:], Q8['E'][z + 40:], equal_nan=True))]
    KANDIDAT.clear(); KANDIDAT.add('G'); SKAL.clear(); NOLL.clear()
    AXEL.clear(); AXEL.update(gamla); ORSAK.clear(); ORSAK.update(kvar); NYA.clear(); UTAN.clear()
    las_nya(pd.DataFrame([dict(axel=a, state_id='P+2', tecken=t, median=np.nan, p10=np.nan, p90=np.nan, hogsta_alder_dagar=4000, enhet='e', matomrade='USA', datastatus=REK, etikett='SAKNAS', avdrag='', orsak=o, villkorad=0, noll_galler=0) for a, t, o in (('P2', 1, 'UPPAT'), ('P2N', -1, 'NEDAT'))]))
    T = pd.Timestamp; QA = bygg(x(*man('P2', 0., e='2010-12-31'), *man('P2N', 3., e='2010-12-31'), *man('P2', 2., b='2011-01-01'), *man('P2N', 0., b='2011-01-01')), tom, q); W10 = lang(QA); rA = lambda d: tuple(W10[(W10.date == d) & (W10.state_id == 'P+2')].iloc[0][['status', 'dose_component', 'dose', 'unknown_or_zero_reason']])
    ok += [('två riktningar utan tal: raden visar den som slår ut, med rätt dos och skäl', rA('2010-06-01') == ('UNKNOWN', 'P2N', 3., 'NEDAT') and rA('2011-06-01') == ('UNKNOWN', 'P2', 2., 'UPPAT'))]
    AXEL.clear(); AXEL.update(gamla); ORSAK.clear(); ORSAK.update(kvar); NYA.clear(); UTAN.clear()
    D = lang(B); ok += [('en rad per dag och ID',''')
open(sys.argv[2], 'w', encoding='utf-8').write(src); print(hashlib.sha256(src.encode()).hexdigest(), sys.argv[2])
