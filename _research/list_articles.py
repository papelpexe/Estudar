import requests, re, json, sys, io
from bs4 import BeautifulSoup
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
r = requests.get('https://www.enemwiki.com.br/conteudos', timeout=60)
print(r.status_code, len(r.text))
open('_research/page_conteudos.html','w',encoding='utf-8').write(r.text)
soup = BeautifulSoup(r.text,'html.parser')
arts=[]
for a in soup.find_all('a', href=True):
    h=a['href']
    if re.match(r'^/conteudos/[a-z]+/[a-z0-9-]+$', h):
        title = ''
        for hh in a.find_all(['h2','h3','h4']):
            title = hh.get_text(' ',strip=True); break
        if not title: title = a.get('title','') or ' '.join(a.stripped_strings)[:80]
        if (h,title) not in arts: arts.append((h,title))
print('articles found', len(arts))
for h,t in arts: print(h, '=>', t[:120])
