// Backtest: optionsbaserad stresskanal (skew) som tillägg till en riskkomposit.
// Upplägget är fryst i CONFIG nedan (2026-11-29). Ändras något efter att resultat har setts
// ska det märkas som retrospektivt i rapporten.
//
// Körning:  node research/skew/backtest.mjs [--offline] [--baseline fil.csv] [--out katalog]
//   --offline          hämta inget; använd bara research/skew/data/*.csv och cache
//   --baseline fil.csv  ersätt proxy-kompositen med Riskwatch egna larm (kolumner: date,alarm med 0/1)
//
// Data: FRED (VIXCLS, VXVCLS, BAA10Y, DTB3, SP500), CBOE (SKEW), Yahoo (^SP500TR / ^GSPC), data/cape.json.
// En fil research/skew/data/<NAMN>.csv (date,value) går före nedladdning. Namn: SPX, SKEW, VIX, VXV, BAA10Y, DTB3.
import fs from 'fs';
import path from 'path';

const HERE = path.dirname(new URL(import.meta.url).pathname);
const ROOT = path.resolve(HERE, '..', '..');
const args = process.argv.slice(2);
const flag = (n) => args.includes(n);
const opt = (n) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : null; };
const OFFLINE = flag('--offline');
const OUT = path.resolve(opt('--out') || path.join(HERE, 'out'));
const BASELINE_FILE = opt('--baseline');
const DATA = path.join(HERE, 'data');
const CACHE = path.join(DATA, 'cache');

// ---------- Fryst upplägg ----------
const CONFIG = {
  frozen: '2026-11-29',
  pctWindow: 1260,        // rullande 5 år (handelsdagar) för percentiler
  pctMinObs: 252,         // minst 1 år historik innan percentil räknas
  skewOn: 90, skewOff: 70,
  vixOn: 90, vixOff: 70,
  termOn: 1.0, termOnDays: 3, termOff: 0.95, // VIX/VIX3M
  weakFromHigh: 0.05, highDays: 252, maDays: 200, // prisfilter (samma som värderingskanalen)
  creditRiseOn: 0.50, creditRiseOff: 0.25, creditLookback: 63, // proxy kreditkanal: BAA10Y-ökning i procentenheter
  capeOn: 30, capeLagMonths: 3, // proxy värderingskanal (CAPE 30 är en retrospektiv kontrollvariant i Riskwatch)
  cost: 0.0010,           // 10 bp per växling
  maxFillDays: 5,         // framåtfyllnad av saknade dagsvärden
  falseAlarmDrop: 0.10, falseAlarmDays: 60,
  leadBefore: 63,         // larm räknas som "i episoden" från 63 dagar före toppen
  reentry: {              // huvudregel + känslighetsvarianter, alla frysta
    main: { label: 'R1: minst 20 dagar ute, sedan in när larmet släppt', minDays: 20, needMA: false },
    alts: [
      { key: 'R0', label: 'R0: in direkt när larmet släpper', minDays: 0, needMA: false },
      { key: 'R2', label: 'R2: in först när larmet släppt och kursen över 200d MA', minDays: 0, needMA: true },
    ],
  },
  pass: { medianImprovePP: 5, maxExtraOutPP: 5 },
  // Krisepisoder i S&P 500 (topp- och bottenstängning), frysta före test
  episodes: [
    ['1990', '1990-07-16', '1990-10-11'],
    ['1998 LTCM', '1998-07-17', '1998-10-08'],
    ['2000–02 IT', '2000-03-24', '2002-10-09'],
    ['2007–09 GFC', '2007-10-09', '2009-03-09'],
    ['2011', '2011-04-29', '2011-10-03'],
    ['2015–16', '2015-05-21', '2016-02-11'],
    ['2018 Q4', '2018-09-20', '2018-12-24'],
    ['2020 Covid', '2020-02-19', '2020-03-23'],
    ['2022', '2022-01-03', '2022-10-12'],
    ['2025 tullar', '2025-02-19', '2025-04-08'],
  ],
};

