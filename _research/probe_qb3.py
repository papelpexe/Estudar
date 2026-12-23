import requests, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
for q in ['discipline=matematica&content=mt-algebra-e-funcoes', 'disciplina=matematica&conteudo=mt-algebra-e-funcoes', 'discipline=historia&content=his-antiguidade']:
    r = requests.get('https://www.enemwiki.com.br/questoes?' + q, timeout=40)
    t = r.text.replace('\\"', '"')
    print('\n', q, 'status', r.status_code, 'len', len(t))
    print(' nexts:', re.findall(r'/entrar\?next=([^"]+)', t)[:1])
    for m in list(re.finditer('mt-algebra-e-funcoes|his-antiguidade', t))[:3]:
        print('  ctx:', t[max(0, m.start()-130):m.start()+160].replace('\n', ' ')[:290])
