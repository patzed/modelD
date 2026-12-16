// Exporterar Modell D:s månadsvisa villkorsstack, kreditspricka och fas, med lib/model.js oförändrad.
// Användning: node export_modelld_phases.mjs <fredmapp med GS10.csv TB3MS.csv BAA10YM.csv CPIAUCNS.csv> <cape.json> <ut.csv>
import fs from 'fs';
import { buildModel, add, months } from '../../lib/model.js';
const [dir, capePath, out] = process.argv.slice(2);
const rd = (id) => {
  const o = {};
  for (const l of fs.readFileSync(`${dir}/${id}.csv`, 'utf8').trim().split('\n').slice(1)) {
    const [d, v] = l.split(','); const x = parseFloat(v); if (!isNaN(x)) o[d.slice(0, 7)] = x;
  }
  return o;
};
const S = { LR: rd('GS10'), TB: rd('TB3MS'), SP: rd('BAA10YM'), CPI: rd('CPIAUCNS'), CAPE: JSON.parse(fs.readFileSync(capePath, 'utf8')) };
// Samma förbehandling som scripts/build.mjs (rad 244–252): KPI-luckor interpoleras geometriskt, KPI och T-bill fylls framåt.
{ const k = Object.keys(S.LR).filter((m) => m in S.TB && m in S.SP && m in S.CAPE).sort().pop();
  const CPI = S.CPI, ks = Object.keys(CPI).sort();
  for (let i = 1; i < ks.length; i++) { const a = ks[i - 1], b = ks[i], gap = months(a, b).slice(1, -1);
    gap.forEach((m, j) => { CPI[m] = CPI[a] * Math.pow(CPI[b] / CPI[a], (j + 1) / (gap.length + 1)); }); }
  for (const s of [S.CPI, S.TB]) { let lv = null; for (const m of months('1930-01', add(k, 2))) { if (m in s) lv = s[m]; else if (lv != null) s[m] = lv; } } }
const M = buildModel(S);
const crack = (m) => { const ks = months(add(m, -24), m).filter((k) => k in S.SP); return S.SP[m] - Math.min(...ks.map((k) => S.SP[k])) >= 0.4; };
const rows = ['month,stack,crack,phase'];
for (const k of months('1955-01', M.last)) {
  const sig = M.signal(add(k, 1));
  const s = Object.values(sig.stack).filter((p) => p.on).length;
  rows.push(`${k},${s},${crack(k) ? 1 : 0},${M.phase[k]}`);
}
fs.writeFileSync(out, rows.join('\n') + '\n');
console.log('rader', rows.length - 1, 'sista', M.last);
