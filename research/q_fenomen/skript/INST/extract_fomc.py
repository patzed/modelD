# Extraherar FOMC-möten och konferenssamtal 1936-2020 ur fomchistoricalYYYY.htm (rubriker h5)
import re, csv, glob, os
D='/home/user/modelD/research/q_fenomen/data/INST/'
out=[]
for f in sorted(glob.glob(D+'fomc_hist/fomchistorical*.htm')):
    y=re.search(r'(\d{4})',os.path.basename(f)).group(1)
    t=open(f,encoding='utf-8',errors='replace').read()
    for h in re.findall(r'<h5[^>]*>(.*?)</h5>',t,re.S):
        h=re.sub(r'<[^>]+>|\s+',' ',h).strip()
        m=re.match(r'(.*?)\s+(Meeting|Conference Calls?|Conference Call|Unscheduled Meeting|Notation Vote|Meetings?)\s*-\s*(\d{4})',h)
        kind=m.group(2) if m else 'OKLAR'
        out.append((y,kind,h))
with open(D+'derived_fomc_events_1936_2020.csv','w',newline='') as fo:
    w=csv.writer(fo); w.writerow(['year','kind','heading']); w.writerows(out)
import collections
c=collections.Counter((r[0][:3]+'0s',r[1]) for r in out)
for k in sorted(c): print(k,c[k])
print([r for r in out if r[1]=='OKLAR'][:10])
