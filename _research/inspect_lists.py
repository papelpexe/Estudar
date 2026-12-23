import requests, re, json, sys, io
from bs4 import BeautifulSoup
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

for path in ['/listas', '/listas/biologia', '/listas/fisica', '/listas/quimica', '/listas/matematica', '/listas/linguagens', '/listas/historia']:
    url = 'https://www.enemwiki.com.br' + path
    r = requests.get(url, timeout=40, headers={'User-Agent': 'Mozilla/5.0'})
    soup = BeautifulSoup(r.text, 'html.parser')
    links = []
    for a in soup.find_all('a', href=True):
        h = a['href']
        if '/listas/' in h and h not in [x[0] for x in links]:
            t = ' '.join(a.stripped_strings)
            links.append((h, t[:140]))
    # also RSC-embedded hrefs
    rsc = sorted(set(re.findall(r'/listas/[a-z0-9-]+(?:/[a-z0-9-]+)?', r.text)))
    print(f'\n== {path} status={r.status_code} len={len(r.text)} anchors={len(links)} rsc={len(rsc)}')
    for h, t in links[:40]:
        print('  A', h, '::', t)
    extra = [h for h in rsc if h not in [x[0] for x in links]]
    if extra:
        print('  RSC-only:', extra[:50])
