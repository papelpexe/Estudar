import requests, sys, io, re, json
from bs4 import BeautifulSoup
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
url = sys.argv[1] if len(sys.argv)>1 else 'https://www.enemwiki.com.br/questoes'
r = requests.get(url, timeout=40, headers={'User-Agent':'Mozilla/5.0'})
print('status', r.status_code, 'len', len(r.text))
open('_research/page_questoes.html','w',encoding='utf-8').write(r.text)
soup = BeautifulSoup(r.text, 'html.parser')
for tag in soup(['script','style','noscript']): tag.decompose()
text = soup.get_text('\n', strip=True)
print(text[:3500])
print('\n--- LINKS ---')
seen=set()
for a in soup.find_all('a', href=True):
    if a['href'] not in seen:
        seen.add(a['href']); print(a['href'][:200], '::', ' '.join(a.stripped_strings)[:60])
print('\n--- SELECTS/INPUTS ---')
for sel in soup.find_all(['select','input','button','form']):
    print(sel.name, {k:v for k,v in sel.attrs.items() if k in ('name','id','value','aria-label','placeholder','type')}, '::', ' '.join(sel.stripped_strings)[:140])
