"""Skriver RAW.csv: varje fil i raw/ med webbadress, hämtningstid (UTC, filens tidsstämpel) och sha256. Körs: python3 -I raw_lista.py"""
import csv, hashlib, html, pathlib, re, datetime as dt
HAR = pathlib.Path(__file__).resolve().parent; RAW = HAR / 'raw'
FED, BIS, DAL, SF, NY, FR = 'https://www.federalreserve.gov', 'https://www.bis.org/publications', 'https://www.dallasfed.org/-/media/documents/research', 'https://www.frbsf.org/wp-content/uploads', 'https://www.newyorkfed.org', 'https://fraser.stlouisfed.org'
FAST = {'bis/ws_dsr_bulk.zip': 'https://data.bis.org/static/bulk/WS_DSR_csv_flat.zip', 'dal/0708data.xlsx': DAL + '/economics/2025/0708data.xlsx', 'dal/wp2407.pdf': DAL + '/papers/2024/wp2407.pdf', 'dal/wp2407r.pdf': DAL + '/papers/2024/wp2407r1.pdf',
        'dsr/bull1003.pdf': FED + '/pubs/bulletin/2003/1003lead.pdf', 'dsr/dsr_about.htm': FED + '/releases/DSR/about.htm', 'dsr/dsr_index.htm': FED + '/releases/dsr/', 'dsr/feed_DSR.html': FED + '/feeds/DSR.html', 'dsr/housedebt_about.htm': FED + '/releases/housedebt/about.htm', 'dsr/housedebt_default.htm': FED + '/releases/housedebt/default.htm',
        'feds/200012abs.html': FED + '/pubs/feds/2000/200012/200012abs.html', 'feds/200012pap.pdf': FED + '/pubs/feds/2000/200012/200012pap.pdf', 'feds/200752abs.html': FED + '/pubs/feds/2007/200752/200752abs.html', 'feds/200752pap.pdf': FED + '/pubs/feds/2007/200752/200752pap.pdf', 'feds/201044pap.pdf': FED + '/pubs/feds/2010/201044/201044pap.pdf',
        'feds2025057.zip': FED + '/econres/feds/files/feds2025057.zip', 'feds2025057pap.pdf': FED + '/econres/feds/files/2025057pap.pdf', 'hplfs_time_series.csv': FED + '/econres/feds/files/hplfs_time_series.csv', 'hplfs_time_series_desc.txt': FED + '/econres/feds/files/hplfs_time_series_desc.txt',
        'fn_delev_20150406.html': FED + '/econresdata/notes/feds-notes/2015/deleveraging-and-recent-trends-in-household-debt-20150406.html', 'quarterly_tfp.xlsx': SF + '/quarterly_tfp.xlsx', 'wb_SP.POP.1564.TO_USA.json': 'https://api.worldbank.org/v2/country/USA/indicator/SP.POP.1564.TO?format=json&per_page=200',
        'msv/frbstl_tippingpoints2017_mian.pdf': FR + '/files/docs/publications/frbsl_cd/frbstl_tippingpoints2017_mian.pdf', 'nyfed/ci3-3.pdf': NY + '/medialibrary/media/research/current_issues/ci3-3.pdf', 'nyfed/sr602.pdf': NY + '/medialibrary/media/research/staff_reports/sr602.pdf', 'nyfed/sr602.html': NY + '/research/staff_reports/sr602.html',
        'sf/el2010-26-1.png': SF + '/sites/4/el2010-26-1.png', 'sf/el2010-26-2.png': SF + '/sites/4/el2010-26-2.png', 'kal/fraser/it_1999_december.pdf': FR + '/docs/releases/bls/bls_employnews_199912.pdf', 'kal/fraser/it_496971.html': FR + '/title/employment-situation-144/april-1971-496971'}
EGNA = {'bis/t2_1098_rot.png': 'egen bild av raw/bis/wp1098.pdf, pdf-sida 19', 'bis/wp501_fig10-48.png': 'egen bild av raw/bis/wp501.pdf, pdf-sida 48', 'bis/wp501_fig3-30.png': 'egen bild av raw/bis/wp501.pdf, pdf-sida 30', 'dal/wp2407r_fig9_crop.png': 'egen bild av raw/dal/wp2407r.pdf, pdf-sida 33',
        'kal/fraser/stickprov.txt': 'eget utdrag, hamta_fraser_stickprov.py', 'nyfed/ci3-3_flow.txt': 'egen text ur raw/nyfed/ci3-3.pdf'}
slug = {}
for f in sorted((RAW / 'kal/fraser').glob('es_*.html')):
    for m in re.finditer(r'/title/employment-situation-144/((january|february|march|april|may|june|july|august|september|october|november|december)-(\d{4})-(\d+))', f.read_text('utf8', 'replace')): slug.setdefault(f'it_{m[3]}_{m[2]}.html', m[1])


def adress(p):
    n = p.relative_to(RAW).as_posix()
    if n in FAST: return FAST[n]
    if n in EGNA: return EGNA[n]
    if n.startswith('feds/maki/'): return 'egen bild av raw/feds/200012pap.pdf'
    if n.startswith('feds2025057_zip/'): return 'uppackad ur raw/feds2025057.zip' if p.suffix == '.html' else 'egen text ur raw/feds2025057.zip'
    if p.suffix == '.txt':
        k = [p.with_suffix('.html')] if p.with_name(p.stem + '_pdf.txt').exists() else [q for q in (p.with_suffix('.pdf'), p.with_name(p.stem.removesuffix('_pdf') + '.pdf'), p.with_suffix('.html'), p.with_suffix('.htm')) if q.exists()]
        return f'egen text ur raw/{k[0].relative_to(RAW).as_posix()}'
    m = re.fullmatch(r'(?:fred_|fredkat/)(\w+)\.csv', n)
    if m: return f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={m[1]}'
    m = re.fullmatch(r'kal/fraser/es_(\d{4}s)\.html', n)
    if m: return f'{FR}/title/employment-situation-144?browse={m[1]}'
    if n.startswith('kal/fraser/'): return f'{FR}/title/employment-situation-144/{slug[p.name]}'
    if re.fullmatch(r'feds/\d+pap\.pdf', n): return f'{FED}/econres/feds/files/{p.name}'
    if re.fullmatch(r'sf/(el|wp)\d.*\.pdf', n): return f'{SF}/{p.name}'
    if re.fullmatch(r'bis/wp\d+\.pdf', n): return adress(p.with_suffix('.html')) + '.pdf'
    t = p.read_text('utf8', 'replace')
    for tagg in (r'(?i)<link[^>]*rel="?canonical"?[^>]*>', r'(?i)<meta[^>]*property="og:url"[^>]*>'):          # sidans egen uppgift om sin adress
        m = re.search(tagg, t); m = m and re.search(r'https?://[^" >]*', m[0])
        if m: return html.unescape(m[0])
    return 'OKÄND'


rad = []
for p in sorted(q for q in RAW.rglob('*') if q.is_file()):
    rad.append((f'raw/{p.relative_to(RAW).as_posix()}', adress(p), dt.datetime.fromtimestamp(p.stat().st_mtime, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), hashlib.sha256(p.read_bytes()).hexdigest()))
assert all(r[1] != 'OKÄND' for r in rad), [r[0] for r in rad if r[1] == 'OKÄND']
with open(HAR / 'RAW.csv', 'w', newline='', encoding='utf8') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(('fil', 'webbadress', 'hamtad', 'sha256')); w.writerows(rad)
print(len(rad), 'filer i RAW.csv')