// ---------- Datahämtning ----------
const UA = { 'User-Agent': 'Mozilla/5.0 (modell-d; github actions)' };
async function get(url) {
  let last;
  for (let i = 0; i < 3; i++) {
    try {
      const r = await fetch(url, { headers: UA, redirect: 'follow' });
      if (r.ok) return await r.text();
      last = new Error(`${url}: HTTP ${r.status}`);
      if (r.status < 500 && r.status !== 429) throw last;
    } catch (e) { last = e; if (i === 2) throw e; }
    await new Promise((res) => setTimeout(res, 3000 * (i + 1)));
  }
  throw last;
}
const isoDate = (s) => {
  s = s.trim().replace(/"/g, '');
  let m = s.match(/^(\d{4})-(\d{2})-(\d{2})/); if (m) return `${m[1]}-${m[2]}-${m[3]}`;
  m = s.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})/); if (m) return `${m[3]}-${m[1].padStart(2, '0')}-${m[2].padStart(2, '0')}`;
  return null;
};
// Generisk CSV: första kolumnen datum, sista numeriska kolumnen värde
function parseCSV(txt) {
  const out = {};
  for (const line of txt.trim().split(/\r?\n/)) {
    const c = line.split(','); const d = isoDate(c[0] || ''); if (!d) continue;
    for (let j = c.length - 1; j > 0; j--) { const v = +c[j]; if (c[j].trim() !== '' && !isNaN(v)) { out[d] = v; break; } }
  }
  return out;
}
const toCSV = (o) => 'date,value\n' + Object.keys(o).sort().map((d) => `${d},${o[d]}`).join('\n') + '\n';
async function fred(id) { return parseCSV(await get(`https://fred.stlouisfed.org/graph/fredgraph.csv?id=${id}`)); }
async function yahoo(sym) {
  const j = JSON.parse(await get(`https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(sym)}?period1=567993600&period2=${Math.floor(Date.now() / 1000)}&interval=1d`));
  const r = j.chart.result[0], q = r.indicators.quote[0].close, out = {};
  r.timestamp.forEach((t, i) => { if (q[i] != null) out[new Date(t * 1000).toISOString().slice(0, 10)] = q[i]; });
  return out;
}
const SOURCES = {
  SPX: [['Yahoo ^SP500TR (totalavkastning)', () => yahoo('^SP500TR')], ['Yahoo ^GSPC (pris)', () => yahoo('^GSPC')], ['FRED SP500 (pris, bara 10 år)', () => fred('SP500')]],
  SKEW: [['CBOE SKEW', async () => parseCSV(await get('https://cdn.cboe.com/api/global/us_indices/daily_prices/SKEW_History.csv'))]],
  VIX: [['FRED VIXCLS', () => fred('VIXCLS')]],
  VXV: [['FRED VXVCLS (VIX3M)', () => fred('VXVCLS')]],
  BAA10Y: [['FRED BAA10Y', () => fred('BAA10Y')]],
  DTB3: [['FRED DTB3', () => fred('DTB3')]],
};
async function load(name) {
  const local = path.join(DATA, `${name}.csv`);
  if (fs.existsSync(local)) return { data: parseCSV(fs.readFileSync(local, 'utf8')), src: `lokal fil data/${name}.csv` };
  const errs = [];
  if (!OFFLINE) for (const [label, fn] of SOURCES[name]) {
    try {
      const data = await fn();
      if (Object.keys(data).length < 200) throw new Error('för lite data');
      fs.mkdirSync(CACHE, { recursive: true }); fs.writeFileSync(path.join(CACHE, `${name}.csv`), toCSV(data));
      return { data, src: label };
    } catch (e) { errs.push(`${label}: ${e.message}`); }
  }
  const cached = path.join(CACHE, `${name}.csv`);
  if (fs.existsSync(cached)) return { data: parseCSV(fs.readFileSync(cached, 'utf8')), src: `cache (${errs.join('; ') || 'offline'})` };
  return { data: null, src: `saknas (${errs.join('; ') || 'offline'})` };
}

