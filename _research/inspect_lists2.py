import requests, re, sys, io, json
from bs4 import BeautifulSoup
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

for subj in ['biologia','fisica','quimica','matematica','linguagens','historia','geografia','filosofia','sociologia','redacao']:
    url = f'https://www.enemwiki.com.br/listas/{subj}'
    r = requests.get(url, timeout=40)
    t = r.text
    slugs = sorted(set(re.findall(r'/listas/[a-z0-9-]+', t)) - {'/listas/' + subj, '/listas'})
    print(f'\n== {subj} status={r.status_code} len={len(t)} slugs={len(slugs)}')
    if not slugs: continue
    # parse anchors for title
    soup = BeautifulSoup(t, 'html.parser')
    titles = {}
    for a in soup.find_all('a', href=True):
        if a['href'].startswith('/listas/'):
            titles[a['href']] = ' '.join(a.stripped_strings)
    # RSC fallback: find "titulo" or names near slug
    t2 = t.replace('\\"', '"')
    for sm in slugs:
        title = titles.get(sm, '')
        if not title:
            # search escaped and unescaped for title-bearing object
            for m in list(re.finditer(re.escape(sm), t2))[:4]:
                seg = t2[max(0, m.start()-400):m.start()+900]
                mm = re.search(r'"(?:titulo|title|nome)":"([^"]{3,140})"', seg)
                if mm:
                    title = mm.group(1); break
        print(f'  {sm} || {title[:130]}')
