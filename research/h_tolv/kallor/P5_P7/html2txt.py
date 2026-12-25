import sys,re,html
t=open(sys.argv[1],encoding='utf8',errors='replace').read()
t=re.sub(r'(?is)<(script|style|noscript).*?</\1>','',t)
t=re.sub(r'(?i)<br\s*/?>|</p>|</h\d>|</li>|</tr>|</div>','\n',t)
t=re.sub(r'(?i)</t[dh]>',' | ',t)
t=html.unescape(re.sub(r'<[^>]+>','',t))
t=re.sub(r'[ \t\xa0]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
print(t)
