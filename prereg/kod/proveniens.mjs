// Proveniensundersökning 1973–79 (beskrivande, ingen dom). Kör efter test_lakning.mjs.
import fs from 'fs';
import { buildModel, months, add, ASSETS } from '/home/user/modelD/lib/model.js';
const S=process.argv[2]; const D=S+'/fred/';
const rd=(id)=>{const o={};for(const l of fs.readFileSync(D+id+'.csv','utf8').trim().split('\n').slice(1)){const[d,v]=l.split(',');if(v&&v!=='.'&&!isNaN(+v))o[d.slice(0,7)]=+v;}return o;};
const CPI=rd('CPIAUCNS'),LR=rd('GS10'),TB=rd('TB3MS'),SP=rd('BAA10YM'),GOLD=rd('gold');
const CAPE=JSON.parse(fs.readFileSync('/home/user/modelD/data/cape.json'));
const k=Object.keys(LR).filter((m)=>m in TB&&m in SP&&m in CAPE).sort().pop();
{const ks=Object.keys(CPI).sort();for(let i=1;i<ks.length;i++){const a=ks[i-1],b=ks[i],gap=months(a,b).slice(1,-1);gap.forEach((m,j)=>{CPI[m]=CPI[a]*Math.pow(CPI[b]/CPI[a],(j+1)/(gap.length+1));});}}
for(const s of [CPI,TB]){let lv=null;for(const m of months('1930-01',add(k,2))){if(m in s)lv=s[m];else if(lv!=null)s[m]=lv;}}
const md=buildModel({CAPE,LR,TB,SP,CPI});
const BT=JSON.parse(fs.readFileSync('/home/user/modelD/lib/backtest.json'));const BM=BT.months;
const par=(y0,y1,n)=>{const c=y0/200,y=y1/200;return c/y*(1-(1+y)**-(2*n))+(1+y)**-(2*n)-1+y0/1200;};
const spxR={};BM.forEach((m,i)=>spxR[m]=BT.SPX[i]/(i?BT.SPX[i-1]:1)-1);
const R=(a,m)=>{const p=add(m,-1);if(a==='CASH')return TB[p]/1200;if(a==='BOND')return par(LR[p],LR[m],10);
 if(a==='CREDIT')return par(LR[p]+SP[p],LR[m]+SP[m],20)-0.005/12;if(a==='GOLD')return GOLD[m]/GOLD[p]-1;if(a==='EQ')return spxR[m];};
const sig={},ret={};
for(const m of BM){const s=md.signal(m);sig[m]={er:s.er,flag:s.flag,rank:s.rank,phase:s.phase,dataMonth:s.dataMonth};ret[m]=Object.fromEntries(ASSETS.map(a=>[a,R(a,m)]));}
fs.writeFileSync(S+'/prov.json',JSON.stringify({sig,ret,gold:Object.fromEntries(months('1971-01','1980-12').map(m=>[m,GOLD[m]??null]))}));
