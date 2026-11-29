import fs from 'fs';
import { add, months } from '/home/user/modelD/lib/model.js';
import { buildModelP, DEF } from './modelP.mjs';
import { series, returns, eqFromBT, run, bench } from './engine.mjs';
const W = process.env.W;
const S = series();
// Shiller TR före 1973
const sh = {}; let prev = null;
for (const l of fs.readFileSync(`${W}/data/shiller.csv`, 'utf8').trim().split('\n').slice(1)) { const [d, p, dv] = l.split(','); const m = d.slice(0, 7);
  if (prev && +p > 0) sh[m] = +p / prev.p - 1 + (+dv) / 12 / prev.p; prev = { p: +p }; }
const btEQ = eqFromBT();
const EQ = {}; for (const m in sh) if (m < '1973-02') EQ[m] = sh[m]; Object.assign(EQ, btEQ);
const R = returns(S, EQ);
const pct = (x) => (x * 100).toFixed(1);
const b6040 = (r) => r.EQ == null ? null : 0.6 * r.EQ + 0.4 * r.BOND, bS = (r) => r.EQ;
const A = '1973-02', B = '2026-10';
const out = [];
const line = (name, r, a = A, b = B) => out.push(`${name.padEnd(34)} D ${pct(r.cagr).padStart(5)} % | maxDD ${pct(r.mdd).padStart(6)} %`);
// check Shiller proxy vs BT on overlap
{ let a = 1, c = 1, n = 0; for (const m of months('1973-02', '2022-12')) { a *= 1 + sh[m]; c *= 1 + btEQ[m]; n++; } out.push(`Kontroll Shiller-TR vs backtestens S&P 1973–2022: ${pct(a ** (12 / n) - 1)} % vs ${pct(c ** (12 / n) - 1)} % per år`); }
const base = run(buildModelP(S), S, R, A, B);
out.push('\n== Bas 1973–2026 (dagens data) =='); line('Modell D', base);
for (const [n, f] of [['S&P 500', bS], ['60/40', b6040]]) { const x = bench(R, A, B, f); out.push(`${n.padEnd(34)}   ${pct(x.cagr).padStart(5)} % | maxDD ${pct(x.mdd).padStart(6)} %`); }
// 1. före urvalet
out.push('\n== Test 1: före urvalet 1957-07–1972-12 ==');
{ const a = '1957-07', b = '1972-12'; line('Modell D', run(buildModelP(S), S, R, a, b));
  for (const [n, f] of [['S&P 500', bS], ['60/40', b6040]]) { const x = bench(R, a, b, f); out.push(`${n.padEnd(34)}   ${pct(x.cagr).padStart(5)} % | maxDD ${pct(x.mdd).padStart(6)} %`); }
  const p = run(buildModelP(S), S, R, a, b).path; const eq = p.filter(([, , s]) => 'EQ' in s.w).length; out.push(`  andel månader med aktier ${pct(eq / p.length)} %, hävstång 1,5 ${pct(p.filter(([, , s]) => s.lev > 1).length / p.length)} %`); }
// 2. en i taget
out.push('\n== Test 2: en gräns i taget (1973–2026), bas D ' + pct(base.cagr) + ' % / ' + pct(base.mdd) + ' % ==');
const keys = ['capePct', 'infl', 'tb', 'lr', 'stackN', 'crack', 'heal', 'healPart', 'cut', 'bondInfl', 'bondReal', 'goldRR', 'credHair', 'lev', 'capeYrs'];
const one = [];
for (const k of keys) for (const f of [0.75, 1.25]) { let v = DEF[k] * f;
  if (k === 'stackN') v = f < 1 ? 2 : 4; if (k === 'capePct') v = f < 1 ? 70 : 90; if (k === 'lev') v = f < 1 ? 1.25 : 1.75; if (k === 'capeYrs') v = f < 1 ? 20 : 40;
  const r = run(buildModelP(S, { [k]: v }), S, R, A, B); one.push([k, v, r]); line(`  ${k} = ${+v.toFixed(3)}`, r); }
