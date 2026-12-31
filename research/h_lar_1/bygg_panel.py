"""H-LAR-1, steg 1: bygger datatrappan. Läser bara filer, räknar inga samband.
Per marknad och dag: stängning (C), högsta/lägsta (H) och tick/minut (T), alla som dagens totala varians.
Körning: python3 -I bygg_panel.py <datamapp> <pylib> <ut.pkl>"""
import sys; sys.path.insert(0, sys.argv[2])
import json, glob, os, pickle, warnings, datetime as dt
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
D = sys.argv[1]
INDEX = '_GSPC _NDX _IXIC _DJI _RUT _GDAXI _FTSE _FCHI _SSMI _AEX _IBEX _STOXX50E _BFX _ATX FTSEMIB.MI _OMX _OMXSPI _OMXC25 _OMXH25 _N225 _HSI _KS11 _AXJO _AORD _BSESN _NSEI _STI _TWII 000001.SS _GSPTSE _BVSP _MXX'.split()
FONDER = 'SPY QQQ DIA IWM MDY EFA EEM XLB XLE XLF XLI XLK XLP XLU XLV XLY EWA EWC EWD EWG EWH EWI EWJ EWK EWL EWM EWN EWO EWP EWQ EWS EWT EWU EWW EWY EWZ'.split()
SLUT = '2026-12-30'

def yahoo(s):
    r = json.load(open(f'{D}/yahoo/{s}.json'))['chart']['result'][0]; q = r['indicators']['quote'][0]
    tz = r['meta'].get('exchangeTimezoneName', 'America/New_York')
    d = pd.DataFrame({k: pd.to_numeric(pd.Series(q[k]), errors='coerce') for k in ('open', 'high', 'low', 'close')})
    adj = r['indicators'].get('adjclose', [{}])[0].get('adjclose'); d['adj'] = pd.to_numeric(pd.Series(adj), errors='coerce') if adj else d.close
    d.index = pd.to_datetime(pd.Series(r['timestamp']), unit='s', utc=True).dt.tz_convert(tz).dt.tz_localize(None).dt.normalize().values
    d = d[d.close.gt(0)]; d = d[~d.index.duplicated(keep='last')].sort_index()
    return d[(d.index <= SLUT) & (d.index.dayofweek < 5)]

def dagsmatt(d):
    """v_C = kvadrerad avkastning. v_H = natt² + Garman-Klass på dagens spann, där spannet alltid rymmer öppning och stängning."""
    C, A = np.log(d.close), np.log(d.adj.where(d.adj > 0, d.close)); r = A.diff()
    O = np.log(d.open.where(d.open > 0)); H = np.log(d.high.where(d.high > 0)); L = np.log(d.low.where(d.low > 0))
    H1 = np.maximum(np.maximum(H, C), O); L1 = np.minimum(np.minimum(L, C), O)
    aret = d.index.year; akta = ((H > np.maximum(O, C) + 1e-9) | (L < np.minimum(O, C) - 1e-9)) & (H >= L)
    andel = akta.groupby(aret).mean(); bra_ar = set(andel.index[andel >= 0.8])
    natt = r - (C - O)                                   # utdelning ingår i nattens rörelse
    natt = natt.where((O - C.shift(1)).abs() > 1e-9, r - (C - C.shift(1)))
    O1 = O.where((O - C.shift(1)).abs() > 1e-9, C.shift(1)); H1 = np.maximum(H1, O1); L1 = np.minimum(L1, O1)
    gk = 0.5 * (H1 - L1) ** 2 - (2 * np.log(2) - 1) * (C - O1) ** 2
    vH = (natt ** 2 + gk).where(pd.Series(aret, index=d.index).isin(bra_ar) & (H > L))
    k = np.exp(A - C)                                      # utdelningar: annars ser en utdelningsdag ut som ett fall
    ut = pd.DataFrame({'C': d.close * k, 'L': d.low.where(d.low > 0, d.close) * k, 'r': r, 'vC': r ** 2, 'vH': vH, 'natt2': natt ** 2}, index=d.index)
    ut['L'] = np.minimum(ut.L, ut.C); return ut.iloc[1:]

def risklab(s):
    t = pd.read_csv(f'{D}/risklab/{s}.txt', sep=r'\s+', skiprows=6, header=None); t = t[t[0].notna()]
    ix = pd.to_datetime(t[1].astype(int).astype(str)); v = pd.to_numeric(t[2], errors='coerce')
    v = v.where(v > 1e-4, pd.to_numeric(t[5], errors='coerce'))                # QMLE saknas: femminutersmåttet
    v = v.where((v > 1e-3) & (v < 3)); return pd.Series((v.values ** 2) / 252, index=ix).groupby(level=0).last().dropna()

