import requests, re, os, sys, io
from urllib.parse import urljoin
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
base='https://www.enemwiki.com.br/provas'
html=requests.get(base,timeout=40).text
# scripts can be in link preload or script tags; collect all /_next/static/chunks js
srcs=sorted(set(re.findall(r'/_next/static/[^"\\ ]+?\.js', html)))
print('srcs', len(srcs))
os.makedirs('_research/js_provas', exist_ok=True)
files=[]
for s in srcs:
    u=urljoin(base,s); fn='_research/js_provas/'+s.split('/')[-1]
    if not os.path.exists(fn):
        try: open(fn,'w',encoding='utf-8').write(requests.get(u,timeout=40).text)
        except Exception as e: print('ERR',u,e); continue
    files.append(fn)
for kw in ['area=','?ano','URLSearchParams','provas?','searchParams','aplicacao']:
    print('\n###',kw)
    n=0
    for fn in files:
        t=open(fn,encoding='utf-8').read()
        for m in re.finditer(re.escape(kw),t):
            print(os.path.basename(fn),'::',t[max(0,m.start()-180):m.start()+320].replace('\n',' ')[:500]); n+=1
            if n>=10: break
        if n>=10: break
