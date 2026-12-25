# Skriver RAW.csv: fil, webbadress, hämtad (UTC), sha256. Körs: python3 -I skriv_raw.py
import os, csv, hashlib, datetime as dt
BAS = os.path.dirname(os.path.abspath(__file__)); RA = os.path.join(BAS, 'raw')
FED = 'https://www.federalreserve.gov/'; EB = 'https://raw.githubusercontent.com/lezme/markuseberhardt/gh-pages/'; GH = 'https://raw.githubusercontent.com/'
U = {
 'brookings_20020722Graham.pdf': 'https://www.brookings.edu/wp-content/uploads/2016/06/20020722Graham.pdf',
 'brookings_pb106.pdf': 'https://www.brookings.edu/wp-content/uploads/2016/06/pb106.pdf',
 'brookings_gls_article.html': 'https://www.brookings.edu/articles/the-bigger-they-are-the-harder-they-fall-an-estimate-of-the-costs-of-the-crisis-in-corporate-governance/',
 'eberhardt_ANRR_new.pdf': EB + 'ANRR_new.pdf', 'eberhardt_backsliding_usa_delstater.pdf': EB + 'backsliding.pdf',
 'eberhardt_democracy_in_decline.pdf': EB + 'democracy_in_decline.pdf', 'eberhardt_democracy_over_night.pdf': EB + 'democracy_over_night.pdf',
 'eberhardt_drilling_down.pdf': EB + 'drilling_down.pdf',
 'fed_FOMC20020813gbpt120020807.pdf': FED + 'monetarypolicy/files/FOMC20020813gbpt120020807.pdf',
 'fed_FOMC20020813meeting.pdf': FED + 'monetarypolicy/files/FOMC20020813meeting.pdf',
 'fed_FOMC20020924gbpt120020918.pdf': FED + 'monetarypolicy/files/FOMC20020924gbpt120020918.pdf',
 'fed_mpr_200207.pdf': FED + 'boarddocs/hh/2002/july/FullReport.pdf', 'frbus_bulletin_199901.pdf': FED + 'pubs/bulletin/1999/0199lead.pdf',
 'hubbard_20020921.pdf': 'https://fraser.stlouisfed.org/files/docs/historical/cea/hubbard_20020921.pdf',
 'treasury_scholz_2008.pdf': 'https://home.treasury.gov/system/files/136/archive-documents/FinancialRestatements_1997_2006.pdf',
 'edgar/A_402_alla.jsonl': 'https://efts.sec.gov/LATEST/search-index (8-K, items=4.02, en fråga per månad; adress per rad i filen). FEL KOD I 40 AV 167 MÅNADER, använd inte som serie',
 'edgar/logg.txt': 'egen logg från hamta_edgar.py',
 'github/farr_aaer_dates.RData': GH + 'iangow/farr/main/data/aaer_dates.RData', 'github/farr_aaer_firm_year.rda': GH + 'iangow/farr/main/data/aaer_firm_year.rda',
 'github/farr_data.R': GH + 'iangow/farr/main/R/data.R',
 'github/jarfraud_AAER_firm_year.csv': GH + 'JarFraud/FraudDetection/master/AAER_firm_year.csv', 'github/jarfraud_README.md': GH + 'JarFraud/FraudDetection/master/README.md',
 'github/jarfraud_SAS_coding.pdf': GH + 'JarFraud/FraudDetection/master/SAS%20coding.pdf', 'github/jarfraud_data_FraudDetection_JAR2020.csv': GH + 'JarFraud/FraudDetection/master/data_FraudDetection_JAR2020.csv',
 'github/sdix_SDI_2.0.csv': GH + 'JYOuyang/sdix/main/SDI_2.0.csv', 'github/sdix_README.md': GH + 'JYOuyang/sdix/main/README.md',
 'fed_ferguson_20040522.html': FED + 'boarddocs/speeches/2004/20040522/default.htm', 'fed_greenspan_20020716.html': FED + 'boarddocs/hh/2002/july/testimony.htm',
 'vdem_utgivningsdatum.txt': 'egen anteckning ur sökutdrag, adresser i filen',
 'farr_aaer_dates.csv': 'härledd ur github/farr_aaer_dates.RData med exportera_ra.py',
 'vdem16_usa_urval.csv': 'härledd ur /home/user/vdeminstitute/vdemdata/data/vdem.RData (V-Dem v16.0) med exportera_ra.py',
 'vdem16_polyarchy_alla_lander.csv': 'härledd ur /home/user/vdeminstitute/vdemdata/data/vdem.RData (V-Dem v16.0) med exportera_ra.py'}
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
rader, saknar = [], []
for rot, _, filer in os.walk(RA):
    for f in filer:
        p = os.path.join(rot, f); n = os.path.relpath(p, RA)
        if n in U: u = U[n]
        elif n.startswith('nber_w'): u = 'https://www.nber.org/papers/' + n[5:-5]
        elif n.endswith('.txt') and n[:-4] + '.pdf' in U: u = 'härledd ur ' + n[:-4] + '.pdf med pdftotext'
        elif n == 'frbus_plain.txt': u = 'härledd ur frbus_bulletin_199901.pdf med pdftotext'
        else: u = ''; saknar.append(n)
        rader.append((n, u, dt.datetime.fromtimestamp(os.path.getmtime(p), dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), sha(p)))
k = '/home/user/vdeminstitute/vdemdata/data/vdem.RData'
if os.path.exists(k): rader.append((k, 'lokal kopia enligt uppdraget, V-Dem v16.0 (https://github.com/vdeminstitute/vdemdata); läst, inte kopierad', '', sha(k)))
with open(os.path.join(BAS, 'RAW.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['fil', 'webbadress', 'hamtad', 'sha256']); w.writerows(sorted(rader))
print(len(rader), 'filer, utan adress:', saknar)
