// Bygger Modell D-sidan: hämtar data, räknar signal, dagsprognos och exitkort, skriver till dist/.
// Körs av GitHub Actions varje kväll. Inga hemligheter behövs (FRED_API_KEY valfri).
import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
import { buildModel, add, months, ASSETS, NAMES } from '../lib/model.js';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const OUT = path.join(ROOT, 'dist');
const MON = { Jan: '01', Feb: '02', Mar: '03', Apr: '04', May: '05', Jun: '06', Jul: '07', Aug: '08', Sep: '09', Oct: '10', Nov: '11', Dec: '12' };
const MODEL_BUILT = '2026-11'; // händelser före detta är beräknade i efterhand

async function get(url) {
  for (let i = 0; i < 3; i++) {
    try {
      const r = await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0 (modell-d; github actions)' } });
      if (r.ok) return await r.text();
      if (r.status < 500) throw new Error(`${url}: ${r.status}`);
    } catch (e) { if (i === 2) throw e; }
    await new Promise((res) => setTimeout(res, 3000 * (i + 1)));
  }
}
// FRED: månadsserier nycklas YYYY-MM, dagsserier YYYY-MM-DD
async function fred(id, daily = false) {
  const out = {}, key = process.env.FRED_API_KEY;
  if (key) {
    const j = JSON.parse(await get(`https://api.stlouisfed.org/fred/series/observations?series_id=${id}&api_key=${key}&file_type=json`));
    for (const o of j.observations) if (o.value !== '.') out[daily ? o.date : o.date.slice(0, 7)] = +o.value;
  } else {
    for (const line of (await get(`https://fred.stlouisfed.org/graph/fredgraph.csv?id=${id}`)).trim().split('\n').slice(1)) {
      const [d, v] = line.split(','); if (v && v !== '.' && !isNaN(+v)) out[daily ? d : d.slice(0, 7)] = +v;
    }
  }
  if (Object.keys(out).length < 50) throw new Error(`FRED ${id}: för lite data`);
  return out;
}
// CAPE, i tur och ordning: multpl månadstabell, Shillers egen PE10-serie, senast sparade (data/cape.json).
// Båda källorna är samma underliggande Shiller-data; de skiljer sig i snitt 0,009 % över 922 gemensamma månader.
const capeRimlig = (o) => { const v = Object.values(o);
  return v.length >= 400 && v.every((x) => typeof x === 'number' && isFinite(x) && x > 2 && x < 80); };

