import requests, re, sys, io
from bs4 import BeautifulSoup
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

for url in ['https://www.enemwiki.com.br/conteudos/linguagens', 'https://www.enemwiki.com.br/conteudos']:
    r = requests.get(url, timeout=60)
    soup = BeautifulSoup(r.text, 'html.parser')
    print('\n=====', url, r.status_code, len(r.text))
    # headings and links for linguagens
    for a in soup.find_all('a', href=True):
        h = a['href']; t = ' '.join(a.stripped_strings)
        if '/linguagens/' in h and ('literat' in h or 'redac' in h or 'literat' in t.lower() or 'redac' in t.lower()):
            print('  A', h, '::', t[:90])
    # any text mentioning Literatura / Redação
    for tag in soup(['script', 'style', 'noscript']): tag.decompose()
    txt = soup.get_text('\n', strip=True)
    for kw in ['Literatura', 'Redação']:
        for m in list(re.finditer(kw, txt))[:6]:
            s = max(0, m.start()-80); e = min(len(txt), m.end()+140)
            print(f'  [{kw}]', txt[s:e].replace('\n', ' | ')[:220])

# check candidate redacao/literatura urls
for u in ['https://www.enemwiki.com.br/conteudos/linguagens/literatura',
          'https://www.enemwiki.com.br/conteudos/linguagens/redacao',
          'https://www.enemwiki.com.br/conteudos/linguagens/temas/literatura',
          'https://www.enemwiki.com.br/conteudos/linguagens/temas/redacao',
          'https://www.enemwiki.com.br/redacao',
          'https://www.enemwiki.com.br/listas/redacao',
          'https://www.enemwiki.com.br/listas/tudo-de-redacao-para-o-enem-2026',
          'https://www.enemwiki.com.br/listas/tudo-de-geografia-para-o-enem-2026',
          'https://www.enemwiki.com.br/listas/tudo-de-filosofia-para-o-enem-2026']:
    try:
        rr = requests.get(u, timeout=30)
        print('CHECK', rr.status_code, len(rr.text), rr.url)
    except Exception as e:
        print('ERR', u, e)