// ---------- Hjälpfunktioner ----------
function align(dates, obj) {
  const out = new Array(dates.length).fill(null); if (!obj) return out;
  const keys = Object.keys(obj).sort(); let k = 0, last = null, lastIdx = -Infinity;
  for (let i = 0; i < dates.length; i++) {
    while (k < keys.length && keys[k] <= dates[i]) { last = obj[keys[k]]; lastIdx = i; k++; }
    if (last != null && i - lastIdx <= CONFIG.maxFillDays) out[i] = last;
  }
  return out;
}
function rollPct(x) {
  const out = new Array(x.length).fill(null);
  for (let i = 0; i < x.length; i++) {
    if (x[i] == null) continue; let n = 0, le = 0;
    for (let j = Math.max(0, i - CONFIG.pctWindow + 1); j <= i; j++) if (x[j] != null) { n++; if (x[j] <= x[i]) le++; }
    if (n >= CONFIG.pctMinObs) out[i] = (100 * le) / n;
  }
  return out;
}
const rollMax = (x, w) => x.map((_, i) => (i + 1 < w ? null : Math.max(...x.slice(i - w + 1, i + 1))));
const rollMin = (x, w) => x.map((_, i) => { if (i + 1 < w) return null; const s = x.slice(i - w + 1, i + 1).filter((v) => v != null); return s.length ? Math.min(...s) : null; });
const rollMean = (x, w) => { const out = []; let s = 0; for (let i = 0; i < x.length; i++) { s += x[i]; if (i >= w) s -= x[i - w]; out.push(i + 1 < w ? null : s / w); } return out; };
// Tillståndsmaskin med hysteres; okänd indata (null) ger "av"
function hyst(n, on, off) {
  const s = new Array(n).fill(false); let st = false;
  for (let i = 0; i < n; i++) { const a = on(i), b = off(i); if (a == null && b == null) st = false; else if (!st && a) st = true; else if (st && b) st = false; s[i] = st; }
  return s;
}
const median = (a) => { if (!a.length) return null; const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
const f1 = (v, d = 1) => (v == null || !isFinite(v) ? '–' : v.toFixed(d));
const pct = (v, d = 1) => (v == null || !isFinite(v) ? '–' : (100 * v).toFixed(d) + ' %');

// ---------- Main ----------
const loaded = {};
for (const n of Object.keys(SOURCES)) loaded[n] = await load(n);
if (!loaded.SPX.data) { console.error('FEL: ingen S&P 500-serie. ' + loaded.SPX.src); process.exit(1); }
let capeM = {}; try { capeM = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'cape.json'), 'utf8')); } catch {}

const dates = Object.keys(loaded.SPX.data).sort().filter((d) => d >= '1988-01-01');
const N = dates.length;
const px = dates.map((d) => loaded.SPX.data[d]);
const [skew, vix, vxv, baa, tb] = ['SKEW', 'VIX', 'VXV', 'BAA10Y', 'DTB3'].map((n) => align(dates, loaded[n].data));
const cape = dates.map((d) => { const [y, m] = d.split('-').map(Number); const t = new Date(Date.UTC(y, m - 1 - CONFIG.capeLagMonths, 1)); return capeM[t.toISOString().slice(0, 7)] ?? null; });

const hi = rollMax(px, CONFIG.highDays), ma = rollMean(px, CONFIG.maDays);
const weak = px.map((p, i) => (hi[i] == null || ma[i] == null ? null : p <= (1 - CONFIG.weakFromHigh) * hi[i] && p < ma[i]));
const skewP = rollPct(skew), vixP = rollPct(vix);
const term = vix.map((v, i) => (v != null && vxv[i] != null ? v / vxv[i] : null));
const baaMin = rollMin(baa, CONFIG.creditLookback);
const rise = baa.map((b, i) => (b != null && baaMin[i] != null ? b - baaMin[i] : null));

