import { buildModel } from '/home/user/modelD/lib/model.js';
import { buildModelP } from './modelP.mjs';
import { series, returns, eqFromBT, run } from './engine.mjs';
import { BT } from './load.mjs';
const S = series(); const M0 = buildModel(S), M1 = buildModelP(S);
let bad = 0, badBT = 0; for (const m of BT.months.slice(1)) { const a = M0.signal(m), b = M1.signal(m), c = BT.alloc[m];
  const f = (s) => JSON.stringify(Object.keys(s.w).sort()) + s.lev; if (f(a) !== f(b)) bad++; if (f(a) !== f(c)) badBT++; }
console.log('P vs model.js mismatches', bad, '| model.js vs backtest.json', badBT);
const R = returns(S, eqFromBT()); const r = run(M1, S, R, '1973-02', '2026-10');
const D = BT.D; console.log('mine CAGR', (r.cagr*100).toFixed(2), 'MDD', (r.mdd*100).toFixed(1), '| BT CAGR', ((D[D.length-1]/D[0])**(12/(D.length-1))*100-100).toFixed(2));