def cran():
    import rdata
    def xts(p, namn):
        o = rdata.parser.parse_file(p).object
        while o is not None:
            tag = o.tag; tag = tag.referenced_object if tag.info.type.name == 'REF' else tag
            if tag.value.value.decode() == namn:
                v = o.value[0]; a = v.attributes; at = {}
                while a is not None and a.info.type.name == 'LIST':
                    tg = a.tag; tg = tg.referenced_object if tg.info.type.name == 'REF' else tg; at[tg.value.value.decode()] = a.value[0]; a = a.value[1]
                n = [int(z) for z in at['dim'].value]; kol = [z.value.decode() for z in at['dimnames'].value[1].value]
                i = np.asarray(at['index'].value, float); ix = pd.to_datetime(i, unit='s' if i[0] > 1e6 else 'D').normalize()
                return pd.DataFrame(np.asarray(v.value, float).reshape(n[1], n[0]).T, index=ix, columns=kol)
            o = o.value[1]
    X = f'{D}/cran/x/'; ut = {}
    rl = xts(X + 'highfrequency_0.5.2/highfrequency/data/realized_library.rda', 'realized_library')
    for a, b in (('_DJI', 'Dow.Jones.Industrials'), ('_FCHI', 'CAC.40'), ('_FTSE', 'FTSE.100')): ut[a, 'rl01'] = rl[b + '.Realized.Kernel'].dropna()
    # Struket: bvhar, realizedLibrary (S&P 500) och DJIRM ligger en dag tidigt i sommartid; tvReg har fel nivå.
    ut['_IXIC', 'oxford'] = xts(X + 'dccmidas/dccmidas/data/nasdaq.rda', 'nasdaq')['rv5']
    ut['_FTSE', 'oxford'] = xts(X + 'dccmidas/dccmidas/data/ftse100.rda', 'ftse100')['rk_parzen']
    return ut

if __name__ == '__main__':
    P, info = {}, {}
    def sverige():
        y = yahoo('_OMX'); k = pd.read_csv(f'{D}/exit/exitlager_8_3/ut/dag.csv.gz', parse_dates=['datum']); k = k[k.bors == 'Sverige'].set_index('datum').kapital_bh
        k = k[(k != k.shift(1)) & (k.index <= y.index[0])]; k = k * (y.close.iloc[0] / k.reindex(y.index[:1], method='ffill').iloc[0]); k = k[k.index < y.index[0]]
        g = pd.DataFrame({'open': np.nan, 'high': np.nan, 'low': np.nan, 'close': k.values, 'adj': k.values * (y.adj.iloc[0] / y.close.iloc[0])}, index=k.index); return pd.concat([g, y])
    for s in INDEX + FONDER: P[s] = dagsmatt(sverige() if s == '_OMX' else yahoo(s)); P[s]['vT'] = np.nan
    for s in FONDER:
        t = risklab(s); P[s]['vT'] = (t.reindex(P[s].index) + P[s].natt2); info[s] = {'risklab': [str(t.index[0])[:10], str(t.index[-1])[:10], int(P[s].vT.notna().sum())]}
    CR = cran()
    FOND = {'_GSPC': 'SPY', '_DJI': 'DIA', '_NDX': 'QQQ', '_RUT': 'IWM'}
    for s, fond in FOND.items(): CR[s, 'risklab'] = risklab(fond)
    ORD = ['risklab', 'oxford', 'rl01']                       # bäst först
    for s in INDEX:
        d = P[s]; src = pd.Series('', index=d.index); n2 = d.natt2
        if s in FOND: n2 = P[FOND[s]].natt2.reindex(d.index).fillna(d.natt2)       # indexets öppning är ofta gårdagens stängning, fondens är verklig
        for k in ORD:
            if (s, k) in CR:
                t = CR[s, k]; t = t[t > 0].reindex(d.index); gammal = d.vT
                # råa värden; skalan rättas per källa i lar.py med enbart förfluten tid
                ny = gammal.isna() & t.notna(); d.loc[ny, 'vT'] = t[ny] + n2[ny]; src[ny] = k
                info.setdefault(s, {})[k] = [str(t.first_valid_index())[:10], str(t.last_valid_index())[:10], int(ny.sum())]
        d['srcT'] = src.values
    for s in FONDER: P[s]['srcT'] = np.where(P[s].vT.notna(), 'risklab', '')
    vix = yahoo('_VIX'); 
    pickle.dump(dict(P=P, INDEX=INDEX, FONDER=FONDER, VIX=vix[['open', 'high', 'low', 'close']], info=info), open(sys.argv[3], 'wb'))
    for s in INDEX + FONDER:
        d = P[s]; h = d.vH.first_valid_index(); print(f'{s:11s} {str(d.index[0])[:10]} – {str(d.index[-1])[:10]}  dagar {len(d):6d}  med högsta/lägsta {int(d.vH.notna().sum()):6d} från {str(h)[:10]}  med tick {int(d.vT.notna().sum()):6d}  medel C/H/T {d.vC.mean()*1e4:6.2f} {d.vH.mean()*1e4:6.2f} {d.vT.mean()*1e4:6.2f}', info.get(s, ''))