const ch = {
  credit: hyst(N, (i) => (rise[i] == null ? null : rise[i] >= CONFIG.creditRiseOn), (i) => (rise[i] == null ? null : rise[i] < CONFIG.creditRiseOff)),
  valuation: hyst(N, (i) => (cape[i] == null || weak[i] == null ? null : cape[i] >= CONFIG.capeOn && weak[i]), (i) => (cape[i] == null || weak[i] == null ? null : cape[i] < CONFIG.capeOn || !weak[i])),
  A: hyst(N, (i) => (skewP[i] == null || weak[i] == null ? null : skewP[i] >= CONFIG.skewOn && weak[i]), (i) => (skewP[i] == null || weak[i] == null ? null : skewP[i] < CONFIG.skewOff || !weak[i])),
  B: hyst(N, (i) => { if (i < CONFIG.termOnDays - 1) return null; for (let j = i - CONFIG.termOnDays + 1; j <= i; j++) { if (term[j] == null) return null; if (term[j] < CONFIG.termOn) return false; } return true; }, (i) => (term[i] == null ? null : term[i] < CONFIG.termOff)),
  C: hyst(N, (i) => (vixP[i] == null ? null : vixP[i] >= CONFIG.vixOn), (i) => (vixP[i] == null ? null : vixP[i] < CONFIG.vixOff)),
};
let baseSrc = 'proxy: kreditkanal (BAA10Y-ökning) eller värderingskanal (CAPE ≥ 30 + prisvaghet)';
let base = ch.credit.map((c, i) => c || ch.valuation[i]);
if (BASELINE_FILE) {
  const b = align(dates, parseCSV(fs.readFileSync(BASELINE_FILE, 'utf8')));
  base = b.map((v) => v != null && v >= 0.5); baseSrc = `Riskwatch-larm från ${path.basename(BASELINE_FILE)}`;
}

// Utgångsläge: true = utanför aktier
function outState(alarm, rule, s) {
  const o = new Array(N).fill(false); let st = false, days = 0;
  for (let i = s; i < N; i++) {
    if (!st && alarm[i]) { st = true; days = 0; }
    else if (st) { days++; if (!alarm[i] && days >= rule.minDays && (!rule.needMA || (ma[i] != null && px[i] > ma[i]))) st = false; }
    o[i] = st;
  }
  return o;
}
// Signal vid stängning t, handel vid stängning t+1 => exponering för avkastning dag t+2
function simulate(out, s) {
  const w = new Array(N).fill(1), r = new Array(N).fill(0);
  for (let i = s + 2; i < N; i++) {
    w[i] = out[i - 2] ? 0 : 1;
    const cash = tb[i - 1] != null ? tb[i - 1] / 100 / 252 : 0;
    r[i] = w[i] * (px[i] / px[i - 1] - 1) + (1 - w[i]) * cash - (w[i] !== w[i - 1] && i > s + 2 ? CONFIG.cost : 0);
  }
  return { w, r };
}
function stats({ w, r }, s) {
  let eq = 1, peak = 1, mdd = 0, sum = 0, sq = 0, n = 0, outD = 0, sw = 0;
  const mon = {};
  for (let i = s + 2; i < N; i++) {
    eq *= 1 + r[i]; peak = Math.max(peak, eq); mdd = Math.min(mdd, eq / peak - 1);
    sum += r[i]; sq += r[i] * r[i]; n++; if (w[i] === 0) outD++; if (i > s + 2 && w[i] !== w[i - 1]) sw++;
    const m = dates[i].slice(0, 7); mon[m] = (mon[m] ?? 1) * (1 + r[i]);
  }
  const yrs = n / 252, vol = Math.sqrt(sq / n - (sum / n) ** 2) * Math.sqrt(252);
  return { cagr: eq ** (1 / yrs) - 1, vol, mdd, outShare: outD / n, switches: sw, mon };
}
function epFall(r, a, b) { let e = 1; for (let i = a + 1; i <= b; i++) e *= 1 + r[i]; return e - 1; }
const idxOf = (d) => { let i = dates.findIndex((x) => x >= d); return i < 0 ? null : i; };
function episodesIn(s) {
  return CONFIG.episodes.map(([name, p, t]) => ({ name, p: idxOf(p), t: idxOf(t) })).filter((e) => e.p != null && e.t != null && e.p - CONFIG.leadBefore >= s + 2 && e.t > e.p);
}
function falseAlarms(state, s) {
  let starts = 0, fals = 0;
  for (let i = Math.max(1, s); i < N; i++) if (state[i] && !state[i - 1]) {
    if (i + CONFIG.falseAlarmDays >= N) continue; starts++;
    const lo = Math.min(...px.slice(i + 1, i + 1 + CONFIG.falseAlarmDays));
    if (lo > (1 - CONFIG.falseAlarmDrop) * px[i]) fals++;
  }
  return { starts, fals };
}
function lead(state, e) {
  for (let i = e.p - CONFIG.leadBefore; i <= e.t; i++) if (state[i]) return i - e.p;
  return null;
}
const firstValid = (arr) => { const i = arr.findIndex((v) => v != null); return i < 0 ? null : i; };

