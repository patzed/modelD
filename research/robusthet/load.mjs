import fs from 'fs';
const W = process.env.W;
export function fred(id){const o={};for(const l of fs.readFileSync(`${W}/data/${id}.csv`,'utf8').trim().split('\n').slice(1)){const[d,v]=l.split(',');if(v&&v!=='.')o[d.slice(0,7)]=+v;}return o;}
export function gold(){const o={};for(const l of fs.readFileSync(`${W}/data/gold.csv`,'utf8').trim().split('\n').slice(1)){const[d,v]=l.split(',');o[d.slice(0,7)]=+v;}return o;}
export const CAPE = JSON.parse(fs.readFileSync('/home/user/modelD/data/cape.json'));
export const BT = JSON.parse(fs.readFileSync('/home/user/modelD/lib/backtest.json'));
