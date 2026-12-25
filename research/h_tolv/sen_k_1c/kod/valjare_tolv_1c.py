"""H-TOLV-1c, skugga (CLAUDE-CODE, fenomensessionen, 2026-12-25): motorn i H-TOLV-1 med K från väljaren v1.5. Med --utan-nya blir utfilerna identiska med v1.5.
H-TOLV-1, kandidat (CLAUDE-CODE, fenomensessionen, 2026-12-24). Ändring mot motorn i v1.4 (valjare_v1_3.py, sha256 f7aad3e66b6d3d2b): underlag för de tolv tillstånd som saknade rang läses ur nya_axlar.csv och doser_nya.csv, och fenomenprovets domar ur domar.json.
N är avfört ur den aktiva listan enligt ägarbeslutet Q-STATE-N-REMOVE-20261224: 24 rader per dag. Med --utan-nya återskapas de frysta 25 raderna.
De tretton tillstånd som redan hade rang får exakt samma dos, effekt, spann och status som i v1.4. Överskottsregeln: ett nytt tillstånd får bara den del av effekten som överstiger det som redan räknats i samma kanal. Med --utan-nya blir utfilerna identiska med v1.4.
v1.3: Enda ändringen mot v1.2 (sha256 3933685f361a39f7): dagar som vilar på konsumentprisindex för oktober 2025, som aldrig publicerades, får en egen datastatus. Dosfilen för v1.3 har en lucka där i stället för ett ifyllt tal (lucka_v1.py). Ändringen i v1.2 mot v1.1: ChatGPT:s beslut i V057 att G-FIN är en villkorad kandidat. Den mäts och behåller sitt tal i candidate_effect_pp, men rangordnas inte och påverkar inget annat tillstånd. Med --med-kandidater blir utfilerna identiska med v1.1. Dagserie 1970-01-01 till 2026-12-24 för alla 25 tillstånds-ID: styrka 0-100, effekt på USA:s BNP med tecken, osäkerhet, rang och klocka.
Effekt = dos (det som var känt den dagen) x publicerad effektstorlek, procentenheter av real BNP på fyra kvartal. Saknas data eller effektstorlek: UNKNOWN, aldrig noll.
python3 -I valjare_tolv_v1.py selftest | dag <katalog med doser.csv, styrkor.csv, nya_axlar.csv, doser_nya.csv och domar.json> <utkatalog> [--med-kandidater] [--utan-nya]   Fristående: bara numpy och pandas. Reviderade data inlagda när de var publicerade, INTE realtidsårgångar."""
import sys, os, json
import numpy as np, pandas as pd
FRAN, TILL, D1 = pd.Timestamp('1970-01-01'), pd.Timestamp('2026-12-24'), pd.Timedelta(days=1)
E0, DRAG, KRISGRANS, KPIGRANS = .5, 2000, .5, 4.
TILLSTAND = {'A': 'Pandemi', 'B': 'Åtstramning och inflation', 'C': 'Bank- och kreditkris', 'D': 'Geopolitisk konflikt', 'E': 'Stats- och valutakris', 'F': 'Tullar och handelshinder', 'G': 'Övervärdering', 'G-FIN': 'Överinvestering',
             'H': 'Störning i marknadens funktion', 'I': 'Energichock', 'J': 'Lokal bankkris', 'K': 'Skuldberg', 'L': 'Efterfrågechock', 'M': 'Belåning och kort finansiering', 'N': 'Bedrägeri', 'O': 'Naturkatastrof', 'P': 'Marknadsstopp',
             'P+1': 'Lättare penningpolitik', 'P+2': 'Starkare institutioner', 'P+3': 'Ny teknik och produktivitet', 'P+4': 'Billigare energi', 'P+5': 'Friskare balansräkningar', 'P+6': 'Avspänning', 'P+7': 'Växande arbetskraft', 'P+8': 'Flaskhalsar löses upp'}
ID = list(TILLSTAND)
AVFORD = {'N': 'Q-STATE-N-REMOVE-20261224'}                                     # ägarbeslut 24 december 2026: borttaget ur den aktiva listan, frysta resultat rörs inte
KANAL = dict(zip(ID, ['CH_BIO_PANDEMIC', 'CH_MONETARY_RATE', 'CH_CREDIT_FUNDING'] + ['CH_FISCAL_GEO_POLICY'] * 3 + ['CH_REAL_DEMAND_CAPEX'] * 2 + ['CH_LABOR_EXEC_STRUCT', 'CH_SUPPLY_COMMODITY', 'CH_CREDIT_FUNDING', 'CH_CREDIT_FUNDING', 'CH_REAL_DEMAND_CAPEX', 'CH_CREDIT_FUNDING',
             'CH_LABOR_EXEC_STRUCT', 'CH_SUPPLY_COMMODITY', 'CH_LABOR_EXEC_STRUCT', 'CH_MONETARY_RATE', 'CH_FISCAL_GEO_POLICY', 'CH_REAL_DEMAND_CAPEX', 'CH_SUPPLY_COMMODITY', 'CH_CREDIT_FUNDING', 'CH_FISCAL_GEO_POLICY', 'CH_LABOR_EXEC_STRUCT', 'CH_LABOR_EXEC_STRUCT']))