function runSample(label, s, variants) {
  const rule = CONFIG.reentry.main;
  const res = { label, s, start: dates[s], eps: episodesIn(s), strat: {} };
  const bh = simulate(new Array(N).fill(false), s);
  res.strat.BH = { name: 'Köp och behåll', sim: bh, st: stats(bh, s) };
  const mk = (key, name, alarm, rl = rule) => { const sim = simulate(outState(alarm, rl, s), s); res.strat[key] = { name, sim, st: stats(sim, s), alarm }; };
  mk('base', 'Komposit (baslinje)', base);
  for (const v of variants) mk(v, `Komposit + ${v}`, base.map((b, i) => b || ch[v][i]));
  for (const v of variants) mk('only' + v, `${v} ensam`, ch[v]);
  // känslighet för återinträde
  res.sens = [rule, ...CONFIG.reentry.alts].map((rl) => {
    const row = { label: rl.label };
    for (const k of ['base', ...variants]) {
      const alarm = k === 'base' ? base : base.map((b, i) => b || ch[k][i]);
      const sim = simulate(outState(alarm, rl, s), s);
      row[k] = { st: stats(sim, s), med: median(res.eps.map((e) => epFall(sim.r, e.p, e.t))) };
    }
    return row;
  });
  // episodmått
  res.epRows = res.eps.map((e) => {
    const row = { name: e.name, peak: dates[e.p], trough: dates[e.t] };
    for (const [k, x] of Object.entries(res.strat)) row[k] = epFall(x.sim.r, e.p, e.t);
    row.lead = {}; for (const v of ['credit', 'valuation', ...variants]) row.lead[v] = lead(ch[v], e);
    row.baseOn = base.slice(e.p - CONFIG.leadBefore, e.t + 1).some(Boolean);
    row.incr = {}; for (const v of variants) row.incr[v] = !row.baseOn && ch[v].slice(e.p - CONFIG.leadBefore, e.t + 1).some(Boolean);
    return row;
  });
  // upside capture: månader där köp och behåll steg
  const bm = res.strat.BH.st.mon;
  for (const x of Object.values(res.strat)) {
    const up = Object.keys(bm).filter((m) => bm[m] > 1);
    const a = up.reduce((s2, m) => s2 + (x.st.mon[m] - 1), 0), b = up.reduce((s2, m) => s2 + (bm[m] - 1), 0);
    x.st.capture = b ? a / b : null;
  }
  // godkänt-kriterier
  res.crit = {};
  const imp = (k) => res.epRows.map((r) => r[k] - r.base);
  for (const v of variants) {
    const d = imp(v), med = median(d);
    const c1 = med != null && 100 * med >= CONFIG.pass.medianImprovePP;
    const extra = 100 * (res.strat[v].st.outShare - res.strat.base.st.outShare);
    const c2 = extra <= CONFIG.pass.maxExtraOutPP;
    const medC = variants.includes('C') && v !== 'C' ? median(imp('C')) : null;
    const c3 = v === 'C' ? null : medC == null ? null : med > medC;
    const loo = d.map((_, j) => median(d.filter((__, k) => k !== j)));
    const c4 = d.length > 1 && loo.every((m) => 100 * m >= CONFIG.pass.medianImprovePP);
    res.crit[v] = { med, extra, c1, c2, medC, c3, loo, c4, pass: c1 && c2 && c3 !== false && c4, n: d.length };
  }
  res.fa = {}; for (const v of ['credit', 'valuation', ...variants]) res.fa[v] = falseAlarms(ch[v], s);
  return res;
}