// 3. alla samtidigt
let seed = 1; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const J = []; const s6 = bench(R, A, B, b6040), sS = bench(R, A, B, bS);
for (let i = 0; i < 1000; i++) { const P = {}; for (const k of keys) { if (k === 'stackN' || k === 'capeYrs') continue; P[k] = DEF[k] * (0.75 + 0.5 * rnd()); }
  P.stackN = [2, 3, 3, 4][Math.floor(rnd() * 4)]; const r = run(buildModelP(S, P), S, R, A, B); J.push(r); }
const q = (arr, p) => { const s = [...arr].sort((a, b) => a - b); return s[Math.floor(p * (s.length - 1))]; };
const cg = J.map((r) => r.cagr), md = J.map((r) => r.mdd);
out.push('\n== Test 3: 1000 slumpade kombinationer (±25 %) ==');
out.push(`  årsavkastning: 5 % ${pct(q(cg, .05))} | median ${pct(q(cg, .5))} | 95 % ${pct(q(cg, .95))}  (bas ${pct(base.cagr)})`);
out.push(`  maxnedgång:    5 % ${pct(q(md, .05))} | median ${pct(q(md, .5))} | 95 % ${pct(q(md, .95))}  (bas ${pct(base.mdd)})`);
out.push(`  andel som slår 60/40 i avkastning: ${pct(cg.filter((x) => x > s6.cagr).length / 1000)} %; med lägre maxnedgång än 60/40: ${pct(md.filter((x) => x > s6.mdd).length / 1000)} %; båda: ${pct(J.filter((r) => r.cagr > s6.cagr && r.mdd > s6.mdd).length / 1000)} %`);
out.push(`  andel som slår S&P i avkastning: ${pct(cg.filter((x) => x > sS.cagr).length / 1000)} %`);
out.push(`  andel där basen är bättre än varianten (avkastning): ${pct(cg.filter((x) => x < base.cagr).length / 1000)} %`);
// 4. utan kriser
out.push('\n== Test 4: utan kris-perioder (1973–2026) ==');
for (const [lab, ex] of [['utan 1973–1982', ['1973', '1982']], ['utan 2000–2009', ['2000', '2009']], ['utan båda', null]]) {
  const keep = (m) => { const y = m.slice(0, 4); const a = y >= '1973' && y <= '1982', b = y >= '2000' && y <= '2009'; return lab === 'utan båda' ? !(a || b) : !(y >= ex[0] && y <= ex[1]); };
  const g = (rs) => { let v = 1, n = 0; for (const [m, x] of rs) if (keep(m)) { v *= 1 + x; n++; } return v ** (12 / n) - 1; };
  const ms = months(A, B); const dD = base.path.map(([m, x]) => [m, x]);
  out.push(`  ${lab.padEnd(18)} D ${pct(g(dD))} % | S&P ${pct(g(ms.map((m) => [m, R[m].EQ])))} % | 60/40 ${pct(g(ms.map((m) => [m, b6040(R[m])])))} %`); }
// 5. kostnader
out.push('\n== Test 5: kostnader ==');
line('  växling 0,30 %', run(buildModelP(S), S, R, A, B, 0.003));
{ const S2 = { ...S, TB: Object.fromEntries(Object.entries(S.TB).map(([k, v]) => [k, v])) };
  // lån +2 pp: simulera via extra kostnad per hävstångsmånad
  let v = 1, pk = 1, mdd = 0, n = 0; for (const [m, rp, s] of base.path) { const x = rp - (s.lev - 1) * 0.01 / 12; v *= 1 + x; pk = Math.max(pk, v); mdd = Math.min(mdd, v / pk - 1); n++; }
  out.push(`  lån T-bill+2 pp                    D ${pct(v ** (12 / n) - 1).padStart(5)} % | maxDD ${pct(mdd).padStart(6)} %`); }
console.log(out.join('\n'));
fs.writeFileSync(`${W}/resultat.txt`, out.join('\n'));
