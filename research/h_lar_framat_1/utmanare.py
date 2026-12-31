"""H-LAR-FRAMAT-1, utmanaren: samma motor, men varje trädmodell är medelvärdet av fem träd-modeller som tränats på olika 70 % av månaderna och ser hälften av talen i varje delning.
Skäl: en ensam trädmodell är ostadig. Avrundningar på en miljondel i Yahoos kurser flyttade fallsannolikheten med upp till 9 procentenheter. Medelvärden av flera är stadigare (bagging, Breiman 1996).
Inställningarna är valda på förhand. Utmanaren är inte prövad mot utfall på historien och får bara poäng för dagar från 2027-01-01."""
import numpy as np, lar
ANTAL, ANDEL, TAL = 5, 0.7, 0.5

def med(k, manad):
    """Vilka månader modell k får se. Varje månad har sitt eget fasta slumptal, så urvalet ändras inte när nya månader kommer till."""
    u, i = np.unique(manad, return_inverse=True); return np.array([np.random.default_rng([20270101, k, int(m)]).random() < ANDEL for m in u])[i]
def trana(T, h, slut, hl, k, fall=None):
    from sklearn.ensemble import HistGradientBoostingRegressor as R, HistGradientBoostingClassifier as K
    if fall: h = lar.FALLEN[fall][0]
    kol = fall or 'y%d' % h; D = T[(T['klar%d' % h] < slut) & T[kol].notna() & (T.pos % lar.STEG[fall or h] == 0)]; D = D[med(k, D.datum.dt.year.values * 12 + D.datum.dt.month.values)]      # samma rader som lar.trana, sedan månadsurvalet
    X, w = D[lar.namn_fall('HV') if fall else lar.namn('HV')].values, lar.vikt(D, h, slut, hl); p = dict(learning_rate=0.08, max_iter=100, max_leaf_nodes=16, min_samples_leaf=400, l2_regularization=10.0, max_bins=127, max_features=TAL, early_stopping=False, random_state=k)
    if fall: m = K(**p).fit(X, D[kol].values, sample_weight=w / w.mean()); m.predict_ = lambda Z: m.predict_proba(Z)[:, 1]; return m
    return R(loss='gamma', **p).fit(X, np.clip(D[kol].values / D.V.values, 1e-3, 200), sample_weight=w / w.mean())
