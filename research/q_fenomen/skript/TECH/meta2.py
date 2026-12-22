import sys,re,html
t=sys.stdin.read()
def g(p):
    m=re.search(p,t,re.S); return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',m.group(1)))).strip() if m else ''
print('ID:',sys.argv[1]); print('TITLE:',g(r'<title>(.*?) \| FRED')); print('UNITS:',g(r'Units:\s*&nbsp;(.*?)</')or g(r'Units: </span>(.*?)</'))
print('UPDATED:',g(r'Updated:(.*?)Next')); print('SOURCE:',g(r'Source:\s*</[^>]+>(.*?)</a>')); print('NOTES:',g(r'<meta name="dc.extra" content="(.*?)"')[:3000]); print()
