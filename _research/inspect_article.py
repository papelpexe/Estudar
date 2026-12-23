import requests, sys, io, re, json
from bs4 import BeautifulSoup
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
url = sys.argv[1] if len(sys.argv)>1 else 'https://www.enemwiki.com.br/conteudos/matematica/analise-combinatoria'
r = requests.get(url, timeout=40, headers={'User-Agent':'Mozilla/5.0'})
print('status', r.status_code, 'len', len(r.text))
soup = BeautifulSoup(r.text, 'html.parser')
print('TITLE', soup.title.string if soup.title else None)
print('\n--- LINKS ---')
seen=set()
for a in soup.find_all('a', href=True):
    href=a['href']; txt=' '.join(a.stripped_strings)[:90]
    k=(href,txt)
    if k in seen: continue
    seen.add(k)
    if any(s in href for s in ['youtube','youtu.be','/listas','/questoes','/provas','.pdf','/conteudos','/simulado','/testes','/enem-2026','/sprint']):
        print(txt, '=>', href[:180])
print('\n--- TEXT after article marker ---')
text = soup.get_text('\n', strip=True)
for kw in ['Videoaula','Videoaula','Material','Baixar','PDF','Lista','Exercício','Prova','Assistir','Aula em vídeo','Materiais']:
    for m in re.finditer(kw, text, re.I):
        s=max(0,m.start()-80); e=min(len(text), m.end()+160)
        print(kw, '::', text[s:e].replace('\n',' | '))
        break