# axel: ID, tecken, effekt per enhet (median, 10 %, 90 %), högsta ålder i dagar sedan värdet blev känt, enhet, mätområde, datastatus, etikett
L_, S_, H_, O_ = 'DOSE_X_PUBLISHED_MULTIPLIER', 'DOSE_X_PUBLISHED_MULTIPLIER_MIRRORED_POLE', 'DOSE_X_DERIVED_NET_MULTIPLIER', 'DOSE_X_OWN_PANEL_MULTIPLIER_42_COUNTRIES_EX_USA'
REV, MRK, REK = 'REVISED_EXPOST_PUBLICATION_LAG', 'MARKET_AND_CPI_UNREVISED', 'RECONSTRUCTED_EXPOST'
AXEL = {'A': ('A', -1, (.065, .04, .07), None, 'styrka 0-100, vägd med sannolikheten tills utbrottet är bekräftat', 'Världen', REK, 'STRENGTH_X_OWN_SCALE'),
        'B': ('B', -1, (.4, .2, 1.), 62, 'procentenheter real ettårsränta över både 24-månadersbotten och tioårssnittet', 'USA', MRK, L_),
        'P1': ('P+1', 1, (.4, .2, 1.), 62, 'procentenheter real ettårsränta under både 24-månaderstoppen och tioårssnittet', 'USA', MRK, S_),
        'C': ('C', -1, (1.7, 1., 3.), 62, 'procentenheter kreditriskpremie (EBP) över noll', 'USA', REK, L_),
        'G': ('G-FIN', -1, (1.2, 1., 1.5), 184, 'procent av BNP, fall i ett uppblåst investeringsslag', 'USA', REV, L_),
        'I': ('I', -1, (.75, .3, 2.), 184, 'procent av BNP, dyrare energi för hushållen', 'USA', REV, L_),
        'P4': ('P+4', 1, (.1, 0., .7), 184, 'procent av BNP, billigare energi för hushållen', 'USA', REV, H_),
        'F': ('F', -1, (.5, .25, 1.5), None, 'procent av BNP, nya tullar', 'USA', REV, L_),
        'D': ('D', -1, (.15, .05, .3), 62, 'standardavvikelser geopolitisk risk (GPR) över tioårssnittet', 'Världen, amerikansk press', REK, L_),
        'P6': ('P+6', 1, (.15, .05, .3), 62, 'standardavvikelser geopolitisk risk (GPR) under tioårssnittet', 'Världen, amerikansk press', REK, S_),
        'L': ('L', -1, (.85, .7, 1.), 184, 'procent av BNP, lageravveckling efter överlager', 'USA', REV, L_),
        'K': ('K', -1, (.153, .076, .191), 184, 'procentenheter av BNP, hushållens skuldökning på tre år, medel av perioder som slutade 1, 2 och 3 år tidigare', 'USA', REV, O_),
        'P5': ('P+5', 1, None, 184, 'procentenheter av BNP, hushållens skuldminskning på tre år', 'USA', REV, None),
        'E1': ('E', -1, (1., .5, 1.5), 184, 'procent av BNP, budgetåtstramning när räntebördan är hög', 'USA', REV, L_),
        'E2': ('E', -1, (.065, .03, .10), 62, 'procent, dollarns uppgång på tolv månader', 'USA mot omvärlden', REV, L_),
        'O': ('O', -1, (.3, .1, .6), 184, 'procent av BNP, katastrofförluster på fyra kvartal', 'USA', REV, L_)}
SKAL, NOLL = {}, set()                                                         # SKAL: axel som bara är kandidat -> orsak. NOLL: axel vars dos noll är en uppmätt nolla även när effekttalet saknas eller bara är kandidat
NYA, UTAN = {}, {}                                                             # ny axel -> avdrag för samma kanal: 'C' = tillståndets hela effekt, 'C*0.56' = 0,56 per enhet av axeln C:s dos. UTAN: axel med dos men utan försvarbart tal -> orsak
BEVIS = {'PUBLICERAD': 'DOSE_X_PUBLISHED_MULTIPLIER', 'HARLEDD': 'DOSE_X_DERIVED_MULTIPLIER', 'GROV': 'DOSE_X_ROUGH_ESTIMATE'}
KANDIDAT = {'G'}                                                               # villkorade axlar: räknas fram men rangordnas inte
TOLV = ['A', 'B', 'C', 'G', 'I', 'F', 'D', 'L', 'K', 'E1', 'E2', 'O']          # ordningen i H-DOMINANS-3, styr slumptalen
ORSAK = {'G': 'EFFECT_SIZE_NOT_AVAILABLE', 'H': 'EFFECT_SIZE_NOT_AVAILABLE', 'J': 'NOT_MEASURED_HERE', 'M': 'SHARED_CHANNEL_WITH_C_NOT_COUNTED_TWICE', 'N': 'EVENT_FLAG_NOT_A_STATE', 'P': 'EVENT_FLAG_NOT_A_STATE',
         'P+2': 'EFFECT_SIZE_NOT_AVAILABLE', 'P+3': 'NOT_MEASURED_HERE', 'P+5': 'EFFECT_SIZE_NOT_AVAILABLE', 'P+7': 'NOT_MEASURED_HERE', 'P+8': 'EFFECT_SIZE_NOT_AVAILABLE'}
STYRKA = {'B': ['B2', 'B3'], 'E': ['E1', 'E2'], 'G': ['CAPE'], 'O': ['O_EXP'], **{s: [s] for s in ('D', 'F', 'G-FIN', 'H', 'I', 'L', 'M', 'P+1', 'P+2', 'P+4', 'P+6', 'P+8')}}
SPECIALIST = {'A': 'Pandemi*', 'B': 'Ränta*', 'C': 'Bank*, Kort kredit*', 'D': 'Oljestopp*', 'E': 'Statsskuld, Valuta', 'F': 'Handel', 'G': 'Värdering', 'G-FIN': 'Order*, Investering', 'H': 'Struktur', 'I': 'Oljestopp*, Energi', 'J': 'Bank*', 'K': 'Skuld*', 'L': 'Efterfrågan',
              'M': 'Belåning*, Kort kredit*', 'N': 'Bedrägeri', 'O': 'Katastrof', 'P': 'saknas', 'P+1': 'Ränta* (köpsidan)', 'P+2': 'Långsamma', 'P+3': 'saknas', 'P+4': 'Energi (köpsidan)', 'P+5': 'Skuld* (köpsidan)', 'P+6': 'Oljestopp* (köpsidan)', 'P+7': 'Långsamma', 'P+8': 'Långsamma'}   # * = ligger i exitlagret


def avfor():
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


