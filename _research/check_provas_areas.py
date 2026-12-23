import requests, re, sys, io, json
from bs4 import BeautifulSoup
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

for area in ['', 'matematica', 'linguagens', 'humanas', 'natureza', 'ciencias-humanas', 'ciencias-da-natureza']:
    u = 'https://www.enemwiki.com.br/provas' + (f'?area={area}' if area else '')
    r = requests.get(u, timeout=40)
    t = r.text.replace('\\"', '"').replace('\\u0026', '&')
    opts = re.findall(r'"label":"([^"]{1,60})","href":"(/provas\?[^"]*)","active":(true|false)', t)
    active = [x for x in opts if x[2] == 'true']
    print('\n', u, r.status_code, 'len', len(r.text), 'options', len(opts))
    seen = set()
    for label, href, act in opts:
        if (label, href) in seen: continue
        seen.add((label, href))
        if act == 'true' or (not area and 'ano=' not in href and href.count('=') <= 1):
            print('   ', 'ACTIVE' if act == 'true' else '     ', label, '=>', href)
    print('   sample unique areas:', sorted(set(h for _, h, _ in opts if 'area=' in h))[:10])

print('\n--- list page sample ---')
r = requests.get('https://www.enemwiki.com.br/listas/doencas-e-seres-vivos-fdac', timeout=40)
soup = BeautifulSoup(r.text, 'html.parser')
for tag in soup(['script', 'style', 'noscript']): tag.decompose()
txt = soup.get_text('\n', strip=True)
print(txt[:3000])
