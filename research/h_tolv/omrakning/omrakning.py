#!/usr/bin/env python3
"""Oberoende omräkning av H-TOLV-1, skriven ur OMRAKNING.md utan tillgång till motorns kod.

python3 -I -W ignore omrakning.py <mapp med in/ prov/ bas/> <domar.json eller -> <motorns dagserie eller -> <ny utmapp>

Skriver egna_domar.json, egen_dagserie.csv.gz och jamforelse.json. Bara numpy och pandas.
Siffrorna i kommentarerna (§1-§6) är avsnitten i OMRAKNING.md.
"""
import hashlib
import json
import os
import re
import sys
import time
from fractions import Fraction

import numpy as np
import pandas as pd

TAL = 4                       # decimaler vid leverans (§6)
TOLERANS = 0.0002 + 1e-9      # så mycket får avrundning förklara (§3)
MINST = 20                    # minsta antal perioder i provet (§1.3)
FORSKJUT = {'Q': 8, 'M': 24, 'Y': 4}      # m (§1.5)
RATED, NOLL, BORTDRAGEN, OKAND = 'RATED', 'INACTIVE_BASELINE', 'CONDITIONAL_ZERO', 'UNKNOWN'
NYCKLAR = {'korrelation': ('korrelation', 'rangkorrelation', 'rangkorr', 'korr', 'rho', 'r', 'spearman'),
           'n': ('n', 'perioder', 'antal', 'antalperioder', 'nperioder'), 'p': ('p', 'pojusterat', 'pvarde', 'pra', 'praw'),
           'p_holm': ('pholm', 'holmp', 'holm', 'padj')}
RANGKOLUMNER = ('rank_abs_effect', 'rank_among_rated', 'p_largest')   # får ändras när listan blir längre
KOLUMNER = {'status': ('status',), 'effekt': ('assoc_12m_pp', 'effekt'), 'p10': ('spread80_low_pp', 'p10'),
            'p90': ('spread80_high_pp', 'p90'), 'rang': ('rank_among_rated', 'rang'),
            'rang_storlek': ('rank_abs_effect', 'rang_storlek')}


def sha(vag):
    h = hashlib.sha256()
    with open(vag, 'rb') as f:
        for bit in iter(lambda: f.read(1 << 20), b''):
            h.update(bit)
    return h.hexdigest()


def text(vag):
    return pd.read_csv(vag, dtype=str, keep_default_na=False)


def tal(kolumn):
    return pd.to_numeric(kolumn.replace(['', 'NA'], np.nan), errors='raise').to_numpy(dtype=float)


def dagar(kolumn):
    return pd.to_datetime(kolumn, format='%Y-%m-%d').to_numpy().astype('datetime64[D]')


# ---------------------------------------------------------------- §1 fenomenprovet

def periodnummer(datum, frekvens):
    t = pd.DatetimeIndex(datum)
    if frekvens == 'Q':
        return np.asarray(t.year) * 4 + (np.asarray(t.month) - 1) // 3
    if frekvens == 'M':
        return np.asarray(t.year) * 12 + np.asarray(t.month) - 1
    if frekvens == 'Y':
        return np.asarray(t.year).astype(int)
    raise ValueError('okänd frekvens ' + repr(frekvens))