def steg(x, dagar, alder=None):
    """Senast kända värde varje dag, dess kända-datum och periodslut. Saknat eller för gammalt värde blir NaN."""
    x = x.sort_values('fran', kind='stable'); k = np.asarray(x.fran, 'datetime64[ns]'); d = np.asarray(dagar, 'datetime64[ns]'); i = np.searchsorted(k, d, side='right') - 1; j = np.maximum(i, 0)
    v = np.where(i >= 0, x.dos.values[j], np.nan) if len(x) else np.full(len(d), np.nan)
    if not len(x): return v, np.full(len(d), np.datetime64('NaT')), np.full(len(d), np.datetime64('NaT')), np.full(len(d), '')
    if alder: v = np.where((d - k[j]) > np.timedelta64(alder, 'D'), np.nan, v)
    ok = ~np.isnan(v); nat = np.datetime64('NaT'); return v, np.where(ok, k[j], nat), np.where(ok, np.asarray(x.period_slut, 'datetime64[ns]')[j], nat), np.where(ok, x.klocka.values[j].astype(str), '')


def faktorer(n=DRAG, fro=1224):
    """Effekt per enhet, n dragningar per axel. Samma slumptal som H-DOMINANS-3 för de tolv; motpolerna delar sin axels dragning; P4 dras ur sina tre angivna procentgränser."""
    r = np.random.default_rng(fro); F = {s: np.exp(np.log(AXEL[s][2][0]) + np.log(AXEL[s][2][2] / AXEL[s][2][1]) / (2 * 1.281552) * r.standard_normal(n)) for s in TOLV}
    m, a, b = AXEL['P4'][2]; F['P1'], F['P6'] = F['B'], F['D']; F['P4'] = np.interp(np.random.default_rng(fro + 1).random(n), [0, .1, .5, .9, 1], [0, a, m, b, 1.])
    for i, s in enumerate(NYA):                                                # positivt spann: lognormal som för de gamla; annars rät linje mellan gränserna, aldrig under noll
        m, a, b = AXEL[s][2]; g = np.random.default_rng(fro + 100 + i); F[s] = np.exp(np.log(m) + np.log(b / a) / (2 * 1.281552) * g.standard_normal(n)) if a > 0 else np.maximum(np.interp(g.random(n), [0, .1, .5, .9, 1], [a - (m - a) / 4, a, m, b, b + (b - m) / 4]), 0)
    return F


