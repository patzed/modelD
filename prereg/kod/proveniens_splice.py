# Skarvar: 1973–79 med en extra månads eftersläpning (som backtest.json), 1980– som i dag. Beskrivande, ingen dom.
import json,sys,importlib.util
S=sys.argv[1]
J0=json.load(open(S+'/lakning_res_lag0.json'));J1=json.load(open(S+'/lakning_res_lag1.json'))
BT=json.load(open('/home/user/modelD/lib/backtest.json'));BM=J0['BM']
cut=BM.index('1980-01')
res={k:{'r':J1['res'][k]['r'][:cut]+J0['res'][k]['r'][cut:],'al':J1['res'][k]['al'][:cut]+J0['res'][k]['al'][cut:],'ph':J0['res'][k]['ph']} for k in ['H','V1','V2']}
key=lambda a:(tuple(sorted(a['w'].items())),a['lev'])
d=[BM[i] for i in range(len(BM)) if key(res['H']['al'][i])!=key(BT['alloc'][BM[i]])]
lv=1;mx=0
for i,m in enumerate(BM):lv*=1+res['H']['r'][i];mx=max(mx,abs(lv/BT['D'][i]-1))
print(f'KONTROLL skarvad H mot backtest.json: {len(d)} avvikande allokeringar {d}, största relativa nivåavvikelse {mx*100:.3f} %')
json.dump({'BM':BM,'res':res,'spx':J0['spx']},open(S+'/lakning_res.json','w'))
