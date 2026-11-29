import fs from 'fs';
import { months } from '/home/user/modelD/lib/model.js';
import { buildModelP, DEF } from './modelP.mjs';
import { series, returns, eqFromBT, run } from './engine.mjs';
const W = process.env.W; const S = series();
const sh = {}; let prev = null;
for (const l of fs.readFileSync(`${W}/data/shiller.csv`, 'utf8').trim().split('\n').slice(1)) { const [d, p, dv] = l.split(','); if (prev && +p > 0) sh[d.slice(0, 7)] = +p / prev - 1 + (+dv) / 12 / prev; prev = +p; }
const EQ = {}; for (const m in sh) if (m < '1973-02') EQ[m] = sh[m]; Object.assign(EQ, eqFromBT()); const R = returns(S, EQ);
S.PX = {}; { let v = 100; for (const m of months('1900-01', '2026-10')) { if (EQ[m] == null) continue; v *= 1 + EQ[m]; S.PX[m] = v; } }
const pct = (x) => (x * 100).toFixed(1).padStart(5);
const ddIn = (r, a, b) => { let v = 1, pk = 1, d = 0; for (const [m, x] of r.path) { if (m < a || m > b) continue; v *= 1 + x; pk = Math.max(pk, v); d = Math.min(d, v / pk - 1); } return d; };
const sw = (r) => { let n = 0, p = null; for (const [, , s] of r.path) { const e = 'EQ' in s.w; if (p !== null && e !== p) n++; p = e; } return n; };
const keys = ['capePct', 'infl', 'tb', 'lr', 'crack', 'heal', 'healPart', 'cut', 'bondInfl', 'bondReal', 'goldRR', 'credHair', 'lev'];
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const draws = []; for (let i = 0; i < 100; i++) { const P = {}; for (const k of keys) P[k] = DEF[k] * (0.75 + 0.5 * rnd()); P.stackN = [2, 3, 3, 4][Math.floor(rnd() * 4)]; draws.push(P); }
const q = (arr, p) => { const s = [...arr].sort((a, b) => a - b); return s[Math.floor(p * (s.length - 1))]; };
const baseDraws = draws.map((P) => run(buildModelP(S, P), S, R, '1973-02', '2026-10'));
const out = ['Längd | 1973–2026 avk / maxDD | 2000–03 | 2007–09 | 1957–72 avk / maxDD | byten | läkning .375 maxDD | 100 dragn.: maxDD median / 5 % | andel maxDD ≥ bas'];
for (const ma of [null, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12]) {
  const P = ma ? { reentry: 'ma', ma } : {};
  const a = run(buildModelP(S, P), S, R, '1973-02', '2026-10'), b = run(buildModelP(S, P), S, R, '1957-07', '1972-12'), k = run(buildModelP(S, { ...P, heal: 0.375 }), S, R, '1973-02', '2026-10');
  const dr = ma ? draws.map((D) => run(buildModelP(S, { ...D, ...P }), S, R, '1973-02', '2026-10')) : baseDraws;
  const ok = dr.filter((r, i) => r.mdd >= baseDraws[i].mdd - 1e-9).length;
  out.push(`${(ma ? ma + ' mån' : 'bas').padEnd(6)}| ${pct(a.cagr)} / ${pct(a.mdd)} | ${pct(ddIn(a, '2000-01', '2003-12'))} | ${pct(ddIn(a, '2007-01', '2009-12'))} | ${pct(b.cagr)} / ${pct(b.mdd)} | ${String(sw(a)).padStart(3)} | ${pct(k.mdd)} | ${pct(q(dr.map((r) => r.mdd), .5))} / ${pct(q(dr.map((r) => r.mdd), .05))} | ${ok} %`);
  console.error('klar', ma);
}
console.log(out.join('\n')); fs.writeFileSync('resultat_ma_langd.txt', out.join('\n') + '\n');