def las_period(s, frekvens):
    s = str(s).strip()
    d = [int(x) for x in re.findall(r'\d+', s)]
    if frekvens == 'Q':
        return d[0] * 4 + (d[1] - 1 if 'Q' in s.upper() else (d[1] - 1) // 3)
    if frekvens == 'M':
        return d[0] * 12 + d[1] - 1
    return d[0]


def periodnamn(k, frekvens):
    k = int(k)
    return {'Q': f'{k // 4}Q{k % 4 + 1}', 'M': f'{k // 12}-{k % 12 + 1:02d}', 'Y': str(k)}[frekvens]


def medel_per_period(datum, varde, frekvens):
    v = np.asarray(varde, dtype=float)
    ok = ~np.isnan(v)                                   # tomma tas bort före medelvärdet (§1.2)
    return pd.Series(v[ok]).groupby(periodnummer(datum[ok], frekvens)).mean()


def forandring(serie):
    if not len(serie):
        return serie
    hel = serie.reindex(range(int(serie.index.min()), int(serie.index.max()) + 1))   # obruten kalender
    return hel.diff().dropna()


def dubbla_medelranger(x):
    """Medelrang gånger två: heltal, så att lika höga korrelationer jämförs exakt. Tolfte decimalen slår ihop
    värden som bara skiljer i flyttalsbrus."""
    return np.rint(pd.Series(np.round(np.asarray(x, float), 12) + 0.0).rank(method='average').to_numpy() * 2).astype(np.int64)


def prova(dos, prov, tecken, m):
    n = len(dos)
    a, b = dubbla_medelranger(dos), dubbla_medelranger(prov)
    va = n * int((a * a).sum()) - int(a.sum()) ** 2
    vb = n * int((b * b).sum()) - int(b.sum()) ** 2
    if va == 0 or vb == 0:
        return None, None, 0, 0
    kov = lambda x: tecken * (n * int((x * b).sum()) - int(x.sum()) * int(b.sum()))
    bas = kov(a)
    skift = [kov(np.roll(a, k)) for k in range(m, n - m + 1)]       # båda ändarna med (§1.5)
    minst = sum(s >= bas for s in skift)
    return bas / (float(va) * float(vb)) ** 0.5, Fraction(1 + minst, 1 + len(skift)), len(skift), minst


def flytta(datum, manader):
    """Lägger kalendermånader till dosens datum, 31 mars blir 30 april (§1.1)."""
    return (pd.DatetimeIndex(datum) + pd.DateOffset(months=manader)).to_numpy().astype('datetime64[D]') if manader else datum


def en_provning(d, p, f, flytt):
    """§1.1-1.5 för en axel. Saknas korrelationen i svaret är perioderna färre än MINST."""
    fr, m = f['frekvens'], FORSKJUT[f['frekvens']]
    sd = medel_per_period(flytta(d['period'], flytt), d['dos'], fr)
    sp = medel_per_period(dagar(p['datum']), tal(p['varde']), fr)         # provserien flyttas inte
    if f['form'] == 'forandring':
        sd = forandring(sd)                                               # bara dosen (§1.2)
    elif f['form'] != 'niva':
        raise ValueError('okänd form ' + repr(f['form']))
    lo, hi = las_period(f['fran'], fr), las_period(f['till'], fr)
    gem = [k for k in sd.index.intersection(sp.index).sort_values() if lo <= k <= hi]
    n = len(gem)
    rad = {'n': n, 'frekvens': fr, 'form': f['form'], 'tecken': int(float(f['tecken'])), 'flytta_manader': flytt,
           'forsta': periodnamn(gem[0], fr) if n else None, 'sista': periodnamn(gem[-1], fr) if n else None,
           'hal_i_perioderna': int(gem[-1] - gem[0] + 1 - n) if n else 0}
    if n < MINST:
        return rad
    kor, pv, antal, minst = prova(sd.loc[gem].to_numpy(), sp.loc[gem].to_numpy(), rad['tecken'], m)
    return dict(rad, korrelation=kor, m=m, forskjutningar=antal, minst_lika_hoga=minst, p=Fraction(1) if kor is None else pv,
                lagsta_mojliga_p=float(Fraction(1, 1 + antal)))


def fenomenprov(axlar, doser, mapp):
    fen = text(os.path.join(mapp, 'prov', 'fenomen.csv')).set_index('axel')
    ut = {}
    for _, r in axlar.iterrows():
        if np.isnan(r['median']):
            continue                                    # axel utan tal prövas inte
        x = r['axel']
        if x not in fen.index or not fen.loc[x, 'fil'].strip():
            ut[x] = {'dom': 'EJ PROVBAR', 'skal': 'ingen provserie', 'n': 0}
            continue
        f, d = fen.loc[x], doser[x]
        p = text(os.path.join(mapp, 'prov', f['fil']))
        flytt = float(f['flytta_manader']) if str(f.get('flytta_manader', '')).strip() else 0       # saknas kolumnen gäller noll
        if flytt < 0 or flytt != int(flytt):
            raise ValueError(f'{x}: flytta_manader {flytt} är inte beskrivet')
        ut[x] = en_provning(d, p, f, int(flytt))
        if 'p' not in ut[x]:
            ut[x] = dict(dom='EJ PROVBAR', skal=f'färre än {MINST} perioder', **ut[x])
        if flytt > 0:                                   # redovisas bara: ingen dom, inte med i Holm (§1.7)
            u = en_provning(d, p, f, 0)
            ut[x]['utan_flytt'] = {'n': u['n'], 'korrelation': u.get('korrelation'), 'p': float(u['p']) if 'p' in u else None}
    prov = sorted((x for x in ut if 'p' in ut[x]), key=lambda x: ut[x]['p'])
    tak = Fraction(0)
    for i, x in enumerate(prov):                        # Holm (§1.6)
        tak = max(tak, min(Fraction(1), (len(prov) - i) * ut[x]['p']))
        k = ut[x]['korrelation']
        plus = k is not None and k > 0
        ut[x]['dom'] = ('STODD' if plus and tak <= Fraction(1, 20) else
                        'SVAG' if plus and ut[x]['p'] <= Fraction(1, 10) else 'EJ STODD')
        ut[x]['p_holm'] = float(tak)
    for x in prov:
        ut[x]['p'] = float(ut[x]['p'])
        ut[x]['provade_axlar'] = len(prov)
    return ut


def normera(dom):
    return re.sub(r'[_\s]+', ' ', str(dom).upper().replace('Ö', 'O').replace('Ä', 'A').replace('Å', 'A')).strip()


def hitta(d, namn):
    lagt = {re.sub(r'[^a-z0-9]', '', str(k).lower()): v for k, v in d.items()}
    for x in namn:
        if x in lagt:
            return lagt[x]
    return None


def las_domar(vag):
    """Tar {axel: dom}, {axel: {dom: ...}}, samma sak under en yttre nyckel, eller en lista med rader."""
    rot = json.load(open(vag, encoding='utf8'))

    def tolka(o):
        if isinstance(o, list):
            o = {hitta(r, ('axel', 'axis')): r for r in o if isinstance(r, dict)}
        tre = lambda q: {k: hitta(q, n) for k, n in NYCKLAR.items() if k != 'p_holm'}
        ut = {}
        for k, v in (o.items() if isinstance(o, dict) else ()):
            dom = hitta(v, ('dom', 'verdict', 'domslut', 'utfall')) if isinstance(v, dict) else v
            if isinstance(dom, str) and normera(dom) in ('STODD', 'SVAG', 'EJ STODD', 'EJ PROVBAR'):
                rad = v if isinstance(v, dict) else {}
                ut[k] = dict({'dom': normera(dom), 'utan_flytt': None}, **{q: hitta(rad, n) for q, n in NYCKLAR.items()})
                if isinstance(hitta(rad, ('utanflytt',)), dict):
                    ut[k]['utan_flytt'] = tre(hitta(rad, ('utanflytt',)))
        return ut
    ut = tolka(rot)
    if not ut and isinstance(rot, dict):
        for v in rot.values():
            ut = tolka(v)
            if ut:
                break
    if not ut:
        raise ValueError('hittar inga domar i ' + vag)
    return ut


# ---------------------------------------------------------------- §2-§5 dagserien

def dos_per_dag(d, dag, hogst):
    if not len(d['fran']):                                      # axel utan en enda rad: dosen saknas alla dagar
        return np.full(len(dag), np.nan), {'ingen_rad_an': len(dag), 'for_gammal': 0, 'tom': 0}
    i = np.searchsorted(d['fran'], dag, side='right') - 1       # senaste raden med fran högst dagens datum
    finns = i >= 0
    alder = (dag - d['fran'][np.maximum(i, 0)]).astype(int)
    gammal = finns & (alder > hogst)
    v = d['dos'][np.maximum(i, 0)].copy()
    tom = finns & ~gammal & np.isnan(v)
    v[~finns | gammal] = np.nan                                 # en äldre rad ersätter aldrig
    return v, {'ingen_rad_an': int((~finns).sum()), 'for_gammal': int(gammal.sum()), 'tom': int(tom.sum())}


def avrunda(x):
    return np.round(x, TAL) + 0.0


def a_max(mapp, dag):
    """Dagar då axeln A_MAX i in/doser.csv är 1: senast kända rad, ingen åldersgräns (§5)."""
    d = text(os.path.join(mapp, 'in', 'doser.csv'))
    d = d[d['axel'] == 'A_MAX']
    if not len(d):
        raise ValueError('in/doser.csv saknar axeln A_MAX')
    d = d.assign(f=dagar(d['fran']), v=tal(d['dos'])).sort_values('f', kind='stable')
    return dos_per_dag({'fran': d['f'].to_numpy().astype('datetime64[D]'), 'dos': d['v'].to_numpy(dtype=float)}, dag, np.inf)[0] == 1


def rakna(axlar, doser, domar, bas, maxdag):
    dag, T = bas['dag'], len(bas['dag'])
    nya = list(dict.fromkeys(axlar['state_id']))
    lista = [s for s in bas['tillstand'] if s != 'N']           # N finns inte med (§5)
    saknar = [s for s in nya if s not in lista]
    if saknar:
        raise ValueError(f'nya tillstånd utanför listan: {saknar}')
    publ = {s: np.nan_to_num(np.abs(bas['effekt'][:, j])) for j, s in enumerate(bas['tillstand']) if s not in nya}
    ax, info, egen = {}, {}, {}
    varningar = []

    for _, r in axlar.iterrows():                               # tabellens ordning (§3)
        x, s = r['axel'], r['state_id']
        dos, dinfo = dos_per_dag(doser[x], dag, r['hogsta_alder_dagar'])
        har_tal = not np.isnan(r['median'])
        a = {'dos': dos, 'state': s, 'har_tal': har_tal, 'noll_galler': r['noll_galler'] == 1}
        if (dos < 0).any():
            varningar.append(f'{x}: negativ dos')
        if har_tal:
            dom = domar.get(x, {}).get('dom')
            if dom is None:
                dom = 'EJ PROVBAR'
                varningar.append(f'{x}: ingen dom given, räknas som EJ PROVBAR')
            a['godkand'] = r['villkorad'] != 1 and dom in ('STODD', 'SVAG', 'EJ PROVBAR')       # §4
            avdrag = np.zeros(T)
            for y in [q.strip() for q in r['avdrag'].split(';') if q.strip()]:
                if y in publ:
                    avdrag += publ[y]                           # v1.4:s publicerade effekt
                elif y in egen:
                    avdrag += np.nan_to_num(np.abs(egen[y]['effekt']))     # oavrundad, efter egna avdrag
                    if (axlar['state_id'].iloc[list(axlar['axel']).index(x):] == y).any():
                        varningar.append(f'{x}: {y} har en axel längre ned i tabellen')
                else:
                    raise ValueError(f'{x}: avdraget {y} är inte räknat än')
            netto = np.maximum(r['median'] * dos - avdrag, 0)
            grans = [r['tecken'] * (q * dos if q < 0 else np.maximum(q * dos - avdrag, 0)) for q in (r['p10'], r['p90'])]
            a.update(avdrag=avdrag, storlek=netto, effekt=r['tecken'] * netto,
                     lag=np.minimum(*grans), hog=np.maximum(*grans), dom=dom)
        else:
            a['godkand'] = False
        ax[x] = a
        info[x] = dict(dinfo, dos_over_noll=int((dos > 0).sum()), dos_noll=int((dos == 0).sum()), dom=a.get('dom'),
                       godkand=bool(a['godkand']))
        egen[s] = tillstand(s, ax, T)

    # §5: de gamla rakt ur v1.4, de nya ur ovanstående
    J = len(lista)
    status = np.empty((T, J), dtype=object)
    eff, lag, hog, dosm = (np.full((T, J), np.nan) for _ in range(4))
    axn = np.full((T, J), '', dtype=object)
    for j, s in enumerate(lista):
        if s in egen:
            e = egen[s]
            status[:, j], eff[:, j], lag[:, j], hog[:, j], dosm[:, j], axn[:, j] = (
                e['status'], e['effekt'], e['lag'], e['hog'], e['dos'], e['axel'])
        else:
            k = bas['tillstand'].index(s)
            status[:, j], eff[:, j], lag[:, j], hog[:, j], dosm[:, j] = (
                bas['status'][:, k], bas['effekt'][:, k], bas['lag'][:, k], bas['hog'][:, k], bas['dos'][:, k])
    rs, rr, forst = rangordna(status, eff, lista, maxdag)
    return {'lista': lista, 'nya': nya, 'status': status, 'effekt': eff, 'lag': lag, 'hog': hog, 'dos': dosm, 'axel': axn,
            'rang_storlek': rs, 'rang': rr, 'agarregel': forst, 'axlar': ax, 'info': info, 'varningar': varningar,
            'tecken_median': {q['axel']: q['tecken'] * q['median'] for _, q in axlar.iterrows()}}


def tillstand(s, ax, T):
    """§3 sista punkten och §4 för ett tillstånd, ur de axlar som är räknade hittills."""
    mina = [(x, a) for x, a in ax.items() if a['state'] == s]
    god = [(x, a) for x, a in mina if a['godkand']]
    andra = [(x, a) for x, a in mina if not a['godkand']]
    status = np.full(T, OKAND, dtype=object)
    eff, lag, hog, dos = (np.full(T, np.nan) for _ in range(4))
    axn = np.full(T, '', dtype=object)

    def satt(var, st, x, a):
        status[var], eff[var], lag[var], hog[var], dos[var], axn[var] = (
            st, a['effekt'][var], a['lag'][var], a['hog'][var], a['dos'][var], x)

    slar_ut = np.zeros(T, bool)                                 # kandidat eller axel utan tal som slår ut
    for x, a in andra:
        slar_ut |= (np.nan_to_num(a['storlek']) != 0) if a['har_tal'] else (np.nan_to_num(a['dos']) > 0)
    if god:
        kvar = np.ones(T, bool)
        storst = np.nanmax(np.vstack([np.where(np.isnan(a['storlek']), -1.0, a['storlek']) for _, a in god]), axis=0)
        for x, a in god:                                        # störst effekt gäller, vid lika den första i tabellen
            v = kvar & (storst > 0) & (a['storlek'] == storst)
            satt(v, RATED, x, a)
            kvar &= ~v
        for x, a in god:                                        # dosen slår ut men allt är avdraget
            v = kvar & (a['dos'] > 0) & ~slar_ut
            satt(v, BORTDRAGEN, x, a)
            kvar &= ~v
        for x, a in god:
            v = kvar & (a['dos'] == 0) & ~slar_ut & ~np.any([b['dos'] > 0 for _, b in god], axis=0)
            satt(v, NOLL, x, a)
            kvar &= ~v
    else:
        for x, a in andra:                                      # undantaget noll_galler
            if a['noll_galler']:
                v = (status == OKAND) & (a['dos'] == 0) & ~slar_ut
                status[v], eff[v], lag[v], hog[v], dos[v], axn[v] = NOLL, 0.0, 0.0, 0.0, 0.0, x
    return {'status': status, 'effekt': eff, 'lag': lag, 'hog': hog, 'dos': dos, 'axel': axn}


def rangordna(status, eff, lista, maxdag):
    rated = status == RATED
    s = np.where(rated, np.nan_to_num(np.abs(eff)), -1.0)
    ordn = np.argsort(-s, axis=1, kind='stable')                # stabil: lika stora i listans ordning
    rs = np.empty(s.shape)
    np.put_along_axis(rs, ordn, np.broadcast_to(np.arange(1.0, s.shape[1] + 1), s.shape).copy(), axis=1)
    rr = rs.copy()
    a = lista.index('A')
    forst = maxdag & rated[:, a]                                # ägarregeln om pandemin (§5), bara i rr
    rr[forst] += rs[forst] < rs[forst][:, [a]]                  # de som var större flyttas ned ett steg
    rr[forst, a] = 1
    rs[~rated] = np.nan
    rr[~rated] = np.nan
    return rs, rr, forst


def las_bas(vag):
    d = text(vag)
    n = int((d['date'] == d['date'].iloc[0]).sum())
    til = list(d['state_id'].iloc[:n])
    if len(d) % n or not (d['state_id'].to_numpy().reshape(-1, n) == np.array(til, object)).all() \
            or not (d['date'].to_numpy().reshape(-1, n) == d['date'].to_numpy().reshape(-1, n)[:, [0]]).all():
        raise ValueError('v1.4:s dagserie är inte ett fullt rutnät')
    m = lambda k: tal(d[k]).reshape(-1, n)
    return {'rader': d, 'tillstand': til, 'datum': d['date'].to_numpy()[::n], 'dag': dagar(d['date'].iloc[::n]),
            'status': d['status'].to_numpy().reshape(-1, n), 'effekt': m('assoc_12m_pp'), 'lag': m('spread80_low_pp'),
            'hog': m('spread80_high_pp'), 'dos': m('dose'), 'rang': m('rank_among_rated'), 'rang_storlek': m('rank_abs_effect')}


def tabell(r, bas):
    T, J = r['status'].shape
    return pd.DataFrame({
        'date': np.repeat(bas['datum'], J), 'state_id': np.tile(np.array(r['lista'], object), T),
        'nytt': np.tile([int(s in r['nya']) for s in r['lista']], T), 'status': r['status'].ravel(),
        'effekt': avrunda(r['effekt'].ravel()), 'p10': avrunda(r['lag'].ravel()), 'p90': avrunda(r['hog'].ravel()),
        'rang': r['rang'].ravel(), 'rang_storlek': r['rang_storlek'].ravel(), 'axel': r['axel'].ravel(),
        'dos': np.round(r['dos'].ravel(), 6)})


# ---------------------------------------------------------------- jämförelsen
# Klass per cell. VANTAD: tal som skiljer högst 0,0002, och platsbyten mellan tillstånd vars effekter skiljer högst
# 0,0002 (§3). KRING_NOLL: den ena säger RATED och den andra CONDITIONAL_ZERO fast båda effekterna är högst 0,0002,
# och ranger som flyttas av det; följer också av avrundningen men redovisas för sig. OVRIG: allt annat.
LIKA, VANTAD, KRING_NOLL, OVRIG = 0, 1, 2, 3


def ren_json(o):
    if isinstance(o, dict):
        return {str(k): ren_json(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [ren_json(v) for v in o]
    if isinstance(o, np.generic):
        o = o.item()
    return None if isinstance(o, float) and not np.isfinite(o) else o


def klassa_tal(a, b):
    d = np.nan_to_num(np.abs(a - b))
    return np.where((np.isnan(a) != np.isnan(b)) | (d > TOLERANS), OVRIG, np.where(d > 1e-9, VANTAD, LIKA))


def klassa_status(a, b, eff_a, eff_b):
    nara = [np.isin(s, (RATED, BORTDRAGEN)) & (np.nan_to_num(np.abs(e), nan=9.0) <= TOLERANS) for s, e in ((a, eff_a), (b, eff_b))]
    return np.where(a == b, LIKA, np.where(nara[0] & nara[1], KRING_NOLL, OVRIG))


def klassa_rang(ja, mo, storlek, kring_noll):
    """Rang per dag och tillstånd hos mig och motorn. Avståndet mellan två som bytt plats mäts i mina oavrundade tal."""
    kl, byten = np.zeros(ja.shape, dtype=int), []
    olika = ~((ja == mo) | (np.isnan(ja) & np.isnan(mo)))
    for t in np.flatnonzero(olika.any(axis=1)):
        ena = np.isnan(ja[t]) != np.isnan(mo[t])                            # har rang bara hos den ena
        g = np.flatnonzero(~np.isnan(ja[t]) & ~np.isnan(mo[t]))
        vand = (ja[t, g][:, None] < ja[t, g]) != (mo[t, g][:, None] < mo[t, g])
        avst = np.abs(storlek[t, g][:, None] - storlek[t, g])
        langst = np.where(vand, avst, 0.0).max(axis=1, initial=0.0)
        for n, i in enumerate(g):
            if olika[t, i]:
                ok = langst[n] <= TOLERANS and (vand[n].any() or ena.any()) and not (ena & ~kring_noll[t]).any()
                kl[t, i] = OVRIG if not ok else KRING_NOLL if ena.any() else VANTAD
        kl[t, ena] = np.where(kring_noll[t, ena], KRING_NOLL, OVRIG)
        byten += [(t, g[p], g[q], float(avst[p, q])) for p, q in np.argwhere(np.triu(vand))]
    return kl, byten


def jamfor_axeltal(M, r, bas):
    """Motorns dos, brutto, avdrag och kandidattal för de nya, mot mina tal för den axel som motorn själv namnger."""
    J, ut = len(r['lista']), {}
    har = [c for c in ('dose', 'gross_effect_pp', 'channel_deduction_pp', 'candidate_effect_pp', 'candidate_low_pp', 'candidate_high_pp') if c in M.columns]
    if not {'dose_component', 'dose'} <= set(M.columns):
        return 'kolumnerna finns inte'
    tabl = {c: tal(M[c]).reshape(-1, J) for c in har}
    namn = {k: M[k].to_numpy().reshape(-1, J) if k in M.columns else None for k in ('dose_component', 'candidate_component')}
    egna_dos = {}
    for x, a in r['axlar'].items():
        j = r['lista'].index(a['state'])
        egna_dos[j] = egna_dos.get(j, False) | ~np.isnan(a['dos'])
        mina = {'dose': a['dos']}
        if a['har_tal']:
            mina.update(gross_effect_pp=r['tecken_median'][x] * a['dos'], channel_deduction_pp=a['avdrag'],
                        candidate_effect_pp=a['effekt'], candidate_low_pp=a['lag'], candidate_high_pp=a['hog'])
        for c in har:
            n = namn['candidate_component' if c.startswith('candidate') else 'dose_component']
            if c not in mina or n is None:
                continue
            v = n[:, j] == x
            p, q = avrunda(mina[c][v]), tabl[c][v, j]
            kl = klassa_tal(p, q)
            u = ut.setdefault(c, {'jamforda': 0, 'vantade': 0, 'ovriga': 0, 'exempel': []})
            u['jamforda'] += int(v.sum())
            u['vantade'] += int((kl == VANTAD).sum())
            u['ovriga'] += int((kl == OVRIG).sum())
            for i in np.flatnonzero(kl == OVRIG)[:3]:
                u['exempel'].append({'dag': bas['datum'][np.flatnonzero(v)[i]], 'axel': x, 'jag': p[i], 'motorn': q[i]})
    ut['dagar_da_bara_den_ena_har_dos'] = {r['lista'][j]: int((v != ~np.isnan(tabl['dose'][:, j])).sum()) for j, v in egna_dos.items()}
    ut['ovriga_totalt'] = sum(v['ovriga'] for v in ut.values() if 'ovriga' in v) + sum(ut['dagar_da_bara_den_ena_har_dos'].values())
    return ut


def jamfor_dagserie(min_, vag, r, bas):
    M, nya, lista = text(vag), r['nya'], r['lista']
    J = len(lista)
    ut = {'fil': os.path.abspath(vag), 'sha256': sha(vag), 'rader_motorn': len(M), 'rader_egna': len(min_),
          'N_saknas': bool(not (M['state_id'] == 'N').any()), 'tillstand_per_dag': sorted(set(map(int, M.groupby('date').size()))),
          'samma_dagar_som_v1_4': bool(set(M['date']) == set(bas['datum'])),
          'dubbletter': int(M.duplicated(['date', 'state_id']).sum())}
    mk, ek = pd.MultiIndex.from_frame(M[['date', 'state_id']]), pd.MultiIndex.from_frame(min_[['date', 'state_id']])
    ut['rader_bara_hos_motorn'], ut['rader_bara_hos_mig'] = int((~mk.isin(ek)).sum()), int((~ek.isin(mk)).sum())
    ut['samma_radordning'] = bool(len(M) == len(min_) and mk.equals(ek))
    if not ut['samma_radordning']:
        M = M.drop_duplicates(['date', 'state_id']).set_index(['date', 'state_id']).reindex(ek).reset_index().fillna('')

    jag, hos, kl, storst = {}, {}, {}, {}
    for k, namn in KOLUMNER.items():
        kol = next((c for c in namn if c in M.columns), None)
        if kol is None:
            raise ValueError(f'motorns dagserie saknar kolumnen för {k}')
        jag[k] = min_[k].to_numpy() if k == 'status' else min_[k].to_numpy(dtype=float)
        hos[k] = M[kol].to_numpy() if k == 'status' else tal(M[kol])
    for k in ('effekt', 'p10', 'p90'):
        kl[k] = klassa_tal(jag[k], hos[k])
        d = np.abs(jag[k] - hos[k])
        storst[k] = round(float(np.nanmax(d)), 6) if np.isfinite(d).any() else 0.0
    kl['status'] = klassa_status(jag['status'], hos['status'], jag['effekt'], hos['effekt'])
    kring = (kl['status'] == KRING_NOLL).reshape(-1, J)
    byten = {}
    for k in ('rang', 'rang_storlek'):
        kr, byten[k] = klassa_rang(jag[k].reshape(-1, J), hos[k].reshape(-1, J), np.abs(r['effekt']), kring)
        kl[k] = kr.ravel()
    kl = {k: kl[k] for k in KOLUMNER}
    s = min_['state_id'].to_numpy()

    def samla(klass):
        t = {k: v == klass for k, v in kl.items()}
        alla = np.any(list(t.values()), axis=0)
        return {'celler': int(sum(v.sum() for v in t.values())), 'per_kolumn': {k: int(v.sum()) for k, v in t.items()},
                'per_tillstand': {x: {k: int(v[s == x].sum()) for k, v in t.items() if v[s == x].any()} for x in lista if alla[s == x].any()},
                'dagar': int(min_['date'][alla].nunique()), 'forsta_tio_rader': [
                    {'dag': min_['date'].iat[i], 'tillstand': s[i], 'axel': min_['axel'].iat[i], 'dos': min_['dos'].iat[i],
                     'avviker': [k for k in t if t[k][i]], 'jag': {k: jag[k][i] for k in t}, 'motorn': {k: hos[k][i] for k in t}}
                    for i in np.flatnonzero(alla)[:10]]}

    ut['jamforda_celler'] = len(min_) * len(kl)
    ut['ovriga'] = samla(OVRIG)
    ut['statusbyte_kring_noll'] = samla(KRING_NOLL)
    ut['vantade_avrundning'] = samla(VANTAD)
    # exakt lika tal hos mig ska stå i listans ordning (§5): byts de ändå beror det på motorns decimaler eller på dess ordningsregel
    ut['platsbyten'] = {k: {'par': len(v), 'varav_exakt_lika_hos_mig': sum(q[3] == 0 for q in v), 'storsta_avstand': max((q[3] for q in v), default=0.0), 'exempel': [
        {'dag': bas['datum'][t], 'par': [lista[i], lista[n]], 'mina_tal': [round(float(abs(r['effekt'][t, i])), 6), round(float(abs(r['effekt'][t, n])), 6)]}
        for t, i, n, _ in v[:10]]} for k, v in byten.items()}
    ut['storsta_skillnad_i_tal'] = storst
    for k in ('rang', 'rang_storlek'):                                      # motorns ranger ska vara 1, 2, ..., antal RATED
        m = np.sort(hos[k].reshape(-1, J), axis=1)                          # nan hamnar sist
        ut.setdefault('dagar_da_motorns_ranger_inte_ar_1_till_n', {})[k] = int(((m != np.arange(1.0, J + 1)) & ~np.isnan(m)).any(axis=1).sum())
    ut['axeltal_utover_kolumnerna'] = jamfor_axeltal(M, r, bas)

    # §5: de gamla raderna ska vara oförändrade
    B = bas['rader']
    gamla = [t for t in lista if t not in nya]
    b, m = B[B['state_id'].isin(gamla)].reset_index(drop=True), M[M['state_id'].isin(gamla)].reset_index(drop=True)
    g = {'tillstand': gamla, 'rader_v1_4': len(b), 'rader_motorn': len(m),
         'kolumner_bara_i_v1_4': [c for c in B.columns if c not in M.columns],
         'kolumner_bara_hos_motorn': [c for c in M.columns if c not in B.columns]}
    if len(b) == len(m) and (b['date'].to_numpy() == m['date'].to_numpy()).all() \
            and (b['state_id'].to_numpy() == m['state_id'].to_numpy()).all():
        gem = [c for c in B.columns if c in M.columns]

        def olika(c):
            o = b[c].to_numpy() != m[c].to_numpy()
            if o.any():                                                     # samma tal skrivet på två sätt räknas inte
                try:
                    p, q = tal(b[c]), tal(m[c])
                    o &= ~((p == q) | (np.isnan(p) & np.isnan(q)))
                except (ValueError, TypeError):
                    pass
            return o
        d = {c: olika(c) for c in gem}
        g.update(kolumner_jamforda=len(gem), andrade_celler={c: int(v.sum()) for c, v in d.items() if v.any() and c not in RANGKOLUMNER},
                 andrade_rang_och_andelsceller={c: int(d[c].sum()) for c in RANGKOLUMNER if c in d})
        g['oforandrade'] = not g['andrade_celler'] and not g['kolumner_bara_i_v1_4']
        g['exempel'] = [{'dag': b['date'][i], 'tillstand': b['state_id'][i], 'kolumn': c, 'v1_4': b[c][i], 'motorn': m[c][i]}
                        for c, v in d.items() if c not in RANGKOLUMNER for i in np.flatnonzero(v)[:3]][:10]
    else:
        g['oforandrade'] = False
        g['fel'] = 'raderna går inte att para ihop'
    ut['gamla_tillstand'] = g
    return ut


def jamfor_domar(egna, vag):
    m = las_domar(vag)
    ut = {'fil': os.path.abspath(vag), 'sha256': sha(vag), 'olika_domar': [], 'bara_hos_mig': [x for x in egna if x not in m],
          'bara_hos_motorn': [x for x in m if x not in egna], 'tal_bara_hos_en': [], 'jamforda_tal': 0, 'storsta_skillnad': {}, 'axlar': {}}
    for x in (x for x in egna if x in m):
        if egna[x]['dom'] != m[x]['dom']:
            ut['olika_domar'].append(x)
        rad = {'dom': [egna[x]['dom'], m[x]['dom']]}
        for del_, e, o in (('', egna[x], m[x]), ('utan_flytt ', egna[x].get('utan_flytt') or {}, m[x]['utan_flytt'] or {})):
            for k in ('n', 'korrelation', 'p') + (() if del_ else ('p_holm',)):
                a, b = (None if q is None or not np.isfinite(q) else q for q in (e.get(k), o.get(k)))
                if a is None and b is None:
                    continue
                rad[del_ + k] = [a, b]
                if a is None or b is None:
                    ut['tal_bara_hos_en'].append(f'{x} {del_}{k}')
                else:
                    ut['jamforda_tal'] += 1
                    ut['storsta_skillnad'][del_ + k] = max(ut['storsta_skillnad'].get(del_ + k, 0.0), abs(a - b))
        ut['axlar'][x] = rad
    return ut


def upplysningar(r, bas):
    """Räknar hur ofta varje regel slår till, så att det går att se vad körningen faktiskt har prövat."""
    lista, st, eff = r['lista'], r['status'], r['effekt']
    ny = np.array([s in r['nya'] for s in lista])
    rated = st == RATED
    s = np.where(rated, np.nan_to_num(np.abs(eff)), -1.0)
    a, k = lista.index('A'), bas['tillstand'].index('A')
    gammal = [j for j, x in enumerate(lista) if x not in r['nya']]
    v14 = np.stack([bas['rang'][:, bas['tillstand'].index(lista[j])] for j in gammal], axis=1)
    nyr = r['rang'][:, gammal]
    par = np.zeros(len(st), bool)
    for i in range(len(gammal)):
        for j in range(i + 1, len(gammal)):
            par |= (v14[:, i] < v14[:, j]) != (nyr[:, i] < nyr[:, j])
    synlig = (bas['rang'][:, k] == 1) & (bas['rang_storlek'][:, k] != 1)
    ut = {'axlar': r['info'], 'varningar': r['varningar'],
          'dagar_per_status': {x: {q: int(v) for q, v in zip(*np.unique(st[:, j].astype(str), return_counts=True))}
                               for j, x in enumerate(lista) if x in r['nya']},
          'agarregeln': {'dagar': int(r['agarregel'].sum()), 'dagar_da_den_andrar_ordningen': int((r['agarregel'] & (r['rang_storlek'][:, a] > 1)).sum()),
                         'dagar_da_v1_4_visar_den_men_A_MAX_inte': int((synlig & ~r['agarregel']).sum()),
                         'dagar_da_A_MAX_galler_men_v1_4_inte_har_A_forst': int((r['agarregel'] & (bas['rang'][:, k] != 1)).sum()),
                         'dagar_utanfor_regeln_da_nytt_tillstand_passerar_A_som_var_etta': int((~r['agarregel'] & (bas['rang'][:, k] == 1) & (r['rang'][:, a] > 1)).sum())},
          'nya_RATED_som_visas_som_0': int((rated & ny & (avrunda(s) == 0)).sum()),
          'dagar_med_exakt_lika_effekt': int((np.diff(np.sort(np.where(rated, s, np.arange(-1.0, -1 - len(lista), -1)), axis=1), axis=1) == 0).any(axis=1).sum()),
          'dagar_da_tva_gamla_bytt_inbordes_ordning_mot_v1_4': int(par.sum())}
    for x, v in r['axlar'].items():
        if v['har_tal']:
            ut['axlar'][x].update(
                dagar_med_avdrag=int(((v['avdrag'] > 0) & (v['dos'] > 0)).sum()), dagar_helt_avdragna=int(((v['dos'] > 0) & (v['storlek'] == 0)).sum()),
                storsta_effekt=round(float(np.nanmax(v['storlek'])), 4) if np.isfinite(v['storlek']).any() else None)
    for t in r['nya']:
        god = [v['dos'] for v in r['axlar'].values() if v['state'] == t and v['godkand']]
        if len(god) > 1:
            d = np.vstack(god)
            ut.setdefault('tillstand_med_flera_godkanda_axlar', {})[t] = {
                'dagar_flera_over_noll': int(((d > 0).sum(axis=0) > 1).sum()),
                'dagar_noll_pa_en_och_saknad_pa_en_annan': int(((np.nan_to_num(d) == 0).all(axis=0) & np.isnan(d).any(axis=0) & ~np.isnan(d).all(axis=0)).sum())}
    return ut


# ---------------------------------------------------------------- körningen

def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    start = time.time()
    mapp, dv, motor, ut = sys.argv[1:]
    os.makedirs(ut, exist_ok=False)                             # aldrig över något som finns
    axlar = text(os.path.join(mapp, 'in', 'nya_axlar.csv'))
    for k in ('tecken', 'median', 'p10', 'p90', 'hogsta_alder_dagar', 'villkorad', 'noll_galler'):
        axlar[k] = tal(axlar[k])
    d = text(os.path.join(mapp, 'in', 'doser_nya.csv'))
    d['v'], d['f'], d['p'] = tal(d['dos']), dagar(d['fran']), dagar(d['period_slut'])
    doser, dubbla = {}, {}
    for x in axlar['axel']:
        g = d[d['axel'] == x].sort_values(['f', 'p'], kind='stable')
        doser[x] = {'fran': g['f'].to_numpy().astype('datetime64[D]'), 'dos': g['v'].to_numpy(dtype=float),
                    'period': g['p'].to_numpy().astype('datetime64[D]')}
        if g['f'].duplicated().any():
            dubbla[x] = int(g['f'].duplicated().sum())
    bas = las_bas(os.path.join(mapp, 'bas', 'valjare_dag_id.csv.gz'))
    egna = fenomenprov(axlar, doser, mapp)
    if dv == '-':
        domar, kalla = egna, 'egna'
    else:
        domar, kalla = las_domar(dv), os.path.abspath(dv)
    r = rakna(axlar, doser, domar, bas, a_max(mapp, bas['dag']))
    min_ = tabell(r, bas)
    json.dump(ren_json(egna), open(os.path.join(ut, 'egna_domar.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    vag = os.path.join(ut, 'egen_dagserie.csv.gz')
    min_.to_csv(vag, index=False, compression={'method': 'gzip', 'mtime': 0})
    filer = {n: os.path.join(mapp, *n.split('/')) for n in ('in/nya_axlar.csv', 'in/doser_nya.csv', 'in/doser.csv', 'bas/valjare_dag_id.csv.gz')}
    filer.update({'prov/' + n: os.path.join(mapp, 'prov', n) for n in sorted(os.listdir(os.path.join(mapp, 'prov'))) if n.endswith('.csv')})
    j = {'kod_sha256': sha(os.path.abspath(__file__)), 'indata_sha256': {n: sha(v) for n, v in filer.items()},
         'egen_dagserie_sha256': sha(vag), 'domar_som_anvandes': {'kalla': kalla, 'domar': {x: v['dom'] for x, v in domar.items()}},
         'upplysningar': dict(upplysningar(r, bas), dubbla_fran=dubbla, axlar_i_dosfilen_utan_rad_i_tabellen=sorted(set(d['axel']) - set(axlar['axel'])))}
    if motor != '-':
        j['dagserie'] = jamfor_dagserie(min_, motor, r, bas)
        har = os.path.dirname(os.path.abspath(motor))
        kand = [os.path.join(q, 'domar.json') for q in (har, os.path.dirname(har), os.path.join(os.path.dirname(har), 'prov'))]
        bredvid = next((q for q in kand if os.path.exists(q)), None)
        j['domar'] = jamfor_domar(egna, bredvid) if bredvid else 'ingen domar.json bredvid dagserien'
    j['sekunder'] = round(time.time() - start, 1)
    json.dump(ren_json(j), open(os.path.join(ut, 'jamforelse.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    if motor != '-':
        x, q = j['dagserie'], j['domar']
        print('jämförda celler', x['jamforda_celler'], '| ÖVRIGA', x['ovriga']['celler'], '| statusbyte kring noll', x['statusbyte_kring_noll']['celler'],
              '| väntade av avrundning', x['vantade_avrundning']['celler'], x['vantade_avrundning']['per_kolumn'],
              '| platsbyten', x['platsbyten']['rang']['par'], 'varav exakt lika', x['platsbyten']['rang']['varav_exakt_lika_hos_mig'])
        print('axeltal övriga', x['axeltal_utover_kolumnerna']['ovriga_totalt'] if isinstance(x['axeltal_utover_kolumnerna'], dict) else 'finns inte',
              '| gamla oförändrade', x['gamla_tillstand']['oforandrade'], '| N saknas', x['N_saknas'], '| per dag', x['tillstand_per_dag'])
        print('domar:', q if isinstance(q, str) else {k: q[k] for k in ('olika_domar', 'bara_hos_mig', 'bara_hos_motorn', 'tal_bara_hos_en', 'jamforda_tal', 'storsta_skillnad')})
    print('klart på', j['sekunder'], 's ->', ut)


if __name__ == '__main__':
    main()