def bygg(X, Y, dagar):
    """X: doser (axel, fran, dos, period_slut, klocka). Y: styrkor (state_id, delmatt, fran, styrka). Ger allt per dag."""
    n = len(dagar); Z = {s: steg(X[X.axel == s], dagar, AXEL[s][3] if s in AXEL else (62 if s == 'KPI12' else None)) for s in list(AXEL) + ['KPI12', 'A_MAX', 'A_STYRKA']}
    dos = {s: Z[s][0].copy() for s in AXEL}; eff = {s: AXEL[s][1] * AXEL[s][2][0] * dos[s] for s in AXEL if AXEL[s][2]}; kval = {a: eff[a] for a in KANDIDAT}; eff.update({a: np.full(n, np.nan) for a in KANDIDAT})
    # P+1 räknas bara när inflationen är förankrad och ingen kris (A, C, G-FIN, L) sänker BNP minst 0,5
    kris = np.nanmax(np.vstack([np.nan_to_num(-eff[s]) for s in ('A', 'C', 'G', 'L')]), 0) >= KRISGRANS; oank = ~(Z['KPI12'][0] < KPIGRANS); villkor = (np.nan_to_num(dos['P1']) > 0) & (kris | oank); eff['P1'] = np.where(villkor, 0., eff['P1'])
    brutto, avdrag = {a: (kval[a] if a in KANDIDAT else eff[a]).copy() for a in NYA}, {}
    for a in NYA:                                                              # i tabellens ordning: kanalens summa blir den största enskilda skattningen, inte summan av alla
        avdrag[a] = sum((float(s.split('*')[1]) * np.nan_to_num(dos[s.split('*')[0]]) if '*' in s else np.max([np.nan_to_num(np.abs(eff[b])) for b in AXEL if AXEL[b][0] == s and AXEL[b][2]], 0) for s in NYA[a]), np.zeros(n)); (kval if a in KANDIDAT else eff)[a] = AXEL[a][1] * np.maximum(np.abs(brutto[a]) - avdrag[a], 0.)
    for a in NOLL: eff[a] = np.where(dos[a] == 0, 0., np.nan)                  # noll dos ger noll effekt oavsett effektstorlek; utslag utan godkänt tal förblir UNKNOWN
    amax = np.nan_to_num(Z['A_MAX'][0]) == 1; R = {}
    for s in ID:
        ax = [a for a in AXEL if AXEL[a][0] == s]; r = dict(eff=np.full(n, np.nan), lo=np.full(n, np.nan), hi=np.full(n, np.nan), dos=np.full(n, np.nan), axel=np.full(n, '', object), kand=np.full(n, np.datetime64('NaT'), 'datetime64[ns]'), slut=np.full(n, np.datetime64('NaT'), 'datetime64[ns]'), klocka=np.full(n, '', object))
        for a in ax:
            har = ~np.isnan(dos[a]); r['dos'] = np.where(har & np.isnan(r['dos']), dos[a], r['dos']); byt = har & (r['axel'] == '')
            if AXEL[a][2]:
                byt = har & (np.isnan(r['eff']) | (np.abs(np.nan_to_num(eff[a])) > np.abs(np.nan_to_num(r['eff'])))); t, (m, p10, p90) = AXEL[a][1], AXEL[a][2]; bas = dos[a] if a in NYA else np.where(eff[a] == 0, 0., dos[a]); av = avdrag.get(a, 0.); u, v = (t * (p * bas if p < 0 else np.maximum(p * bas - av, 0.)) for p in (p10, p90)); fore = r['lo'], r['hi']; r['eff'] = np.where(byt, eff[a], r['eff']); r['lo'] = np.where(byt, np.minimum(u, v), r['lo']); r['hi'] = np.where(byt, np.maximum(u, v), r['hi'])
            r['dos'] = np.where(byt, dos[a], r['dos']); r['axel'][byt] = a; r['kand'] = np.where(byt, Z[a][1], r['kand']); r['slut'] = np.where(byt, Z[a][2], r['slut']); r['klocka'][byt] = Z[a][3][byt]
            if a in KANDIDAT:
                kl, kh = np.where(har, np.minimum(u, v), np.nan), np.where(har, np.maximum(u, v), np.nan); r['lo'], r['hi'] = fore
                if 'keff' not in r: r['keff'], r['klo'], r['khi'], r['kax'] = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan), np.full(n, '', object)
                b = har & (np.isnan(r['keff']) | (np.abs(np.nan_to_num(kval[a])) > np.abs(np.nan_to_num(r['keff'])))); r['keff'], r['klo'], r['khi'] = np.where(b, kval[a], r['keff']), np.where(b, kl, r['klo']), np.where(b, kh, r['khi']); r['kax'][b] = a
            if a in NOLL:
                z = (dos[a] == 0) & (np.isnan(r['eff']) | ((r['eff'] == 0) & np.isnan(r['lo'])))
                for f in ('eff', 'lo', 'hi'): r[f] = np.where(z, 0., r[f])
        for a in ax:                                                       # nollan gäller bara om inget annat mått på samma tillstånd slår ut
            slar = np.nan_to_num(dos[a]) > 0 if a in UTAN else np.nan_to_num(kval[a]) != 0 if a in KANDIDAT and set(ax) & set(NYA) else np.zeros(n, bool); z = slar & ((r['eff'] == 0) | (np.isnan(r['eff']) & (np.nan_to_num(r['dos']) == 0)))   # saknar alla axlar tal visas den som slår ut
            for f in ('eff', 'lo', 'hi'): r[f] = np.where(z, np.nan, r[f])
            r['dos'] = np.where(z, dos[a], r['dos']); r['axel'][z] = a; r['kand'] = np.where(z, Z[a][1], r['kand']); r['slut'] = np.where(z, Z[a][2], r['slut']); r['klocka'][z] = Z[a][3][z]
        if s == 'A':                                                     # obekräftat larm: allt från ingenting till full styrka är möjligt
            ob = (np.nan_to_num(dos['A']) > 0) & (dos['A'] < np.nan_to_num(Z['A_STYRKA'][0]) - 1e-9); r['lo'] = np.where(ob, -AXEL['A'][2][2] * Z['A_STYRKA'][0], r['lo']); r['hi'] = np.where(ob, 0., r['hi'])
        st = np.where(np.isnan(r['eff']), 'UNKNOWN', np.where(r['eff'] == 0, 'INACTIVE_BASELINE', 'RATED')).astype(object); r['orsak'] = np.where(np.isnan(r['eff']), ORSAK.get(s, 'NO_DATA_YET_OR_TOO_OLD'), '').astype(object)
        if 'keff' in r: r['orsak'][~np.isnan(r['keff']) & np.isnan(r['eff'])] = 'CONDITIONAL_CANDIDATE_NOT_RANKED'
        for a in ax:
            if a in UTAN: r['orsak'][np.isnan(r['eff']) & (r['axel'] == a) & (np.nan_to_num(dos[a]) > 0)] = UTAN[a]
            if a in SKAL and 'kax' in r: r['orsak'][np.isnan(r['eff']) & (r['kax'] == a)] = SKAL[a]
        r['brutto'], r['avdrag'] = np.full(n, np.nan), np.full(n, np.nan)
        for a in ax:
            if a in NYA:
                b = r['axel'] == a; r['brutto'] = np.where(b, brutto[a], r['brutto']); r['avdrag'] = np.where(b, avdrag[a], r['avdrag']); z = b & (r['eff'] == 0) & (np.nan_to_num(brutto[a]) != 0); st[z] = 'CONDITIONAL_ZERO'; r['orsak'][z] = 'COUNTED_IN_' + '_AND_'.join(AXEL[s.split('*')[0]][0] if '*' in s else s for s in NYA[a])
        if s == 'P+1': st[villkor] = 'CONDITIONAL_ZERO'; r['orsak'][villkor & kris] = 'EASING_DURING_ACUTE_CRISIS'; r['orsak'][villkor & ~kris] = 'INFLATION_NOT_ANCHORED'
        if s == 'A': r['orsak'][np.isnan(r['eff'])] = 'OUTBREAKS_NOT_CODED_BEFORE_2003'
        r['status'] = st; q = [steg(Y[(Y.state_id == s) & (Y.delmatt == d)].rename(columns={'styrka': 'dos'}).assign(period_slut=lambda t: t.fran, klocka='styrka'), dagar, 184) for d in STYRKA.get(s, [])]
        r['styrka'] = np.full(n, np.nan); r['sdel'] = np.full(n, '', object); r['skand'] = np.full(n, np.datetime64('NaT'), 'datetime64[ns]')
        for d, w in zip(STYRKA.get(s, []), q):
            b = ~np.isnan(w[0]) & (np.isnan(r['styrka']) | (w[0] > np.nan_to_num(r['styrka'], nan=-1))); r['styrka'] = np.where(b, w[0], r['styrka']); r['sdel'][b] = d; r['skand'] = np.where(b, w[1], r['skand'])
        if s == 'A': r['styrka'], r['skand'] = Z['A_STYRKA'][0].copy(), Z['A_STYRKA'][1]; r['sdel'][~np.isnan(r['styrka'])] = 'A_V2'
        R[s] = r
    E = np.abs(np.column_stack([R[s]['eff'] for s in ID])); G = np.where(np.isnan(E) | (E <= 0), -1., E); ord_ = np.argsort(-G, 1, kind='stable'); ren = np.zeros_like(ord_); np.put_along_axis(ren, ord_, np.arange(1, len(ID) + 1)[None], 1); ren = np.where(G > 0, ren, 0)
    G2 = G.copy(); a = ID.index('A'); G2[amax & (G[:, a] > 0), a] = 1e9; o2 = np.argsort(-G2, 1, kind='stable'); rang = np.zeros_like(o2); np.put_along_axis(rang, o2, np.arange(1, len(ID) + 1)[None], 1); rang = np.where(G > 0, rang, 0)
    # sannolikhet att vara störst, ur osäkerheten i effektstorlekarna; och H-DOMINANS-3 oförändrad (tolv skadliga)
    F = faktorer(); sx = [s for s in AXEL if AXEL[s][2]]; M = np.column_stack([np.nan_to_num(dos[s] if s in NYA else np.where(eff[s] == 0, 0., dos[s])) for s in sx]); u, inv = np.unique(M.round(6), axis=0, return_inverse=True); inv = np.asarray(inv).ravel(); FM = np.stack([F[s] for s in sx], 1); PS = np.zeros((len(u), len(ID))); PN = np.zeros(len(u)); H3 = np.empty(len(u), object); t = [sx.index(s) for s in TOLV]; il = [ID.index(AXEL[s][0]) for s in sx]
    for i in range(len(u)):
        W = u[i] * FM; V = W.copy(); V[:, [sx.index(a) for a in KANDIDAT]] = 0.
        for a in NYA:
            if NYA[a] and u[i][sx.index(a)] > 0: V[:, sx.index(a)] = np.maximum(V[:, sx.index(a)] - sum(float(s.split('*')[1]) * u[i][sx.index(s.split('*')[0])] if '*' in s else V[:, [j for j, b in enumerate(sx) if AXEL[b][0] == s]].max(1) for s in NYA[a]), 0.)
        m = V.max(1); b = np.bincount(V.argmax(1)[m > 0], minlength=len(sx)); np.add.at(PS[i], il, b / DRAG); PN[i] = (m < E0).mean(); w = W[:, t]; mm = w.max(1); p = np.bincount(w.argmax(1)[mm >= E0], minlength=len(t)) / DRAG; H3[i] = 'NORMAL' if (mm < E0).mean() >= p.max() else TOLV[int(p.argmax())]
    return dict(brutto=brutto, avdrag=avdrag, dagar=dagar, R=R, E=E, rang=rang, ren=ren, p=PS[inv], pn=PN[inv], h3=H3[inv], amax=amax, dos=dos, eff=eff, Z=Z)


