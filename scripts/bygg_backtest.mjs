// Bygger om Modell D:s historik i lib/backtest.json med livemodellens regler (lib/model.js),
// samma eftersläpning i alla månader: beslutet för månad m fattas på datamånad m − 1.
// Bakgrund: prereg/PROVENIENS_1973-79_2026-12-13.md. Den gamla filen (från dyn.py) använde en extra
// månads eftersläpning före 1980.
//
// Oförändrat: months, SPX, 6040, statistiken för S&P 500, 60/40 och B.
// Nytt: D, alloc och statistiken för D.
// Kör: node scripts/bygg_backtest.mjs   (hämtar FRED och guld; skriver lib/backtest.json)
import fs from 'fs';
import path from 'path';
import { buildModel, add, months } from '../lib/model.js';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const FIL = path.join(ROOT, 'lib', 'backtest.json');

async function get(url) {
  for (let i = 0; i < 3; i++) {
    try { const r = await fetch(url); if (r.ok) return await r.text(); if (r.status < 500) throw new Error(`${url}: ${r.status}`); }
    catch (e) { if (i === 2) throw e; }
    await new Promise((res) => setTimeout(res, 3000 * (i + 1)));
  }
}
async function fred(id) {
  const out = {};
  for (const line of (await get(`https://fred.stlouisfed.org/graph/fredgraph.csv?id=${id}`)).trim().split('\n').slice(1)) {
    const [d, v] = line.split(','); if (v && v !== '.' && !isNaN(+v)) out[d.slice(0, 7)] = +v;
  }
  return out;
}
async function gold() {
  const out = {};
  for (const line of (await get('https://eco3min.fr/dataset/gold-price.csv')).split(/\r?\n/)) {
    const m = line.match(/^\s*"?(\d{4})-(\d{2})(?:-\d{2})?"?\s*[,;]\s*"?([\d.]+)/); if (m) out[`${m[1]}-${m[2]}`] = +m[3];
  }
  return out;
}

const [LR, TB, SP, CPI, GOLD] = await Promise.all([fred('GS10'), fred('TB3MS'), fred('BAA10YM'), fred('CPIAUCNS'), gold()]);
const CAPE = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'cape.json')));
// samma förbehandling som scripts/build.mjs
const k = Object.keys(LR).filter((m) => m in TB && m in SP && m in CAPE).sort().pop();
{ const ks = Object.keys(CPI).sort();
  for (let i = 1; i < ks.length; i++) { const a = ks[i - 1], b = ks[i], gap = months(a, b).slice(1, -1);
    gap.forEach((m, j) => { CPI[m] = CPI[a] * Math.pow(CPI[b] / CPI[a], (j + 1) / (gap.length + 1)); }); } }
for (const s of [CPI, TB]) { let lv = null; for (const m of months('1930-01', add(k, 2))) { if (m in s) lv = s[m]; else if (lv != null) s[m] = lv; } }
const M = buildModel({ CAPE, LR, TB, SP, CPI });

const BT = JSON.parse(fs.readFileSync(FIL));
const BM = BT.months;
// avkastning per tillgång, som i den gamla backtesten (S&P 500 ur filens egen SPX-serie)
const par = (y0, y1, n) => { const c = y0 / 200, y = y1 / 200; return c / y * (1 - (1 + y) ** -(2 * n)) + (1 + y) ** -(2 * n) - 1 + y0 / 1200; };
const spxR = {}; BM.forEach((m, i) => { spxR[m] = BT.SPX[i] / (i ? BT.SPX[i - 1] : 1) - 1; });
const R = (a, m) => { const p = add(m, -1);
  if (a === 'CASH') return TB[p] / 1200; if (a === 'BOND') return par(LR[p], LR[m], 10);
  if (a === 'CREDIT') return par(LR[p] + SP[p], LR[m] + SP[m], 20) - 0.005 / 12;
  if (a === 'GOLD') return GOLD[m] / GOLD[p] - 1; if (a === 'EQ') return spxR[m]; };

