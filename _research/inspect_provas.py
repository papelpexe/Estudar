import requests, re, sys, io
from bs4 import BeautifulSoup
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
for url in ['https://www.enemwiki.com.br/provas','https://www.enemwiki.com.br/provas?ano=2024']:
    r=requests.get(url,timeout=40); soup=BeautifulSoup(r.text,'html.parser')
    print('\nURL', url, r.status_code, len(r.text))
    for tag in soup(['script','style','noscript']): tag.decompose()
    txt=soup.get_text('\n',strip=True)
    i=txt.find('Escolha sua prova'); print(txt[i:i+1300] if i>=0 else txt[:1200])
    links = []
    for a in soup.find_all('a', href=True):
        if '/provas/' in a['href'] and (a['href'], ' '.join(a.stripped_strings)[:60]) not in links: links.append((a['href'], ' '.join(a.stripped_strings)[:60]))
    print('links', len(links)); print('\n'.join(f'{h} :: {t}' for h,t in links[:25]))
    open('_research/page_provas.html','w',encoding='utf-8').write(r.text)
