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