// Urval: huvudurval (A och C) och B-urval (VIX3M finns)
const sMainCand = [firstValid(vixP), firstValid(hi), loaded.SKEW.data ? firstValid(skewP) : null].filter((x) => x != null);
const sMain = Math.max(...sMainCand);
const mainVars = loaded.SKEW.data ? ['A', 'C'] : ['C'];
const samples = [runSample('Huvudurval (A och C)', sMain, mainVars)];
const fB = firstValid(term);
if (fB != null) samples.push(runSample('B-urval (VIX3M finns)', Math.max(fB, sMain), ['B', 'C']));

// ---------- Rapport ----------
const L = [];
const yn = (b) => (b == null ? '–' : b ? 'ja' : 'nej');
L.push('# Skew-kanal i Riskwatch: backtest', '');
L.push(`Körd ${new Date().toISOString().slice(0, 10)}. Upplägget frystes ${CONFIG.frozen} (se \`CONFIG\` i backtest.mjs). Inga ändringar i produktion har gjorts.`, '');
L.push('## Data', '', '| Serie | Källa | Första dag | Sista dag |', '|---|---|---|---|');
for (const n of Object.keys(SOURCES)) { const d = loaded[n].data; const k = d ? Object.keys(d).sort() : []; L.push(`| ${n} | ${loaded[n].src} | ${k[0] ?? '–'} | ${k.at(-1) ?? '–'} |`); }
L.push(`| CAPE | data/cape.json, ${CONFIG.capeLagMonths} månaders eftersläpning | | |`, '');
L.push(`Baslinje: ${baseSrc}.`);
if (!BASELINE_FILE) L.push('', '**OBS:** Baslinjen är en proxy, inte Riskwatch egna kanaler (funding-kanalen saknas helt). Kör med `--baseline` för den riktiga kompositen.');
if (!loaded.SKEW.data) L.push('', '**OBS:** SKEW kunde inte hämtas. Variant A är inte testad.');
if (!/SP500TR/.test(loaded.SPX.src)) L.push('', '**OBS:** S&P 500 är prisindex utan utdelningar. Avkastningsnivåer underskattas något; jämförelser mellan strategier påverkas lite.');
L.push('', 'Signal vid stängning t, handel vid stängning t+1, 10 bp per växling, kassa ger 3-månaders T-bill. Percentiler räknas bara på data fram till dag t.', '');