def lang(B):
    """520 300 rader, en per dag och ID, samma kolumnnamn som Groks V1.1 där innehållet är detsamma."""
    d = np.repeat(B['dagar'].strftime('%Y-%m-%d').values, len(ID)); n = len(B['dagar']); k = lambda f: np.column_stack([B['R'][s][f] for s in ID]).ravel(); dat = lambda f: pd.Series(k(f)).dt.strftime('%Y-%m-%d').values; ax = k('axel'); c = lambda j: np.array([AXEL[a][j] if a else None for a in ax], object); e = k('eff')
    df = pd.DataFrame(dict(date=d, state_id=np.tile(ID, n), channel=np.tile([KANAL[s] for s in ID], n), status=k('status'), unknown_or_zero_reason=k('orsak'), geography=c(5), strength_0_100=np.round(k('styrka').astype(float), 1), strength_component=k('sdel'), strength_known_from=dat('skand'), dose=np.round(k('dos').astype(float), 4), dose_component=ax, dose_unit_id=ax,
                           beta=np.array([AXEL[a][2][0] if a and AXEL[a][2] else np.nan for a in ax], float), assoc_12m_pp=np.round(e, 4), spread80_low_pp=np.round(k('lo'), 4), spread80_high_pp=np.round(k('hi'), 4), abs_assoc_pp=np.round(np.abs(e), 4), sign=np.where(np.isnan(e), '', np.where(e < 0, '-', np.where(e > 0, '+', '0'))),
                           rank_abs_effect=B['ren'].ravel(), rank_among_rated=B['rang'].ravel(), p_largest=np.round(B['p'].ravel(), 3), data_status=c(6), obs_end=dat('slut'), known_from=dat('kand'), effect_label=c(7), interval_label=np.where(np.isnan(e), '', 'MULTIPLIER_P10_P90_NOT_OUTCOME_CI')))
    kb = (k('klocka') == 'kort_bas'); df.loc[kb, 'data_status'] = MRK + '_SHORT_BASE_90_MONTHS'; df.loc[k('klocka') == 'som_publicerad', 'data_status'] = 'AS_PUBLISHED_THAT_DAY'; df.loc[k('klocka') == 'forst_publicerad', 'data_status'] = 'AS_FIRST_PUBLISHED_1_TO_3_YEARS_EARLIER'; df.loc[k('klocka') == 'lucka', 'data_status'] = MRK + '_CPI_GAP_LAST_RATE_CARRIED'; un = np.isnan(e); df.loc[un, ['beta', 'effect_label', 'p_largest']] = np.nan
    for f in ('rank_abs_effect', 'rank_among_rated'): df[f] = df[f].where(df[f] > 0).astype('Int64')
    df['n_components_defined'] = np.tile([max(1, sum(AXEL[a][0] == s for a in AXEL)) if s in {AXEL[a][0] for a in AXEL} else 0 for s in ID], n); df['n_components_available'] = np.column_stack([sum((~np.isnan(B['dos'][a])).astype(int) for a in AXEL if AXEL[a][0] == s) if s in {AXEL[a][0] for a in AXEL} else np.zeros(n, int) for s in ID]).ravel()
    if NYA:
        ny = pd.Series(ax).isin(list(NYA) + list(UTAN)).values; rk = ny & (k('klocka') == 'rekonstruerad'); df.loc[rk, 'data_status'] = REK
        for f, g in (('brutto', 'gross_effect_pp'), ('avdrag', 'channel_deduction_pp')): df[g] = np.round(k(f).astype(float), 4)
        df['candidate_component'] = np.column_stack([B['R'][s].get('kax', np.full(n, '', object)) for s in ID]).ravel()
    if KANDIDAT:
        for f, g in (('keff', 'candidate_effect_pp'), ('klo', 'candidate_low_pp'), ('khi', 'candidate_high_pp')): df[g] = np.round(np.column_stack([B['R'][s].get(f, np.full(n, np.nan)) for s in ID]).ravel().astype(float), 4)
    return df