const alloc = {}, D = []; let lv = 1, prev = {};
for (const m of BM) {
  const s = M.signal(m); const w = s.w, lev = s.lev;
  const to = Object.keys({ ...w, ...prev }).reduce((t, a) => t + Math.abs((w[a] || 0) - (prev[a] || 0)), 0) / 2;
  const r = lev * Object.entries(w).reduce((t, [a, x]) => t + x * R(a, m), 0) - (lev - 1) * (TB[add(m, -1)] / 1200 + 0.01 / 12) - 0.001 * to * lev;
  if (!isFinite(r)) throw new Error(`avkastning saknas ${m}`);
  lv *= 1 + r; D.push(+lv.toFixed(5)); alloc[m] = { w, lev }; prev = w;
}

// statistik, samma definitioner som i den gamla filen (kontrollerade mot dess S&P 500-, 60/40- och D-tal)
function stats(levels, ms) {
  const v = [1, ...levels], n = v.length;
  const roll = (w) => v.slice(0, n - w).map((x, i) => v[i + w] / x - 1);
  const r12 = roll(12), r36 = roll(36), r60 = roll(60);
  const c = [CPI[add(ms[0], -1)], ...ms.map((m) => CPI[m])];
  const rr36 = v.slice(0, n - 36).map((x, i) => (v[i + 36] / x) / (c[i + 36] / c[i]) - 1);
  const share = (a) => a.filter((x) => x < 0).length / a.length;
  const s = [...r12].sort((a, b) => a - b), kk = Math.floor(s.length * 0.05);
  let pk = v[0], cur = 0, longest = 0; for (const x of v) { if (x >= pk) { pk = x; cur = 0; } else { cur++; longest = Math.max(longest, cur); } }
  return { cagr: v[n - 1] ** (12 / (n - 1)) - 1, p12: share(r12), p36: share(r36), p60: share(r60), preal36: share(rr36),
    es12: s.slice(0, kk).reduce((a, b) => a + b, 0) / kk, worst36: Math.min(...r36), longest };
}
const seg = (series, a) => { const i = BM.indexOf(a), base = i ? series[i - 1] : 1; return [series.slice(i).map((x) => x / base), BM.slice(i)]; };

// kontroll: definitionerna återger den gamla filens tal för S&P 500 och 60/40
for (const [per, a] of [['1973–2026', '1973-01'], ['1998–2026', '1998-01']]) {
  for (const [nm, key] of [['S&P 500', 'SPX'], ['60/40', '6040']]) {
    const st = stats(...seg(BT[key], a)), ref = BT.stats[per][nm];
    for (const f in ref) if (Math.abs(st[f] - ref[f]) > 1e-4) throw new Error(`statistikkontroll ${per} ${nm} ${f}: ${st[f]} mot ${ref[f]}`);
  }
}
const gammal = { D: BT.stats['1973–2026'].D, alloc: BT.alloc };
for (const [per, a] of [['1973–2026', '1973-01'], ['1998–2026', '1998-01']]) BT.stats[per].D = stats(...seg(D, a));
BT.D = D; BT.alloc = alloc;
fs.writeFileSync(FIL, JSON.stringify(BT));

const diff = BM.filter((m) => JSON.stringify([Object.entries(alloc[m].w).sort(), alloc[m].lev]) !== JSON.stringify([Object.entries(gammal.alloc[m].w).sort(), gammal.alloc[m].lev]));
console.log(`Skrev ${FIL}: ${BM.length} månader ${BM[0]}–${BM[BM.length - 1]}, datamånad ${k}.`);
console.log(`Ändrade allokeringar mot förra filen: ${diff.length} (${diff.join(', ')})`);
console.log(`D 1973–2026: CAGR ${(gammal.D.cagr * 100).toFixed(2)} % → ${(BT.stats['1973–2026'].D.cagr * 100).toFixed(2)} %, worst36 ${(gammal.D.worst36 * 100).toFixed(1)} % → ${(BT.stats['1973–2026'].D.worst36 * 100).toFixed(1)} %`);
