// Prövar om backtest.json kan förklaras av en extra månads eftersläpning i en indataserie (beskrivande).
import fs from 'fs';
import { buildModel, months, add } from '/home/user/modelD/lib/model.js';
const S=process.argv[2]; const D=S+'/fred/';
const rd=(id)=>{const o={};for(const l of fs.readFileSync(D+id+'.csv','utf8').trim().split('\n').slice(1)){const[d,v]=l.split(',');if(v&&v!=='.'&&!isNaN(+v))o[d.slice(0,7)]=+v;}return o;};
const base=()=>{const CPI=rd('CPIAUCNS'),LR=rd('GS10'),TB=rd('TB3MS'),SP=rd('BAA10YM');const CAPE=JSON.parse(fs.readFileSync('/home/user/modelD/data/cape.json'));
 const k=Object.keys(LR).filter((m)=>m in TB&&m in SP&&m in CAPE).sort().pop();
 for(const s of [CPI,TB]){let lv=null;for(const m of months('1930-01',add(k,2))){if(m in s)lv=s[m];else if(lv!=null)s[m]=lv;}}
 return {CAPE,LR,TB,SP,CPI};};
const shift=(s,n)=>{const o={};for(const m in s)o[add(m,n)]=s[m];return o;};
const BT=JSON.parse(fs.readFileSync('/home/user/modelD/lib/backtest.json'));const BM=BT.months;
const key=(a)=>JSON.stringify([Object.entries(a.w).sort(),a.lev]);
function test(lbl,mod){const X=base();mod(X);const md=buildModel(X);const d=[];
 for(const m of BM){const s=md.signal(m);if(key({w:s.w,lev:s.lev})!==key(BT.alloc[m]))d.push(m);}
 const a=d.filter(m=>m<'1980'),b=d.filter(m=>m>='1980');console.log(`| ${lbl} | ${d.length} | ${a.length} | ${b.length} | ${d.slice(0,12).join(', ')}${d.length>12?' …':''} |`);}
console.log('| Indata | Avvikande månader | varav 1973–79 | varav 1980– | Månader |');console.log('|---|---|---|---|---|');
test('Som i dag',()=>{});
for(const s of ['CPI','CAPE','LR','TB','SP'])test(`${s} en månad senare`,(X)=>{X[s]=shift(X[s],1);});
test('Alla serier en månad senare',(X)=>{for(const s of ['CPI','CAPE','LR','TB','SP'])X[s]=shift(X[s],1);});