async function capeMultpl() {
  const html = await get('https://www.multpl.com/shiller-pe/table/by-month'); const out = {};
  const re = /<td[^>]*>\s*([A-Z][a-z]{2}) \d{1,2}, (\d{4})\s*<\/td>\s*<td[^>]*>([\s\S]*?)<\/td>/g; let x;
  while ((x = re.exec(html))) {
    const n = x[3].replace(/<[^>]+>|&#x?[0-9a-f]+;|&[a-z]+;/gi, ' ').match(/-?\d+(\.\d+)?/);
    if (n && MON[x[1]]) { const k = `${x[2]}-${MON[x[1]]}`; if (!(k in out)) out[k] = +n[0]; }
  }
  if (!capeRimlig(out)) throw new Error('kunde inte läsa tabellen');
  return out;
}

// Reserv: Shillers Ie-data som underhållen CSV (kolumnen PE10 = CAPE), samma serie som multpl bygger på.
async function capeShiller() {
  const rows = (await get('https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv')).trim().split(/\r?\n/);
  const head = rows[0].split(','), iD = head.indexOf('Date'), iP = head.indexOf('PE10');
  if (iD < 0 || iP < 0) throw new Error('oväntade kolumner');
  const out = {};
  for (const l of rows.slice(1)) { const c = l.split(','), v = +c[iP];
    if (c[iD] && c[iP] && isFinite(v) && v > 0) out[c[iD].slice(0, 7)] = v; }
  if (!capeRimlig(out)) throw new Error('för lite eller orimlig data');
  return out;
}

async function cape() {
  const store = path.join(ROOT, 'data', 'cape.json');
  let saved = {}; try { saved = JSON.parse(fs.readFileSync(store)); } catch {}
  const fel = [];
  for (const [namn, hämta] of [['multpl.com', capeMultpl], ['Shillers PE10-serie', capeShiller]]) {
    try {
      const out = await hämta();
      fs.mkdirSync(path.dirname(store), { recursive: true }); fs.writeFileSync(store, JSON.stringify(out));
      return { CAPE: out, capeSource: fel.length ? `${namn} (reserv; ${fel.join('; ')})` : namn };
    } catch (e) { fel.push(`${namn} gick inte att läsa: ${e.message}`); }
  }
  if (!capeRimlig(saved)) throw new Error('CAPE: ' + fel.join('; '));
  return { CAPE: saved, capeSource: `sparad kopia (${fel.join('; ')})` };
}

process.on("unhandledRejection", (e) => { console.error("FEL:", e?.message || e); process.exit(1); });
async function gold() {
  try {
    const out = {};
    for (const line of (await get('https://eco3min.fr/dataset/gold-price.csv')).split(/\r?\n/)) {
      const m = line.match(/^\s*"?(\d{4})-(\d{2})(?:-\d{2})?"?\s*[,;]\s*"?([\d.]+)/);
      if (m) out[`${m[1]}-${m[2]}`] = +m[3];
    }
    if (Object.keys(out).length < 100) throw new Error('för lite data');
    return out;
  } catch (e) { console.error('Guld:', e.message); return {}; }
}
async function spxTR() {
  try {
    const j = JSON.parse(await get('https://query1.finance.yahoo.com/v8/finance/chart/%5ESP500TR?range=2y&interval=1d'));
    const r = j.chart.result[0], q = r.indicators.quote[0].close, out = {};
    r.timestamp.forEach((t, i) => { if (q[i] != null) out[new Date(t * 1000).toISOString().slice(0, 10)] = q[i]; });
    if (Object.keys(out).length < 100) throw new Error('för lite data');
    return out;
  } catch (e) { console.error('S&P 500 TR:', e.message); return {}; }
}
// --- Riskindikatorer: visas bara på sidan och påverkar inte besluten. Om en källa inte går att läsa visas det i stället. ---
// AI-korgen är låst 2026-12-05: de bolag i S&P 500 som räknas som direkt AI-/datacenterberoende (hårdvara och hyperscalers).
const AI_BASKET = ['NVDA', 'AVGO', 'MU', 'AMD', 'INTC', 'AMAT', 'LRCX', 'ANET', 'DELL', 'MSFT', 'AMZN', 'GOOGL', 'GOOG', 'META', 'ORCL', 'PLTR'];
const SAME_CO = { GOOG: 'GOOGL', 'BRK.B': 'BRK', 'BRKB': 'BRK', FOXA: 'FOX', NWSA: 'NWS' };
async function yahooAdj(sym) {
  const j = JSON.parse(await get(`https://query1.finance.yahoo.com/v8/finance/chart/${sym}?range=2y&interval=1d`));
  const r = j.chart.result[0], q = (r.indicators.adjclose?.[0]?.adjclose) || r.indicators.quote[0].close, out = {};
  r.timestamp.forEach((t, i) => { if (q[i] != null) out[new Date(t * 1000).toISOString().slice(0, 10)] = q[i]; });
  if (Object.keys(out).length < 260) throw new Error(`${sym}: för lite data`);
  return out;
}
function csvRow(line) {
  const out = []; let cur = '', q = false;
  for (const ch of line) { if (ch === '"') q = !q; else if (ch === ',' && !q) { out.push(cur); cur = ''; } else cur += ch; }
  out.push(cur); return out.map((s) => s.trim());
}
async function breadth() {
  try {
    const [RSP, SPY] = await Promise.all([yahooAdj('RSP'), yahooAdj('SPY')]);
    const d = Object.keys(SPY).filter((x) => x in RSP).sort(), ratio = d.map((x) => RSP[x] / SPY[x]), n = d.length - 1;
    const back = (arr, k) => arr[Math.max(0, n - k)];
    const ma200 = ratio.slice(-200).reduce((a, b) => a + b, 0) / Math.min(200, ratio.length);
    const ddFrom = (o) => { const v = d.slice(-252).map((x) => o[x]); return v[v.length - 1] / Math.max(...v) - 1; };
    return { source: 'Yahoo (RSP och SPY, justerat för utdelningar)', last: d[n],
      ch63: ratio[n] / back(ratio, 63) - 1, ch252: ratio[n] / back(ratio, 252) - 1, vsMa200: ratio[n] / ma200 - 1,
      ddRatio: ratio[n] / Math.max(...ratio.slice(-252)) - 1, ddSPY: ddFrom(SPY), ddRSP: ddFrom(RSP) };
  } catch (e) { return { error: e.message }; }
}
// Innehavsfiler: varje källa ger [{ t: ticker, w: vikt i procent }] och datum; den första som går att tolka används.
const BROWSER = { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36', Accept: 'text/csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,*/*;q=0.8', 'Accept-Language': 'en-US,en;q=0.9' };
async function getBuf(url, headers = BROWSER) {
  let last;
  for (let i = 0; i < 3; i++) {
    try {
      const r = await fetch(url, { headers, redirect: 'follow' });
      const buf = Buffer.from(await r.arrayBuffer());
      if (r.ok) return { buf, type: r.headers.get('content-type') || '' };
      last = new Error(`HTTP ${r.status}`); if (r.status < 500) break;
    } catch (e) { last = e; }
    await new Promise((res) => setTimeout(res, 3000 * (i + 1)));
  }
  throw last;
}
const snippet = (buf, type) => `${type || 'okänd typ'}, ${buf.length} byte, början: ${JSON.stringify(buf.subarray(0, 160).toString('latin1').replace(/\s+/g, ' '))}`;
const isoDate = (y, mon, d) => (MON[mon] ? `${y}-${MON[mon]}-${String(d).padStart(2, '0')}` : null);
async function ivvHoldings() {
  const { buf, type } = await getBuf('https://www.ishares.com/us/products/239726/ishares-core-sp-500-etf/1467271812596.ajax?fileType=csv&fileName=IVV_holdings&dataType=fund');
  const lines = buf.toString('utf8').replace(/^﻿/, '').split(/\r?\n/);
  const hi = lines.findIndex((l) => /^"?Ticker"?,/.test(l) && /Weight/.test(l));
  if (hi < 0) throw new Error(`hittar inte kolumnrubrikerna (${snippet(buf, type)})`);
  const H = csvRow(lines[hi]), iT = H.indexOf('Ticker'), iW = H.findIndex((h) => /^Weight/.test(h)), iA = H.indexOf('Asset Class');
  const m = (lines.slice(0, hi).find((l) => /as of/i.test(l)) || '').match(/([A-Z][a-z]{2})\s+(\d{1,2}),\s*(\d{4})/);
  const rows = [];
  for (const l of lines.slice(hi + 1)) {
    const c = csvRow(l); if (c.length < H.length - 2 || (iA >= 0 && c[iA] !== 'Equity')) continue;
    rows.push({ t: c[iT], w: parseFloat(c[iW].replace(/,/g, '')) });
  }
  return { source: 'iShares IVV (innehav)', asOf: m ? isoDate(m[3], m[1], m[2]) : null, rows };
}
// Minimal xlsx-läsare (zip + XML) utan beroenden
function unzip(buf) {
  let e = buf.length - 22; while (e >= 0 && buf.readUInt32LE(e) !== 0x06054b50) e--;
  if (e < 0) throw new Error('inte en zip-fil');
  const n = buf.readUInt16LE(e + 10); let p = buf.readUInt32LE(e + 16); const out = {};
  for (let i = 0; i < n; i++) {
    const method = buf.readUInt16LE(p + 10), csize = buf.readUInt32LE(p + 20), nl = buf.readUInt16LE(p + 28), xl = buf.readUInt16LE(p + 30), cl = buf.readUInt16LE(p + 32), off = buf.readUInt32LE(p + 42);
    const name = buf.subarray(p + 46, p + 46 + nl).toString('utf8');
    const ds = off + 30 + buf.readUInt16LE(off + 26) + buf.readUInt16LE(off + 28), data = buf.subarray(ds, ds + csize);
    out[name] = method === 8 ? zlib.inflateRawSync(data) : data; p += 46 + nl + xl + cl;
  }
  return out;
}
const xmlText = (s) => s.replace(/<[^>]+>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&amp;/g, '&');
function xlsxRows(buf) {
  const z = unzip(buf), ss = [];
  const sst = z['xl/sharedStrings.xml']?.toString('utf8') || '';
  for (const m of sst.matchAll(/<si>([\s\S]*?)<\/si>/g)) ss.push([...m[1].matchAll(/<t[^>]*>([\s\S]*?)<\/t>/g)].map((x) => xmlText(x[1])).join(''));
  const sheet = Object.keys(z).filter((k) => /^xl\/worksheets\/sheet\d+\.xml$/.test(k)).sort()[0];
  if (!sheet) throw new Error('inget kalkylblad');
  const col = (r) => r.replace(/\d+/g, '').split('').reduce((a, ch) => a * 26 + ch.charCodeAt(0) - 64, 0) - 1;
  return [...z[sheet].toString('utf8').matchAll(/<row[^>]*>([\s\S]*?)<\/row>/g)].map((row) => {
    const cells = [];
    for (const c of row[1].matchAll(/<c ([^>]*?)(?:\/>|>([\s\S]*?)<\/c>)/g)) {
      const r = (c[1].match(/r="([A-Z]+\d+)"/) || [])[1], t = (c[1].match(/t="(\w+)"/) || [])[1], body = c[2] || '';
      const v = (body.match(/<v>([\s\S]*?)<\/v>/) || [])[1];
      const val = t === 's' ? ss[+v] : t === 'inlineStr' ? xmlText((body.match(/<is>([\s\S]*?)<\/is>/) || ['', ''])[1]) : v != null ? xmlText(v) : '';
      cells[r ? col(r) : cells.length] = (val ?? '').trim();
    }
    return Array.from(cells, (x) => x ?? '');
  });
}
async function spyHoldings() {
  const { buf, type } = await getBuf('https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/holdings-daily-us-en-spy.xlsx');
  let rows; try { rows = xlsxRows(buf); } catch (e) { throw new Error(`${e.message} (${snippet(buf, type)})`); }
  const hi = rows.findIndex((r) => r.includes('Ticker') && r.some((x) => /^Weight/.test(x)));
  if (hi < 0) throw new Error(`hittar inte kolumnrubrikerna (${rows.length} rader)`);
  const iT = rows[hi].indexOf('Ticker'), iW = rows[hi].findIndex((x) => /^Weight/.test(x));
  const m = rows.slice(0, hi).flat().join(' ').match(/(\d{1,2})-([A-Z][a-z]{2})-(\d{4})/);
  const out = rows.slice(hi + 1).filter((r) => r[iT] && r[iT] !== '-' && !/^CASH|^US DOLLAR/i.test(r[iT])).map((r) => ({ t: r[iT], w: parseFloat(String(r[iW]).replace(/,/g, '')) }));
  return { source: 'State Street SPY (innehav)', asOf: m ? isoDate(m[3], m[2], m[1]) : null, rows: out };
}
async function concentration() {
  const histF = path.join(ROOT, 'data', 'concentration.csv');
  const readHist = () => { try { return fs.readFileSync(histF, 'utf8').trim().split('\n').slice(1).map((l) => l.split(',')).map(([date, top10, ai, source]) => ({ date, top10: +top10, ai: +ai, source })); } catch { return []; } };
  const errors = [];
  for (const [name, src] of [['iShares IVV', ivvHoldings], ['SSGA SPY', spyHoldings]]) {
    try {
      const { source, asOf: a, rows } = await src(), asOf = a || new Date().toISOString().slice(0, 10);
      const co = {}; let total = 0, ai = 0;
      for (const { t: t0, w } of rows) {
        const t = String(t0).toUpperCase().trim(); if (!t || isNaN(w)) continue;
        total += w; if (AI_BASKET.includes(t)) ai += w;
        const key = SAME_CO[t] || t; co[key] = (co[key] || 0) + w;
      }
      if (total < 90 || total > 101 || Object.keys(co).length < 400) throw new Error(`orimlig innehavsfil (summa ${total.toFixed(1)} %, ${Object.keys(co).length} bolag)`);
      const top = Object.entries(co).sort((x, y) => y[1] - x[1]).slice(0, 10);
      const top10 = top.reduce((s, [, w]) => s + w, 0) / 100, aiW = ai / 100;
      const hist = readHist().filter((h) => h.date !== asOf);
      hist.push({ date: asOf, top10, ai: aiW, source: name }); hist.sort((x, y) => x.date.localeCompare(y.date));
      fs.writeFileSync(histF, 'datum,topp10,ai_korg,källa\n' + hist.map((h) => [h.date, h.top10.toFixed(4), h.ai.toFixed(4), h.source || ''].join(',')).join('\n') + '\n');
      if (errors.length) console.error('Koncentration:', errors.join(' | '));
      return { source, asOf, top10, ai: aiW, top: top.map(([t, w]) => [t, w / 100]), basket: AI_BASKET, history: hist.slice(-400), ...(errors.length ? { note: errors.join(' | ') } : {}) };
    } catch (e) { errors.push(`${name}: ${e.message}`); }
  }
  console.error('Koncentration:', errors.join(' | '));
  const h = readHist();
  return { error: errors.map((x) => x.replace(/ \(.*$/, '')).join('; '), basket: AI_BASKET, ...(h.length ? { stale: h[h.length - 1], history: h.slice(-400) } : {}) };
}
async function funding() {
  try {
    const [IG, HY] = await Promise.all([fred('BAMLC0A0CM', true), fred('BAMLH0A0HYM2', true)]);
    const one = (o) => { const d = Object.keys(o).sort(), v = d.map((x) => o[x]), n = v.length - 1;
      return { last: d[n], value: v[n], ch63: v[n] - v[Math.max(0, n - 63)], min252: Math.min(...v.slice(-252)), pctile: v.filter((x) => x <= v[n]).length / v.length, years: (d.length / 252) }; };
    return { source: 'FRED (ICE BofA, optionsjusterade spreadar)', IG: one(IG), HY: one(HY) };
  } catch (e) { return { error: e.message }; }
}
const indP = Promise.all([breadth(), concentration(), funding()]).then(([b, c, f]) => ({ breadth: b, concentration: c, funding: f }));
const goldP = gold(), trP = spxTR();
const [LR, TB, SP, CPI, BAA10Y, DGS10, DTB3, SPX, capeR] = await Promise.all([
  fred('GS10'), fred('TB3MS'), fred('BAA10YM'), fred('CPIAUCNS'),
  fred('BAA10Y', true), fred('DGS10', true), fred('DTB3', true), fred('SP500', true), cape(),
]);
const { CAPE, capeSource } = capeR;

// datamånad k = senaste månad där alla månadsserier finns
const k = Object.keys(LR).filter((m) => m in TB && m in SP && m in CAPE).sort().pop();
const cpiLatest = Object.keys(CPI).sort().pop();
// KPI-luckor mitt i serien (t.ex. okt 2025, som BLS aldrig publicerade) interpoleras geometriskt mellan grannmånaderna
{ const ks = Object.keys(CPI).sort();
  for (let i = 1; i < ks.length; i++) { const a = ks[i - 1], b = ks[i], gap = months(a, b).slice(1, -1);
    gap.forEach((m, j) => { CPI[m] = CPI[a] * Math.pow(CPI[b] / CPI[a], (j + 1) / (gap.length + 1)); }); } }
for (const s of [CPI, TB]) { let lv = null; for (const m of months('1930-01', add(k, 2))) { if (m in s) lv = s[m]; else if (lv != null) s[m] = lv; } }

const M = buildModel({ CAPE, LR, TB, SP, CPI });
const now = M.signal(add(k, 1));
const history = months(add(k, -22), add(k, 1)).map((m) => { const s = M.signal(m); return { month: m, w: s.w, lev: s.lev, phase: s.phase }; });

// dagsprognos: innevarande månad hittills
const c = add(k, 1), inC = (o) => Object.keys(o).filter((d) => d.startsWith(c)).sort();
const avg = (o) => { const ks = inC(o); return ks.length ? ks.reduce((a, d) => a + o[d], 0) / ks.length : null; };
let nowcast = null;
const sp = avg(BAA10Y), lr = avg(DGS10), tb = avg(DTB3);
// CAPE för innevarande månad: multpl:s löpande värde, annars senast kända (framfört)
let capeNote = '';
if (!(c in CAPE)) { const lastK = Object.keys(CAPE).sort().pop(); CAPE[c] = CAPE[lastK]; capeNote = ` (CAPE för ${c} saknas; ${lastK} används)`; }
if (sp != null && lr != null && tb != null) {
  const S2 = { CPI, CAPE, LR: { ...LR, [c]: lr }, TB: { ...TB, [c]: tb }, SP: { ...SP, [c]: sp } };
  const pre = buildModel(S2).signal(add(c, 1)); const lastDay = inC(BAA10Y).pop();
  nowcast = { month: c, decisionFor: pre.month, tradingDays: inC(BAA10Y).length, lastDay,
    today: { spread: BAA10Y[lastDay], GS10: DGS10[inC(DGS10).pop()], CAPE: CAPE[c] }, monthAvg: { spread: sp, GS10: lr, TB3: tb }, signal: pre,
    changes: JSON.stringify(Object.entries(pre.w).sort()) !== JSON.stringify(Object.entries(now.w).sort()) || pre.lev !== now.lev };
}
// --- Uppföljning: låsta beslut och verkliga månadsresultat från start (dec 2026) ---
const START = '2026-12';
const decF = path.join(ROOT, 'data', 'decisions.json');
let decisions = {}; try { decisions = JSON.parse(fs.readFileSync(decF)); } catch {}
if (now.month >= START && !decisions[now.month]) decisions[now.month] = { w: now.w, lev: now.lev, phase: now.phase, decidedOn: new Date().toISOString().slice(0, 10), dataMonth: k };
fs.mkdirSync(path.dirname(decF), { recursive: true }); fs.writeFileSync(decF, JSON.stringify(decisions, null, 2));
const GOLD = await goldP, TR = await trP;
const DIV_M = 0.001; // reserv: ungefärlig utdelning 0,1 %/månad när totalavkastningsindex saknas
const trDays = Object.keys(TR).sort(), eqMethod = {};
const trEnd = (m) => { const d = trDays.filter((x) => x.startsWith(m)).pop(); return d ? TR[d] : null; };
const par = (y0, y1, n) => { const c = y0 / 200, y = y1 / 200; return c / y * (1 - (1 + y) ** -(2 * n)) + (1 + y) ** -(2 * n) - 1 + y0 / 1200; };
const spxDays = Object.keys(SPX).sort();
const monthEnd = (m) => { const d = spxDays.filter((x) => x.startsWith(m)).pop(); return d ? SPX[d] : null; };
const todayStr = new Date().toISOString().slice(0, 10);
const assetRet = (a, m) => { const p = add(m, -1);
  if (a === 'CASH') return TB[p] != null ? TB[p] / 1200 : null;
  if (a === 'BOND') return LR[p] != null && LR[m] != null ? par(LR[p], LR[m], 10) : null;
  if (a === 'CREDIT') return [LR[p], LR[m], SP[p], SP[m]].every((x) => x != null) ? par(LR[p] + SP[p], LR[m] + SP[m], 20) - 0.005 / 12 : null;
  if (a === 'GOLD') return GOLD[p] && GOLD[m] ? GOLD[m] / GOLD[p] - 1 : null;
  if (a === 'EQ') {
    if (`${add(m, 1)}-01` > todayStr) return null;
    const t0 = trEnd(p), t1 = trEnd(m);
    if (t0 && t1) { eqMethod[m] = 'total'; return t1 / t0 - 1; }
    const e0 = monthEnd(p), e1 = monthEnd(m);
    if (e0 && e1) { eqMethod[m] = 'pris+0,1%'; return e1 / e0 - 1 + DIV_M; }
    return null; } };
const results = []; let prevW = {}; const cum = { D: 1, SPX: 1, '60/40': 1 };
for (const m of Object.keys(decisions).filter((m) => m >= START).sort()) {
  const d = decisions[m]; if (`${add(m, 1)}-01` > todayStr) break; // månaden är inte slut
  const need = [...new Set([...Object.keys(d.w), 'EQ', 'BOND', 'CASH'])], r = {};
  for (const a of need) r[a] = assetRet(a, m);
  const missing = need.filter((a) => r[a] == null);
  if (missing.length) { results.push({ month: m, pending: missing }); break; }
  const to = ASSETS.reduce((t, a) => t + Math.abs((d.w[a] || 0) - (prevW[a] || 0)), 0) / 2;
  const rD = d.lev * Object.entries(d.w).reduce((t, [a, w]) => t + w * r[a], 0) - (d.lev - 1) * (TB[add(m, -1)] / 1200 + 0.01 / 12) - 0.001 * to * d.lev;
  const row = { month: m, eqMethod: eqMethod[m], w: d.w, lev: d.lev, D: rD, SPX: r.EQ, '60/40': 0.6 * r.EQ + 0.4 * r.BOND, assets: r };
  for (const kk of Object.keys(cum)) { cum[kk] *= 1 + row[kk]; row['cum_' + kk] = cum[kk] - 1; }
  results.push(row); prevW = d.w;
}
fs.writeFileSync(path.join(ROOT, 'data', 'results.csv'), 'månad,innehav,hävstång,D,S&P 500,60/40,D ackumulerat,S&P ackumulerat,60/40 ackumulerat\n' +
  results.filter((x) => !x.pending).map((x) => [x.month, Object.entries(x.w).map(([a, w]) => `${a} ${Math.round(w * 100)}%`).join(' + '), x.lev, x.D, x.SPX, x['60/40'], x.cum_D, x.cum_SPX, x['cum_60/40']].map((v) => typeof v === 'number' ? +v.toFixed(5) : v).join(',')).join('\n') + '\n');

const trInfo = trDays.length ? `S&P 500 totalavkastning (Yahoo ^SP500TR): senast ${trDays[trDays.length - 1]}.` : 'S&P 500 totalavkastning kunde inte hämtas; pris + 0,1 %/mån används.';
const goldInfo = Object.keys(GOLD).length ? `Guld (Världsbanken): ${Object.keys(GOLD).length} månader, senast ${Object.keys(GOLD).sort().pop()}.` : 'Guld: prisserien kunde inte hämtas.';
const latestData = { spread: Object.keys(BAA10Y).sort().pop(), rates: Object.keys(DGS10).sort().pop(), spx: Object.keys(SPX).sort().pop() };
const indicators = await indP;
const signal = { latestData, trInfo, indicators, goldInfo, results, resultsStart: START, generated: new Date().toISOString(), decisionFor: now.month, dataMonth: k, names: NAMES, assets: ASSETS, now, history, nowcast,
  notes: ['Beslutet gäller hela nästa månad. Byt innehav första handelsdagen.', 'Hävstång 1,5× innebär lån till ungefär kortränta + 1 procentenhet.',
    `Dagsdata från FRED (BAA10Y, DGS10, DTB3); ${nowcast?.tradingDays ?? 0} handelsdagar i månaden hittills. CAPE: ${capeSource}${capeNote}.`,
    cpiLatest < k ? `KPI för ${k} är inte publicerad än; ${cpiLatest} används.` : 'KPI är uppdaterad.'] };

// exitkort: S&P 500 mot ATH och D:s in/ut-byten i aktier (FRED har 10 års dagsdata)
const days = Object.keys(SPX).sort();
const athUpTo = (d) => { let a = null; for (const x of days) { if (x > d) break; if (!a || SPX[x] > a.level) a = { date: x, level: SPX[x] }; } return a; };
const events = []; let prevIn = null;
for (const m of months(add(days[0].slice(0, 7), 1), add(k, 1))) {
  const isIn = 'EQ' in M.signal(m).w;
  if (prevIn !== null && isIn !== prevIn) {
    const pd = days.filter((x) => x < `${m}-01`).pop();
    if (pd) events.push({ type: isIn ? 'entry' : 'exit', month: m, date: pd, level: SPX[pd], athThen: athUpTo(pd),
      ...(m <= MODEL_BUILT ? { note: 'Beräknat i efterhand: Modell D byggdes 24 nov. 2026, så inga faktiska affärer ligger bakom.' } : {}) });
  }
  prevIn = isIn;
}
const lastD = days[days.length - 1];
const spx = { source: 'FRED SP500 (officiella dagliga stängningar)', updated: new Date().toISOString().slice(0, 10),
  ath: athUpTo(lastD), last: { date: lastD, level: SPX[lastD] }, events: events.slice(-1) };
// Avkastning räknas aldrig från före uppföljningsstarten: basnivå = sista stängning före 1 dec. 2026.
const startDay = days.filter((x) => x < `${START}-01`).pop();
if (startDay) spx.start = { month: START, date: startDay, level: SPX[startDay] };

// skriv ut sidan
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(path.join(OUT, 'lib'), { recursive: true });
for (const f of fs.readdirSync(path.join(ROOT, 'site'))) fs.cpSync(path.join(ROOT, 'site', f), path.join(OUT, f), { recursive: true });
fs.copyFileSync(path.join(ROOT, 'lib', 'backtest.json'), path.join(OUT, 'lib', 'backtest.json'));
fs.writeFileSync(path.join(OUT, 'signal.json'), JSON.stringify(signal));
fs.writeFileSync(path.join(OUT, 'spx.json'), JSON.stringify(spx, null, 2));

// Skriv in byggstämpel och färsk reservdata i sidan och i service workern.
// Stämpeln byter cachenamn vid varje publicering, så gamla kopior rensas i stället för att bli kvar.
const stamp = signal.generated.replace(/\D/g, '').slice(0, 14);
const subst = (f, map) => {
  let s = fs.readFileSync(f, 'utf8');
  for (const [k, v] of Object.entries(map)) s = s.split(k).join(v);
  const kvar = s.match(/__[A-Z_]{3,}__/);
  if (kvar) throw new Error(`${path.basename(f)}: platshållaren ${kvar[0]} ersattes inte`);
  fs.writeFileSync(f, s);
};
subst(path.join(OUT, 'index.html'), { __FALLBACK__: JSON.stringify(signal), __SPX_FALLBACK__: JSON.stringify(spx), __BUILD__: stamp });
subst(path.join(OUT, 'sw.js'), { __BUILD__: stamp });
// daglig logg i repot (historik över varje dags beslut och prognos)
const logF = path.join(ROOT, 'data', 'log.csv');
if (!fs.existsSync(logF)) fs.writeFileSync(logF, 'datum,datamånad,beslut_för,beslut,hävstång,prognos_för,prognos,prognos_hävstång,baa10y,sp500\n');
const fmt = (w) => Object.entries(w).map(([a, v]) => `${a} ${Math.round(v * 100)}%`).join(' + ');
const today = signal.generated.slice(0, 10);
fs.writeFileSync(logF, fs.readFileSync(logF, 'utf8').split('\n').filter((l) => l && !l.startsWith(today)).join('\n') + '\n'); // en rad per dag
fs.appendFileSync(logF, [signal.generated.slice(0, 10), k, now.month, fmt(now.w), now.lev, nowcast?.decisionFor ?? '', nowcast ? fmt(nowcast.signal.w) : '', nowcast?.signal.lev ?? '', nowcast?.today.spread ?? '', SPX[lastD]].join(',') + '\n');
console.log(`Data ${k} | beslut ${now.month}: ${fmt(now.w)} ×${now.lev} | prognos ${nowcast?.decisionFor}: ${nowcast ? fmt(nowcast.signal.w) + ' ×' + nowcast.signal.lev : '-'} | S&P ${SPX[lastD]} (${lastD}) | CAPE ${capeSource}`);