def dagslista(B):
    n = len(B['dagar']); o = np.argsort(np.where(B['rang'] > 0, B['rang'], 99), 1, kind='stable')[:, :5]; g = np.take_along_axis(B['rang'], o, 1) > 0; ids = np.array(ID, object)[o]; ids[~g] = ''; S = np.column_stack([B['R'][s]['eff'] for s in ID]); ef = np.where(g, np.take_along_axis(S, o, 1), np.nan)
    t = ids[:, 0]; stor = np.nan_to_num(np.abs(ef[:, 0])); dom = np.where((stor >= E0) | (B['amax'] & (t == 'A')), t, 'NORMAL'); p1 = np.take_along_axis(B['p'], o[:, :1], 1)[:, 0]
    r = dict(date=B['dagar'].strftime('%Y-%m-%d'), dominant=dom, dominant_namn=[TILLSTAND.get(x, 'Normalläge') for x in dom], p_storst=np.where(g[:, 0], p1, np.nan).round(3), p_normal=B['pn'].round(3), agarregel_A=B['amax'].astype(int))
    for i in range(5): r[f'topp{i+1}'] = ids[:, i]; r[f'effekt{i+1}'] = ef[:, i].round(4)
    r['specialist1'] = [SPECIALIST.get(x, '') for x in ids[:, 0]]; r['specialist2'] = [SPECIALIST.get(x, '') for x in ids[:, 1]]; st = np.column_stack([B['R'][s]['status'] for s in ID]); r['n_bedomda'] = (st != 'UNKNOWN').sum(1); r['n_unknown'] = (st == 'UNKNOWN').sum(1); r['h_dominans_3'] = B['h3']; return pd.DataFrame(r)


def tackning(B):
    ar = B['dagar'].year; per = np.where(ar < 1980, '1970-79', np.where(ar < 1990, '1980-89', np.where(ar < 2000, '1990-99', np.where(ar < 2010, '2000-09', np.where(ar < 2020, '2010-19', '2020-26'))))); U = []
    for s in ID:
        r = B['R'][s]; h = ~np.isnan(r['eff']); q = ~np.isnan(r['styrka']); f = lambda m: str(B['dagar'][m][0].date()) if m.any() else ''
        for p in sorted(set(per)):
            m = per == p; U.append(dict(state_id=s, namn=TILLSTAND[s], period=p, dagar=int(m.sum()), **{k: round(float((r['status'][m] == k).mean()), 3) for k in ('RATED', 'INACTIVE_BASELINE', 'CONDITIONAL_ZERO', 'UNKNOWN')}, andel_med_styrka=round(float(q[m].mean()), 3), effekt_fran=f(h), styrka_fran=f(q)))
    return pd.DataFrame(U)


def perioder(L):
    b = (L.dominant != L.dominant.shift()).cumsum(); g = L.groupby(b); return pd.DataFrame(dict(fran=g.date.first(), till=g.date.last(), dagar=g.size(), dominant=g.dominant.first(), namn=g.dominant_namn.first(), storsta_effekt=g.effekt1.apply(lambda x: x.loc[x.abs().idxmax()] if x.notna().any() else np.nan)))


def kontroller(B, DF, L, X, Y):
    d = B['dagar']; K = []; antal = 25 if '--utan-nya' in sys.argv else 25 - len(AVFORD); K.append((f'{len(d) * antal:,}'.replace(',', ' ') + f' rader, {antal} ID varje dag, inga dubbletter', len(DF) == len(d) * antal and set(DF.state_id) == set(ID) and not DF.duplicated(['date', 'state_id']).any() and len(d) == 20812)); K.append(('hela 2020 finns med, 366 dagar', int((d.year == 2020).sum()) == 366))
    m = (d >= '2020-01-21') & (d <= '2020-12-10'); K.append(('pandemin ligger först varje dag 21 januari-10 december 2020', bool((L.dominant.values[m] == 'A').all()))); K.append(('inget värde används innan det var känt', bool((DF.known_from.fillna('') <= DF.date).all() and (DF.strength_known_from.fillna('') <= DF.date).all() and (DF.obs_end.fillna('') <= DF.date).all())))
    K.append(('UNKNOWN har aldrig någon effektsiffra eller rang', bool(DF[DF.status == 'UNKNOWN'][['assoc_12m_pp', 'rank_among_rated', 'spread80_low_pp']].isna().all().all()))); K.append(('nolläge och UNKNOWN är skilda', bool((DF[DF.status == 'INACTIVE_BASELINE'].assoc_12m_pp == 0).all())))
    par = [('B', 'P1'), ('I', 'P4'), ('D', 'P6')] + [(a, b) for a, b in (('P2', 'P2N'), ('P7', 'P7N')) if a in AXEL and b in AXEL]; K.append(('aldrig båda polerna på samma axel samma dag', all(not ((np.nan_to_num(B['dos'][a]) > 0) & (np.nan_to_num(B['dos'][b]) > 0)).any() for a, b in par)))
    if NYA: K.append(('inget tillstånd kallas noll när ett annat mått på det slår ut', not any(((np.nan_to_num(B['dos'][a]) > 0) & (B['R'][AXEL[a][0]]['eff'] == 0)).any() for a in UTAN) and not ('candidate_effect_pp' in DF and ((DF.assoc_12m_pp == 0) & (DF.candidate_effect_pp.fillna(0) != 0) & DF.state_id.isin([AXEL[a][0] for a in NYA])).any())))
    if NYA: K.append(('nettoeffekten är aldrig större än bruttot', all(bool((np.nan_to_num(np.abs(B['eff'][a])) <= np.nan_to_num(np.abs(B['brutto'][a])) + 1e-9).all()) for a in NYA)))
    fel = 0
    for t in ('1974-09-30', '1987-10-19', '2001-09-10', '2008-09-15', '2020-01-20', '2025-04-02'):
        T = pd.Timestamp(t); X2 = X.copy(); X2.loc[X2.fran > T, 'dos'] = X2.loc[X2.fran > T, 'dos'] * 3 + 1; Y2 = Y.copy(); Y2.loc[Y2.fran > T, 'styrka'] = 1.; q = pd.date_range(T - 40 * D1, T); C = bygg(X2, Y2, q); i = d.get_indexer(q); fel += int((~np.isclose(np.nan_to_num(C['E'], nan=-9), np.nan_to_num(B['E'][i], nan=-9))).sum()) + int((C['rang'] != B['rang'][i]).sum()) + int((C['h3'] != B['h3'][i]).sum())
    K.append(('ändrade framtida data ändrar ingen dag före (sex provdatum)', fel == 0)); return K


