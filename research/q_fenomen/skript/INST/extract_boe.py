# Extraherar Bank Rate (D1, daglig 1833-2017) och Issue Department fiduciary issue (W1, veckovis 1844-) ur BoE Millennium v3.1
import openpyxl, csv, datetime as dt, sys
D='/home/user/modelD/research/q_fenomen/data/INST/'
wb=openpyxl.load_workbook(D+'boe_millennium.xlsx',read_only=True,data_only=True)
ws=wb['D1. Official Interest Rates']
out=[]
for r in ws.iter_rows(min_row=9,values_only=True):
    if r[0] is None or r[2] is None: continue
    d=r[0]
    if isinstance(d,str): d=dt.datetime.strptime(d,'%d/%m/%Y')
    out.append((d.date().isoformat(),r[2]))
with open(D+'derived_boe_bankrate_daily_1833_2017.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['date','bank_rate']); w.writerows(out)
print('D1',len(out),out[0],out[-1])
ws=wb['W1. Issue Department']
out=[]
for r in ws.iter_rows(min_row=8,values_only=True):
    if r[0] is None: continue
    d=r[0]
    try:
        if isinstance(d,str): d=dt.datetime.strptime(d.strip(),'%d/%m/%Y')
    except ValueError: continue
    out.append((d.date().isoformat(),r[1],r[2],r[5],r[8],r[9]))
with open(D+'derived_boe_issue_dept_weekly.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['date','coin_bullion_total','gold_coin_bullion','govt_securities_total','other_securities','fiduciary_issue']); w.writerows(out)
print('W1',len(out),out[0],out[-1])
