// Prövning enligt prereg/PREREG_finansieringslakning_2026-12-13.md (sha256 37f53dd9…1defb). Bygger på test_lakning.mjs; bara läknings- och (för V4) sprickvillkoret ändras.
import fs from 'fs';
import { buildModel, months, add, ASSETS } from '/home/user/modelD/lib/model.js';
const D='/tmp/claude-0/s/614994498332/scratchpad/fred/';
const rd=(id)=>{const o={};for(const l of fs.readFileSync(D+id+'.csv','utf8').trim().split('\n').slice(1)){const[d,v]=l.split(',');if(v&&v!=='.'&&!isNaN(+v))o[d.slice(0,7)]=+v;}return o;};
const CPI=rd('CPIAUCNS'),LR=rd('GS10'),TB=rd('TB3MS'),SP=rd('BAA10YM'),GOLD=rd('gold');
const CAPE=JSON.parse(fs.readFileSync('/home/user/modelD/data/cape.json'));
const k=Object.keys(LR).filter((m)=>m in TB&&m in SP&&m in CAPE).sort().pop();
{const ks=Object.keys(CPI).sort();for(let i=1;i<ks.length;i++){const a=ks[i-1],b=ks[i],gap=months(a,b).slice(1,-1);gap.forEach((m,j)=>{CPI[m]=CPI[a]*Math.pow(CPI[b]/CPI[a],(j+1)/(gap.length+1));});}}
for(const s of [CPI,TB]){let lv=null;for(const m of months('1930-01',add(k,2))){if(m in s)lv=s[m];else if(lv!=null)s[m]=lv;}}
const md=buildModel({CAPE,LR,TB,SP,CPI});
const BT=JSON.parse(fs.readFileSync('/home/user/modelD/lib/backtest.json'));const BM=BT.months;

// --- egen fasmaskin, identisk med model.js utom läkningsvillkoret ---
const min=(a)=>Math.min(...a),max=(a)=>Math.max(...a);
const infl=(m)=>{const p=add(m,-12);return(m in CPI&&p in CPI)?(CPI[m]/CPI[p]-1)*100:null;};
const rpct=(s,m,y=30)=>{const ks=months(add(m,-12*y),m).filter(x=>x in s);if(ks.length<60)return null;const v=s[m];return 100*ks.filter(x=>s[x]<=v).length/ks.length;};
const stack=(m)=>{const i24=months(add(m,-24),m).map(infl);return [(rpct(CAPE,m)??0)>=80, infl(m)-min(i24)>=1.5, TB[m]-min(months(add(m,-36),m).map(x=>TB[x]))>=0.75, LR[m]-LR[add(m,-24)]>=0.75, min(months(add(m,-24),m).map(x=>LR[x]-TB[x]))<0].filter(Boolean).length;};
const min24=(m)=>min(months(add(m,-24),m).filter(x=>x in SP).map(x=>SP[x]));
const crack=(m)=>SP[m]-min24(m)>=0.4;
const cut=(m)=>TB[m]<=max(months(add(m,-12),m).map(x=>TB[x]))-1.0;
const HEAL={H:(PE,sp,M0)=>PE-sp>=0.5, V2:(PE,sp,M0)=>PE-sp>=0.5||sp<=M0+0.4};
// F(m): SP <= M0 + 0,4 och Y <= Y0, där Y = LR + SP (Baa-räntan) och Y0 = Y i sprickans startmånad
function phases(rule){const ph={},ev=[];let st='N',PE=null,M0=null,Y0=null,L=null,s0=null;
 for(const m of months('1955-01',k)){const s=stack(m);let p;
  if(st==='N'){p=s>=3?'Förvarning':'Expansion';
   let nyH=true; if(rule==='V4'&&L!==null){const mn=min(months(L,m).filter(x=>x in SP).map(x=>SP[x]));nyH=SP[m]-mn>=0.4;}
   if(s>=3&&crack(m)&&nyH){st='D';PE=SP[m];M0=min24(m);Y0=LR[m]+SP[m];s0=m;p='Spricka';}
   else if(rule==='V4'&&L!==null&&s>=3&&crack(m)&&!nyH) ev.push({blockerad:m});}
  else{PE=Math.max(PE,SP[m]);const viaH=PE-SP[m]>=0.5;
   const F=(rule==='V3'||rule==='V4')&&SP[m]<=M0+0.4&&LR[m]+SP[m]<=Y0;
   const viaV2=rule==='V2'&&SP[m]<=M0+0.4;
   if(viaH||F||viaV2){st='N';p='Läkning bekräftad';ev.push({start:s0,heal:m,via:viaH?'H':(F?'F':'V2'),M0,Y0});if(rule==='V4')L=viaH?null:m;}
   else if(PE-SP[m]>=0.2&&cut(m))p='Läkning börjar';else p='Spricka';}
  ph[m]=p;}phases.ev=phases.ev||{};phases.ev[rule]=ev;return ph;}