def dag(inn, ut):
    os.makedirs(ut, exist_ok=True); X = pd.read_csv(inn + '/doser.csv', parse_dates=['fran', 'period_slut'])
    if '--utan-nya' not in sys.argv: avfor(); las_nya(pd.read_csv(inn + '/nya_axlar.csv')); '--med-kandidater' in sys.argv or las_domar(json.load(open(inn + '/domar.json'))); X = pd.concat([X[~X.axel.isin(list(NYA) + list(UTAN))], pd.read_csv(inn + '/doser_nya.csv', parse_dates=['fran', 'period_slut'])], ignore_index=True)
    Y = pd.read_csv(inn + '/styrkor.csv', parse_dates=['fran']); dagar = pd.date_range(FRAN, TILL); B = bygg(X, Y, dagar); DF = lang(B); L = dagslista(B); K = kontroller(B, DF, L, X, Y)
    for n, v in K: print('OK ' if v else 'FEL', n)
    gz = dict(method='gzip', mtime=0, compresslevel=9); DF.to_csv(ut + '/valjare_dag_id.csv.gz', index=False, compression=gz); L.to_csv(ut + '/valjare_dagslista.csv.gz', index=False, compression=gz); tackning(B).to_csv(ut + '/tackning.csv', index=False); perioder(L).to_csv(ut + '/dominansperioder.csv', index=False)
    pd.DataFrame([dict(axel=a, state_id=v[0], tecken=v[1], effekt_median=v[2][0] if v[2] else None, effekt_p10=v[2][1] if v[2] else None, effekt_p90=v[2][2] if v[2] else None, hogsta_alder_dagar=v[3], enhet=v[4], matomrade=v[5], datastatus=v[6], etikett=v[7]) for a, v in AXEL.items()]).to_csv(ut + '/axlar.csv', index=False)
    print('dagar per ledande tillstånd:', L.dominant.value_counts().to_dict()); print('status:', DF.status.value_counts().to_dict()); print('sista dagen:', L.iloc[-1].to_dict()); json.dump(dict(kontroller={n: bool(v) for n, v in K}, rader=len(DF)), open(ut + '/kontroller.json', 'w'), ensure_ascii=False, indent=1); return all(v for _, v in K)


