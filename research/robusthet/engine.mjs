import { add, months } from '/home/user/modelD/lib/model.js';
import { fred, gold, CAPE, BT } from './load.mjs';
import { ASSETS } from './modelP.mjs';
export function series() {
  const S = { CAPE: { ...CAPE }, LR: fred('GS10'), TB: fred('TB3MS'), SP: fred('BAA10YM'), CPI: fred('CPIAUCNS') };
  const ks = Object.keys(S.CPI).sort();
  for (let i = 1; i < ks.length; i++) { const a = ks[i-1], b = ks[i], gap = months(a, b).slice(1, -1);
    gap.forEach((m, j) => { S.CPI[m] = S.CPI[a] * Math.pow(S.CPI[b] / S.CPI[a], (j + 1) / (gap.length + 1)); }); }
  return S;
}
const par = (y0, y1, n) => { const c = y0 / 200, y = y1 / 200; return c / y * (1 - (1 + y) ** -(2 * n)) + (1 + y) ** -(2 * n) - 1 + y0 / 1200; };
export function returns(S, EQ) {
  const G = gold(); const R = {};
  for (const m of months('1954-01', '2026-10')) { const p = add(m, -1); const g0 = G[p] ?? (p < '1960-01' ? 35 : null), g1 = G[m] ?? (m < '1960-01' ? 35 : null);
    R[m] = { CASH: S.TB[p] / 1200, BOND: par(S.LR[p], S.LR[m], 10), CREDIT: par(S.LR[p] + S.SP[p], S.LR[m] + S.SP[m], 20) - 0.005 / 12,
      GOLD: g0 && g1 ? g1 / g0 - 1 : null, EQ: EQ[m] ?? null }; }
  return R;
}
// EQ från backtestens S&P-serie (1973–)
export function eqFromBT() { const o = {}; BT.months.forEach((m, i) => { if (i) o[m] = BT.SPX[i] / BT.SPX[i - 1] - 1; }); return o; }
export function run(M, S, R, a, b, cost = 0.001) {
  let v = 1, pk = 1, mdd = 0, prev = {}, out = [];
  for (const m of months(a, b)) { const s = M.signal(m), r = R[m];
    if (Object.keys(s.w).some((x) => r[x] == null)) return null;
    const to = ASSETS.reduce((t, x) => t + Math.abs((s.w[x] || 0) - (prev[x] || 0)), 0) / 2;
    const rp = s.lev * Object.entries(s.w).reduce((t, [x, w]) => t + w * r[x], 0) - (s.lev - 1) * (S.TB[add(m, -1)] / 1200 + 0.01 / 12) - cost * to * s.lev;
    v *= 1 + rp; pk = Math.max(pk, v); mdd = Math.min(mdd, v / pk - 1); prev = s.w; out.push([m, rp, s]); }
  return { cagr: v ** (12 / out.length) - 1, mdd, path: out };
}
export function bench(R, a, b, f) { let v = 1, pk = 1, mdd = 0, n = 0; for (const m of months(a, b)) { const x = f(R[m]); if (x == null) return null; v *= 1 + x; pk = Math.max(pk, v); mdd = Math.min(mdd, v / pk - 1); n++; } return { cagr: v ** (12 / n) - 1, mdd }; }