for (const S of samples) {
  const vs = Object.keys(S.crit);
  L.push(`## ${S.label}: från ${dates[S.s + 2]}`, '');
  L.push('### Helperiod', '', '| Strategi | CAGR | Vol | Max DD | Tid ute | Växlingar | Upside capture |', '|---|---|---|---|---|---|---|');
  for (const x of Object.values(S.strat)) L.push(`| ${x.name} | ${pct(x.st.cagr)} | ${pct(x.st.vol)} | ${pct(x.st.mdd)} | ${pct(x.st.outShare)} | ${x.st.switches} | ${pct(x.st.capture, 0)} |`);
  L.push('', `### Krisepisoder (avkastning från topp till botten, ${S.eps.length} st)`, '');
  const ks = Object.keys(S.strat);
  L.push('| Episod | Topp | Botten | ' + ks.map((k) => S.strat[k].name).join(' | ') + ' |', '|---|---|---|' + ks.map(() => '---|').join(''));
  for (const r of S.epRows) L.push(`| ${r.name} | ${r.peak} | ${r.trough} | ` + ks.map((k) => pct(r[k])).join(' | ') + ' |');
  L.push('', '### Ledtid och inkrementellt värde', '', 'Ledtid = handelsdagar från toppen till första larm (negativt = före toppen; – = inget larm från 63 dagar före toppen till botten). "Ensam" = kanalen larmade men baslinjen gjorde det inte.', '');
  const lv = ['credit', 'valuation', ...vs];
  L.push('| Episod | ' + lv.map((v) => `Ledtid ${v}`).join(' | ') + ' | ' + vs.map((v) => `${v} ensam`).join(' | ') + ' |', '|---|' + lv.map(() => '---|').join('') + vs.map(() => '---|').join(''));
  for (const r of S.epRows) L.push(`| ${r.name} | ` + lv.map((v) => r.lead[v] ?? '–').join(' | ') + ' | ' + vs.map((v) => yn(r.incr[v])).join(' | ') + ' |');
  L.push('', '### Falsklarm', '', `Larmstart som inte följs av ett fall på minst ${CONFIG.falseAlarmDrop * 100} % inom ${CONFIG.falseAlarmDays} handelsdagar.`, '', '| Kanal | Larmstarter | Falska | Andel |', '|---|---|---|---|');
  for (const [v, x] of Object.entries(S.fa)) L.push(`| ${v} | ${x.starts} | ${x.fals} | ${x.starts ? pct(x.fals / x.starts, 0) : '–'} |`);
  L.push('', '### Godkänt-kriterier (frysta)', '', '| Variant | Median förbättring per episod | 1. ≥ 5 p.e. | Extra tid ute | 2. ≤ 5 p.e. | 3. Slår C | 4. Håller utan valfri episod | Godkänd |', '|---|---|---|---|---|---|---|---|');
  for (const [v, c] of Object.entries(S.crit)) L.push(`| ${v} | ${f1(c.med * 100)} p.e. | ${yn(c.c1)} | ${f1(c.extra)} p.e. | ${yn(c.c2)} | ${c.c3 == null ? '–' : `${yn(c.c3)} (C: ${f1(c.medC * 100)})`} | ${yn(c.c4)} (min ${f1(Math.min(...c.loo) * 100)}) | **${yn(c.pass)}** |`);
  L.push('', '### Känslighet för återinträde', '', '| Regel | ' + ['base', ...vs].map((k) => `${k}: max DD / tid ute / median episod`).join(' | ') + ' |', '|---|' + ['base', ...vs].map(() => '---|').join(''));
  for (const r of S.sens) L.push(`| ${r.label} | ` + ['base', ...vs].map((k) => `${pct(r[k].st.mdd, 0)} / ${pct(r[k].st.outShare, 0)} / ${pct(r[k].med, 0)}`).join(' | ') + ' |');
  L.push('');
}
L.push('## Begränsningar', '',
  '- Få oberoende kriser; varje episod väger tungt. Kriterium 4 testar att resultatet inte hänger på en enda episod.',
  '- 2020 var ett hopp utan förvarning och bör inte driva slutsatsen.',
  '- Optionspriser innehåller riskpremier: hög skew betyder dyrt skydd, inte nödvändigtvis hög faktisk sannolikhet för fall.',
  '- Episoddatum, trösklar och hysteres är frysta val. Ändras de efter att resultaten setts blir testet retrospektivt.',
  '- Egna beräkningar; ingenting här är citerad forskning.', '');

fs.mkdirSync(OUT, { recursive: true });
fs.writeFileSync(path.join(OUT, 'rapport.md'), L.join('\n'));
const hdr = 'date,close,weak,skew,skew_pct,vix,vix_pct,vix_vix3m,baa_rise,cape_lag,credit,valuation,A,B,C,baseline';
const rows = dates.map((d, i) => [d, px[i], weak[i] == null ? '' : +weak[i], skew[i] ?? '', f1(skewP[i]), vix[i] ?? '', f1(vixP[i]), term[i] == null ? '' : term[i].toFixed(3), rise[i] == null ? '' : rise[i].toFixed(2), cape[i] ?? '', +ch.credit[i], +ch.valuation[i], +ch.A[i], +ch.B[i], +ch.C[i], +base[i]].join(','));
fs.writeFileSync(path.join(OUT, 'signaler.csv'), hdr + '\n' + rows.join('\n') + '\n');
console.log(`Klart: ${path.join(OUT, 'rapport.md')}`);
for (const S of samples) for (const [v, c] of Object.entries(S.crit)) console.log(`${S.label} | ${v}: median ${f1(c.med * 100)} p.e., extra tid ute ${f1(c.extra)} p.e., godkänd: ${yn(c.pass)}`);
