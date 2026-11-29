import fs from 'fs';
import { add, months } from '/home/user/modelD/lib/model.js';
import { buildModel } from '/home/user/modelD/lib/model.js';
import { buildModelP, DEF } from './modelP.mjs';
import { series, returns, eqFromBT, run, bench } from './engine.mjs';
const W = process.env.W; const S = series();
const sh = {}; let prev = null;
for (const l of fs.readFileSync(`${W}/data/shiller.csv`, 'utf8').trim().split('\n').slice(1)) { const [d, p, dv] = l.split(','); if (prev && +p > 0) sh[d.slice(0, 7)] = +p / prev - 1 + (+dv) / 12 / prev; prev = +p; }
const EQ = {}; for (const m in sh) if (m < '1973-02') EQ[m] = sh[m]; Object.assign(EQ, eqFromBT()); const R = returns(S, EQ);
S.PX = {}; { let v = 100; for (const m of months('1900-01', '2026-10')) { if (EQ[m] == null) continue; v *= 1 + EQ[m]; S.PX[m] = v; } }
// kontroll: standardvarianten ger samma beslut som model.js
{ const M0 = buildModel(S), M1 = buildModelP(S); let bad = 0; for (const m of months('1957-07', '2026-10')) { const f = (s) => JSON.stringify(Object.keys(s.w).sort()) + s.lev; if (f(M0.signal(m)) !== f(M1.signal(m))) bad++; } console.log('Bas mot model.js, avvikelser:', bad); }
const pct = (x) => (x * 100).toFixed(1);
const ddIn = (r, a, b) => { let v = 1, pk = 1, d = 0; for (const [m, x] of r.path) { if (m < a || m > b) continue; v *= 1 + x; pk = Math.max(pk, v); d = Math.min(d, v / pk - 1); } return d; };
const eqShare = (r) => r.path.filter(([, , s]) => 'EQ' in s.w).length / r.path.length;
const V = { 'Bas': {}, 'V1 prisbekräftelse (10 mån)': { reentry: 'ma' }, 'V2 läkning 0,75': { heal: 0.75 }, 'V3 värderingskanal': { valveto: true },
  'V1 med 8 mån': { reentry: 'ma', ma: 8 }, 'V1 med 12 mån': { reentry: 'ma', ma: 12 } };
const out = []; const res = {};
for (const [a, b, lab] of [['1973-02', '2026-10', '1973–2026'], ['1957-07', '1972-12', '1957–1972']]) {
  out.push(`\n== ${lab} ==`); res[lab] = {};
  for (const [n, P] of Object.entries(V)) { const r = run(buildModelP(S, P), S, R, a, b); res[lab][n] = r;
    out.push(`${n.padEnd(30)} ${pct(r.cagr).padStart(5)} % | maxDD ${pct(r.mdd).padStart(6)} %` + (lab === '1973–2026' ? ` | 2000–03 ${pct(ddIn(r, '2000-01', '2003-12')).padStart(6)} % | 2007–09 ${pct(ddIn(r, '2007-01', '2009-12')).padStart(6)} %` : '') + ` | aktier ${pct(eqShare(r))} %`); }
  for (const [n, f] of [['S&P 500', (x) => x.EQ], ['60/40', (x) => 0.6 * x.EQ + 0.4 * x.BOND]]) { const x = bench(R, a, b, f); out.push(`${n.padEnd(30)} ${pct(x.cagr).padStart(5)} % | maxDD ${pct(x.mdd).padStart(6)} %`); } }
out.push('\n== Knivseggen (1973–2026) ==');
const knife = {};
for (const [n, P] of [['läkning 0,375', { heal: 0.375 }], ['stack 4', { stackN: 4 }]]) { const b = run(buildModelP(S, P), S, R, '1973-02', '2026-10'), v = run(buildModelP(S, { ...P, reentry: 'ma' }), S, R, '1973-02', '2026-10'); knife[n] = [b, v];
  out.push(`${n.padEnd(16)} bas ${pct(b.cagr)} % / ${pct(b.mdd)} % | V1 ${pct(v.cagr)} % / ${pct(v.mdd)} %`); }
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const keys = ['capePct', 'infl', 'tb', 'lr', 'crack', 'heal', 'healPart', 'cut', 'bondInfl', 'bondReal', 'goldRR', 'credHair', 'lev'];
const pairs = []; for (let i = 0; i < 300; i++) { const P = {}; for (const k of keys) P[k] = DEF[k] * (0.75 + 0.5 * rnd()); P.stackN = [2, 3, 3, 4][Math.floor(rnd() * 4)];
  pairs.push([run(buildModelP(S, P), S, R, '1973-02', '2026-10'), run(buildModelP(S, { ...P, reentry: 'ma' }), S, R, '1973-02', '2026-10')]); }
const q = (arr, p) => { const s = [...arr].sort((a, b) => a - b); return s[Math.floor(p * (s.length - 1))]; };
const better = pairs.filter(([b, v]) => v.mdd >= b.mdd - 1e-9).length / pairs.length;
out.push(`\n== 300 slumpade kombinationer ==\nmaxDD bevarad/förbättrad med V1: ${pct(better)} %`);
out.push(`maxDD 5 %-percentil: bas ${pct(q(pairs.map((p) => p[0].mdd), .05))} % | V1 ${pct(q(pairs.map((p) => p[1].mdd), .05))} %`);
out.push(`maxDD median: bas ${pct(q(pairs.map((p) => p[0].mdd), .5))} % | V1 ${pct(q(pairs.map((p) => p[1].mdd), .5))} %`);
out.push(`årsavkastning median: bas ${pct(q(pairs.map((p) => p[0].cagr), .5))} % | V1 ${pct(q(pairs.map((p) => p[1].cagr), .5))} %`);
// kriterier
const B1 = res['1973–2026']['Bas'], V1 = res['1973–2026']['V1 prisbekräftelse (10 mån)'], B0 = res['1957–1972']['Bas'], V0 = res['1957–1972']['V1 prisbekräftelse (10 mån)'];
const C = {
  a: V1.mdd >= B1.mdd - 1e-9, b: B1.cagr - V1.cagr <= 0.005,
  c: B0.cagr - V0.cagr <= 0.005 && B0.mdd - V0.mdd <= 0.02,
  d: Object.values(knife).every(([b, v]) => v.mdd > b.mdd + 1e-4), // minst 0,01 pp bättre, så att avrundningsbrus inte räknas
  e: better >= 0.75 && q(pairs.map((p) => p[1].mdd), .05) > q(pairs.map((p) => p[0].mdd), .05),
  f: ['V1 med 8 mån', 'V1 med 12 mån'].every((n) => { const r = res['1973–2026'][n]; return r.mdd >= B1.mdd - 1e-9 && B1.cagr - r.cagr <= 0.005; }) };
out.push('\n== Beslutskriterier för V1 ==\n' + Object.entries(C).map(([k, v]) => `${k}: ${v ? 'uppfyllt' : 'EJ uppfyllt'}`).join('\n'));
out.push(`Slutsats: ${Object.values(C).every(Boolean) ? 'V1 uppfyller alla kriterier' : 'V1 uppfyller inte alla kriterier – föreslås inte till produktion'}`);
// V1:s beslut i dag
const MV = buildModelP(S, { reentry: 'ma' }); console.log(out.join('\n'));
fs.writeFileSync('resultat_aterintrade.txt', out.join('\n') + '\n');
