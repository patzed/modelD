import fs from 'fs';
import { months } from '/home/user/modelD/lib/model.js';
import { buildModelP } from './modelP.mjs';
import { series, returns, eqFromBT, run } from './engine.mjs';
import { BT } from './load.mjs';
const W = process.env.W; const S = series();
const sh = {}; let prev = null;
for (const l of fs.readFileSync(`${W}/data/shiller.csv`, 'utf8').trim().split('\n').slice(1)) { const [d, p, dv] = l.split(','); if (prev && +p > 0) sh[d.slice(0, 7)] = +p / prev - 1 + (+dv) / 12 / prev; prev = +p; }
const EQ = {}; for (const m in sh) if (m < '1973-02') EQ[m] = sh[m]; Object.assign(EQ, eqFromBT()); const R = returns(S, EQ);
const ddInfo = (r) => { let v = 1, pk = 1, pkm = null, best = [0]; for (const [m, x] of r.path) { v *= 1 + x; if (v > pk) { pk = v; pkm = m; } const d = v / pk - 1; if (d < best[0]) best = [d, pkm, m]; } return best.map((x) => typeof x === 'number' ? (x * 100).toFixed(1) : x).join(' '); };
for (const [n, P, a, b] of [['bas', {}, '1973-02', '2026-10'], ['heal .375', { heal: 0.375 }, '1973-02', '2026-10'], ['stack 4', { stackN: 4 }, '1973-02', '2026-10'], ['före 1973', {}, '1957-07', '1972-12']]) {
  const r = run(buildModelP(S, P), S, R, a, b); console.log(n, 'maxDD', ddInfo(r)); }
// bas dd: holdings in that window
const r = run(buildModelP(S), S, R, '1973-02', '2026-10');
console.log(r.path.filter(([m]) => m >= '1980-01' && m <= '1981-12').map(([m, x, s]) => m + ' ' + Object.keys(s.w).join('+') + 'x' + s.lev + ' ' + (x * 100).toFixed(1)).join(' | '));
// pre-sample per år
const r2 = run(buildModelP(S), S, R, '1957-07', '1972-12');
const yr = {}; for (const [m, x, s] of r2.path) { const y = m.slice(0, 4); yr[y] ??= { d: 1, s: 1, h: new Set() }; yr[y].d *= 1 + x; yr[y].s *= 1 + R[m].EQ; yr[y].h.add(Object.keys(s.w).sort().join('+') + (s.lev > 1 ? '*' : '')); }
for (const y in yr) console.log(y, 'D', ((yr[y].d - 1) * 100).toFixed(1), 'S&P', ((yr[y].s - 1) * 100).toFixed(1), [...yr[y].h].join(','));
// 1970s: BT alloc vs dagens
const Mbt = { signal: (m) => BT.alloc[m] };
for (const [a, b] of [['1973-02', '1979-12'], ['1980-01', '2026-10']]) console.log(a, b, 'BT-beslut', (run(Mbt, S, R, a, b).cagr * 100).toFixed(2), 'dagens data', (run(buildModelP(S), S, R, a, b).cagr * 100).toFixed(2));
