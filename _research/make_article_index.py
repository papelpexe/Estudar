import requests, re, json, sys, io
from bs4 import BeautifulSoup
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
soup = BeautifulSoup(open('_research/page_conteudos.html',encoding='utf-8').read(),'html.parser')
arts=[]
for a in soup.find_all('a', href=True):
    h=a['href']
    if re.match(r'^/conteudos/[a-z]+/[a-z0-9-]+$', h):
        title = ''
        for hh in a.find_all(['h2','h3','h4']):
            title = hh.get_text(' ',strip=True); break
        if not title: continue
        if any(x['href']==h for x in arts): continue
        subj = h.split('/')[2]
        arts.append({'href':h,'subject':subj,'slug':h.split('/')[3],'title':title})
json.dump(arts, open('_research/articles.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
# print grouped by subject
for subj in ['matematica','fisica','quimica','biologia','historia','geografia','filosofia','sociologia','linguagens']:
    xs=[a for a in arts if a['subject']==subj]
    print(f'\n== {subj} ({len(xs)})')
    for a in xs: print(' ', a['slug'], '=>', a['title'])
