"""Rödteam INST: egenskaper hos kandidaten FR-IFR (Federal Register, RULE-dokument vars action börjar med
'Interim final rule', Fed/Treasury/FDIC/OCC, publiceringsdag). Bara beskrivning, ingen jämförelse med state.
python3 -I rodteam_INST_ifr.py"""
import json, glob, re, collections, datetime as dt, statistics as st
D = '/home/user/modelD/research/q_fenomen/data/INST/rodteam_fr_ifr/'
docs = {}
for f in glob.glob(D + '*.json'):
    for r in json.load(open(f)).get('results', []): docs[r['document_number']] = r
print('unika RULE-dokument:', len(docs))
ifr = [r for r in docs.values() if re.match(r'\s*interim final rule', r.get('action') or '', re.I)]
print('IFR:', len(ifr))
pub = [dt.date.fromisoformat(r['publication_date']) for r in ifr]
yr = collections.Counter(d.year for d in pub); print('per år:', dict(sorted(yr.items())))
mon = collections.Counter(d.month for d in pub); print('per månad:', dict(sorted(mon.items())))
retro = [r for r in ifr if r.get('effective_on') and r['effective_on'] < r['publication_date']]
print('IFR med ikraftträdande FÖRE publicering (PIT-fälla om effective_on används):', len(retro))
for r in sorted(retro, key=lambda r: r['publication_date'])[:15]: print('  ', r['publication_date'], 'eff', r['effective_on'], r['title'][:70])
days = collections.Counter(pub); print('dagar med >=1 IFR:', len(days), 'max per dag', max(days.values()))
# Rutin-IFR: inflationsjustering av civila böter m.m.
rut = [r for r in ifr if re.search(r'inflation adjustment|civil money penalt|civil monetary penalt|technical amendment|conforming', r['title'], re.I)]
print('IFR med rutintitel (inflationsjustering/teknisk):', len(rut))
# Utan Treasury (Treasury-RULE innehåller OFAC-sanktioner, FinCEN, skatte-/hälsoregler)
def ag(r): return {a.get('slug') for a in (r.get('agencies') or []) if isinstance(a, dict)}
bank = [r for r in ifr if ag(r) & {'federal-reserve-system', 'federal-deposit-insurance-corporation', 'comptroller-of-the-currency'}]
tre_only = [r for r in ifr if not (ag(r) & {'federal-reserve-system', 'federal-deposit-insurance-corporation', 'comptroller-of-the-currency'})]
print('IFR Fed/FDIC/OCC (minst en):', len(bank), '| bara Treasury:', len(tre_only),
      '| varav sanktion/OFAC i titel:', sum(bool(re.search(r'sanction|OFAC|Assets Control', r['title'], re.I)) for r in tre_only))
print('Fed/FDIC/OCC IFR per år:', dict(sorted(collections.Counter(r['publication_date'][:4] for r in bank).items())))
print('Fed/FDIC/OCC IFR unika publiceringsdagar:', len({r['publication_date'] for r in bank}))
