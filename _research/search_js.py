import requests, re, os, sys, io
from urllib.parse import urljoin
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
base='https://www.enemwiki.com.br/questoes'
html=requests.get(base,timeout=40).text
srcs=re.findall(r'<script[^>]+src="([^"]+)"', html)
# also build manifest? fetch each
os.makedirs('_research/js', exist_ok=True)
allfiles=[]
for i,s in enumerate(srcs):
    u=urljoin(base,s)
    fn='_research/js/'+re.sub(r'[^a-zA-Z0-9_.-]','_',u.split('/')[-1])
    try:
        t=requests.get(u,timeout=40).text
        open(fn,'w',encoding='utf-8').write(t)
        allfiles.append((u,fn,t))
    except Exception as e: print('ERR',u,e)
print('chunks', len(allfiles))
for kw in ['/api/questoes','questoes?','searchParams.get','disciplina','conteudo','filter','filtros','questao']:
    print('\n###',kw)
    n=0
    for u,fn,t in allfiles:
        for m in re.finditer(re.escape(kw), t):
            s=t[max(0,m.start()-160):m.start()+260].replace('\n',' ')
            print(fn.split('/')[-1], '::', s[:420])
            n+=1
            if n>=8: break
        if n>=8: break
