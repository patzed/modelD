// Parameteriserad kopia av lib/model.js (samma logik, gränser som parametrar). Endast för robusthetstest.
import { add, months } from '/home/user/modelD/lib/model.js';
export const ASSETS = ['EQ', 'BOND', 'CREDIT', 'GOLD', 'CASH'];
export const DEF = { capePct: 80, capeYrs: 30, infl: 1.5, tb: 0.75, lr: 0.75, stackN: 3, crack: 0.4, heal: 0.5, healPart: 0.2, cut: 1.0,
  bondInfl: 1.5, bondReal: 1.0, goldRR: 2.0, credHair: 0.5, lev: 1.5, start: '1955-01', exclude: [], reentry: null, ma: 10, valveto: false };
export function buildModelP(S, P = {}) {
  P = { ...DEF, ...P };
  const { CAPE, LR, TB, SP, CPI } = S;
  const infl = (m) => { const p = add(m, -12); return (m in CPI && p in CPI) ? (CPI[m] / CPI[p] - 1) * 100 : null; };
  const rpct = (series, m, yrs) => { const ks = months(add(m, -12 * yrs), m).filter((k) => k in series);
    if (ks.length < 60) return null; const v = series[m]; return 100 * ks.filter((k) => series[k] <= v).length / ks.length; };
  const min = (a) => Math.min(...a), max = (a) => Math.max(...a);
  const stack = (m) => { const i24 = months(add(m, -24), m).map(infl);
    return [(rpct(CAPE, m, P.capeYrs) ?? 0) >= P.capePct, infl(m) - min(i24) >= P.infl,
      TB[m] - min(months(add(m, -36), m).map((k) => TB[k])) >= P.tb, LR[m] - LR[add(m, -24)] >= P.lr,
      min(months(add(m, -24), m).map((k) => LR[k] - TB[k])) < 0].filter((x) => x && !P.exclude.includes('none')).length; };
  const crack = (m) => { const ks = months(add(m, -24), m).filter((k) => k in SP); return SP[m] - min(ks.map((k) => SP[k])) >= P.crack; };
  const cut = (m) => TB[m] <= max(months(add(m, -12), m).map((k) => TB[k])) - P.cut;
  const PX = S.PX || {};
  const maOf = (m, n) => { const ks = months(add(m, -(n - 1)), m); if (ks.some((k) => PX[k] == null)) return null; return ks.reduce((t, k) => t + PX[k], 0) / n; };
  const hi12 = (m) => { const ks = months(add(m, -11), m).filter((k) => PX[k] != null); return ks.length ? Math.max(...ks.map((k) => PX[k])) : null; };
  const weak = (m) => { const a = maOf(m, P.ma), h = hi12(m); return a != null && PX[m] < a && PX[m] <= 0.95 * h; };
  const wait = {}; let waiting = false;
  const phase = {}; let state = 'N', PE = null;
  const last = Object.keys(LR).filter((k) => k in TB && k in SP && k in CAPE).sort().pop();
  for (const m of months(P.start, last)) {
    const s = stack(m); let ph;
    if (state === 'N') { ph = s >= P.stackN ? 'F' : 'E'; if (s >= P.stackN && crack(m)) { state = 'D'; PE = SP[m]; ph = 'S'; } }
    else { PE = Math.max(PE, SP[m]); if (PE - SP[m] >= P.heal) { state = 'N'; ph = 'H'; } else if (PE - SP[m] >= P.healPart && cut(m)) ph = 'h'; else ph = 'S'; }
    if (ph === 'H') waiting = P.reentry === 'ma';
    const below = () => { const a = maOf(m, P.ma); return a == null || PX[m] < a; };
    if (state === 'D') waiting = false;
    if (waiting && !below()) waiting = false;
    // fasen har lämnat Spricka: delvis läkning (h) eller läkt (N) – aktier väntar på prisbekräftelse
    wait[m] = P.reentry === 'ma' && ((ph === 'h' && below()) || (state === 'N' && waiting));
    phase[m] = ph; }
  const pi = (k) => infl(add(k, -1));
  function signal(m) {
    const k = add(m, -1); const p = pi(k);
    const er = { EQ: 100 / CAPE[k], BOND: LR[k] - p, CREDIT: LR[k] + SP[k] - P.credHair - p, GOLD: 0, CASH: TB[k] - p };
    const i24 = months(add(k, -24), k).map(pi);
    const bondF = p - min(i24) >= P.bondInfl && LR[k] - p < P.bondReal;
    const rrK = months(add(k, -24), k).map((x) => TB[x] - pi(x)); const rr = TB[k] - p;
    const flag = { EQ: phase[k] === 'S' || wait[k] || (P.valveto && (rpct(CAPE, k, P.capeYrs) ?? 0) >= P.capePct && weak(k)), BOND: bondF, CREDIT: crack(k) || bondF, GOLD: rr > 0 && rr - min(rrK) >= P.goldRR, CASH: false };
    const ok = ASSETS.filter((a) => !flag[a]).sort((a, b) => er[b] - er[a]);
    const w = ok.length > 1 ? { [ok[0]]: 0.5, [ok[1]]: 0.5 } : { [ok[0]]: 1 };
    return { w, lev: 'CASH' in w ? 1 : P.lev, phase: phase[k] };
  }
  return { signal, last };
}