// allokering: samma som model.js signal(), men med variantens fas
function alloc(ph,m){const s=md.signal(m);const kk=s.dataMonth;const fl={...s.flag,EQ:ph[kk]==='Spricka'};
 const ok=ASSETS.filter(a=>!fl[a]).sort((a,b)=>s.er[b]-s.er[a]);const w=ok.length>1?{[ok[0]]:0.5,[ok[1]]:0.5}:{[ok[0]]:1};return {w,lev:'CASH' in w?1:1.5};}
const par=(y0,y1,n)=>{const c=y0/200,y=y1/200;return c/y*(1-(1+y)**-(2*n))+(1+y)**-(2*n)-1+y0/1200;};
const spxR={};BM.forEach((m,i)=>spxR[m]=BT.SPX[i]/(i?BT.SPX[i-1]:1)-1);
const R=(a,m)=>{const p=add(m,-1);if(a==='CASH')return TB[p]/1200;if(a==='BOND')return par(LR[p],LR[m],10);
 if(a==='CREDIT')return par(LR[p]+SP[p],LR[m]+SP[m],20)-0.005/12;if(a==='GOLD')return GOLD[m]/GOLD[p]-1;if(a==='EQ')return spxR[m];};
function run(rule){const ph=phases(rule);const out=[];let prev={};const al=[];
 for(const m of BM){const d=alloc(ph,m);const to=ASSETS.reduce((t,a)=>t+Math.abs((d.w[a]||0)-(prev[a]||0)),0)/2;
  const r=d.lev*Object.entries(d.w).reduce((t,[a,w])=>t+w*R(a,m),0)-(d.lev-1)*(TB[add(m,-1)]/1200+0.01/12)-0.001*to*d.lev;
  out.push(r);al.push(d);prev=d.w;}
 return {ph,r:out,al};}
const res={H:run('H'),V2:run('V2'),V3:run('V3'),V4:run('V4')};
// --- kontroll: H mot backtest.json ---
let allocDiff=0,maxLv=0;let lv=1;
BM.forEach((m,i)=>{const a=res.H.al[i],b=BT.alloc[m];if(JSON.stringify(Object.entries(a.w).sort())!==JSON.stringify(Object.entries(b.w).sort())||a.lev!==b.lev)allocDiff++;
 lv*=1+res.H.r[i];maxLv=Math.max(maxLv,Math.abs(lv/BT.D[i]-1));});
let phDiff=0;for(const m of months('1955-01',k))if(res.H.ph[m]!==md.phase[m])phDiff++;
console.log(`KONTROLL: fasavvikelser H mot model.js ${phDiff}, allokeringsavvikelser mot backtest.json ${allocDiff} av ${BM.length}, största relativa nivåavvikelse ${(maxLv*100).toFixed(3)} %`);
fs.writeFileSync('/tmp/claude-0/s/614994498332/scratchpad/fin_res.json',JSON.stringify({ev:phases.ev,Y:Object.fromEntries(months('1955-01',k).map(m=>[m,LR[m]+SP[m]])),SPs:SP,BM,res:Object.fromEntries(Object.entries(res).map(([k,v])=>[k,{r:v.r,al:v.al,ph:v.ph}])),spx:BM.map(m=>spxR[m])}));