def selftest():
    ok = []; q = pd.date_range('2010-01-01', '2012-12-31'); T = pd.Timestamp
    def x(*r): return pd.DataFrame([dict(axel=a, fran=T(f), dos=v, period_slut=T(f), klocka='publicerad') for a, f, v in r])
    tom = pd.DataFrame(dict(state_id=pd.Series(dtype=str), delmatt=pd.Series(dtype=str), fran=pd.Series(dtype='datetime64[ns]'), styrka=pd.Series(dtype=float)))
    man = lambda a, v, b='2010-01-01', e='2012-12-31': [(a, str(t.date()), v) for t in pd.date_range(b, e, freq='MS')]
    B = bygg(x(*man('C', 1.), *man('B', 2.), ('L', '2010-01-01', 0.), ('E1', '2010-02-01', .3), *man('E2', 10.)), tom, q); i = lambda d: q.get_loc(T(d)); r = B['rang']; j = ID.index
    ok += [('störst effekt först', r[i('2010-03-01'), j('C')] == 1 and r[i('2010-03-01'), j('B')] == 2), ('noll rangordnas inte', r[i('2010-03-01'), j('L')] == 0 and B['R']['L']['status'][i('2010-03-01')] == 'INACTIVE_BASELINE'), ('saknad data är UNKNOWN', B['R']['K']['status'][5] == 'UNKNOWN' and np.isnan(B['R']['K']['eff'][5]))]
    ok += [('E tar den största av E1 och E2, inte summan', B['R']['E']['axel'][i('2010-01-15')] == 'E2' and abs(B['R']['E']['eff'][i('2010-01-15')] + .65) < 1e-9 and abs(B['R']['E']['eff'][i('2010-03-01')] + .65) < 1e-9), ('för gammalt värde blir UNKNOWN', B['R']['L']['status'][i('2010-08-01')] == 'UNKNOWN' and B['R']['L']['status'][i('2010-07-01')] == 'INACTIVE_BASELINE')]
    ok += [('spann och tecken', abs(B['R']['C']['lo'][60] + 3) < 1e-9 and abs(B['R']['C']['hi'][60] + 1) < 1e-9 and B['R']['C']['eff'][60] < 0)]
    P = bygg(x(*man('P1', 2.), *man('KPI12', 2., e='2010-12-31'), *man('KPI12', 6., b='2011-01-01'), *man('C', 0., e='2010-05-31'), *man('C', 2., b='2010-06-01', e='2010-08-31'), *man('C', 0., b='2010-09-01')), tom, q); z = P['R']['P+1']
    ok += [('lättnad räknas när inflationen är låg och ingen kris pågår', abs(z['eff'][i('2010-04-01')] - .8) < 1e-9 and z['status'][i('2010-04-01')] == 'RATED'), ('lättnad i akut kris är villkorad nolla', z['eff'][i('2010-07-01')] == 0 and z['status'][i('2010-07-01')] == 'CONDITIONAL_ZERO' and z['orsak'][i('2010-07-01')] == 'EASING_DURING_ACUTE_CRISIS'), ('lättnad vid hög inflation är villkorad nolla', z['orsak'][i('2011-04-01')] == 'INFLATION_NOT_ANCHORED' and z['eff'][i('2011-04-01')] == 0)]
    a = x(('A', '2010-01-01', 0.), ('A', '2010-05-01', 25.), ('A', '2010-08-01', 100.), ('A', '2011-01-01', 0.), ('A_MAX', '2010-01-01', 0.), ('A_MAX', '2010-05-01', 1.), ('A_MAX', '2010-10-01', 0.), ('A_STYRKA', '2010-01-01', 0.), ('A_STYRKA', '2010-05-01', 100.), ('A_STYRKA', '2010-10-01', 20.), *man('C', 3.)); A = bygg(a, tom, q); L = dagslista(A)
    ok += [('ägarregeln: A först på dagen även när effekten är mindre', A['rang'][i('2010-05-01'), 0] == 1 and A['ren'][i('2010-05-01'), 0] == 2 and L.dominant[i('2010-05-01')] == 'A'), ('obekräftat larm: spann från noll till full styrka', A['R']['A']['hi'][i('2010-05-02')] == 0 and abs(A['R']['A']['lo'][i('2010-05-02')] + 7) < 1e-9), ('bekräftat: vanligt spann', abs(A['R']['A']['hi'][i('2010-09-01')] + 4) < 1e-9), ('efteråt leder den största effekten', L.dominant[i('2011-02-01')] == 'C')]
    N = bygg(x(*man('D', 1.), *man('E2', 2.)), tom, q); M = dagslista(N); ok += [('NORMAL när inget når 0,5, men listan finns kvar', M.dominant[40] == 'NORMAL' and M.topp1[40] == 'D' and M.topp2[40] == 'E' and M.topp3[40] == ''), ('sannolikheterna summerar till ett', abs(N['p'][40].sum() - 1) < 1e-9)]
    y = pd.DataFrame([dict(state_id='B', delmatt='B2', fran=T('2010-03-31'), styrka=80.), dict(state_id='B', delmatt='B3', fran=T('2010-03-31'), styrka=60.), dict(state_id='B', delmatt='B1', fran=T('2010-03-31'), styrka=99.)]); W = bygg(x(*man('B', 1.)), y, q)['R']['B']; ok += [('styrkan för B är största av B2 och B3, inte B1', W['styrka'][i('2010-04-15')] == 80 and W['sdel'][i('2010-04-15')] == 'B2' and np.isnan(W['styrka'][i('2010-03-30')])), ('styrkan åldras', np.isnan(W['styrka'][i('2010-12-31')]))]
    F = faktorer(); ok += [('effektstorlekarnas median och spann', all(abs(np.median(F[s]) / AXEL[s][2][0] - 1) < .07 and abs(np.quantile(F[s], .9) / np.quantile(F[s], .1) / (AXEL[s][2][2] / AXEL[s][2][1]) - 1) < .15 for s in TOLV)), ('P4 mellan noll och ett', F['P4'].min() >= 0 and abs(np.median(F['P4']) - .1) < .03)]
    g = x(*man('G', 1.), *man('P1', 2.), *man('KPI12', 2.), *man('D', 1.)); U = bygg(g, tom, q); c = i('2010-06-01'); u = lang(U); u = u[(u.date == '2010-06-01') & (u.state_id == 'G-FIN')].iloc[0]
    ok += [('villkorad kandidat rangordnas inte och nollar inte lättnad', U['rang'][c, j('G-FIN')] == 0 and U['R']['P+1']['status'][c] == 'RATED' and U['p'][c, j('G-FIN')] == 0 and dagslista(U).topp1[c] == 'P+1'), ('kandidatens tal finns kvar i egen kolumn', u.status == 'UNKNOWN' and u.unknown_or_zero_reason == 'CONDITIONAL_CANDIDATE_NOT_RANKED' and u.candidate_effect_pp == -1.2 and u.candidate_low_pp == -1.5 and u.candidate_high_pp == -1. and np.isnan(u.assoc_12m_pp) and np.isnan(u.spread80_low_pp))]
    gamla, kvar = dict(AXEL), dict(ORSAK); las_nya(pd.DataFrame([dict(axel='J', state_id='J', tecken=-1, median=2., p10=1., p90=3., hogsta_alder_dagar=62, enhet='e', matomrade='USA', datastatus=REV, etikett='HARLEDD', avdrag='C', orsak=''), dict(axel='M', state_id='M', tecken=-1, median=1., p10=-.5, p90=2., hogsta_alder_dagar=62, enhet='e', matomrade='USA', datastatus=MRK, etikett='GROV', avdrag='C;J', orsak=''),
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
    D = lang(B); ok += [('en rad per dag och ID', len(D) == len(q) * 25), ('UNKNOWN utan siffror', D[D.status == 'UNKNOWN'].assoc_12m_pp.isna().all()), ('varje ID har namn, kanal och specialist', set(ID) == set(KANAL) == set(SPECIALIST) and len(ID) == 25)]
    for n, v in ok: print('OK ' if v else 'FEL', n)
    print(sum(bool(v) for _, v in ok), 'av', len(ok)); return all(v for _, v in ok)


if __name__ == '__main__':
    if '--med-kandidater' in sys.argv: KANDIDAT.clear()
    if sys.argv[1] == 'selftest': sys.exit(0 if selftest() else 1)
    if sys.argv[1] == 'dag': sys.exit(0 if dag(sys.argv[2], sys.argv[3]) else 1)
