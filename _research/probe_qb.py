import re, sys, io, glob, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
for fn in glob.glob('_research/js/*.js'):
    t = open(fn, encoding='utf-8').read()
    if 'qb' in t.lower() or 'questoes' in t or 'searchParams' in t and 'conteudo' in t:
        for kw in ['"disciplina"', 'searchParams.get("', 'URLSearchParams', 'conteudo']:
            hits = list(re.finditer(re.escape(kw), t))
            if hits:
                print('\n==', os.path.basename(fn), kw, len(hits))
                for m in hits[:6]:
                    print('  ', t[max(0, m.start()-160):m.start()+240].replace('\n', ' ')[:380])

# probe question URL reflected params
import requests
for q in ['disciplina=matematica&conteudo=mt-algebra-e-funcoes', 'disciplina=historia&conteudo=his-antiguidade', 'conteudo=lit-movimentos-literarios&disciplina=literatura', 'disciplina=portugues&conteudo=por-argumentacao']:
    r = requests.get('https://www.enemwiki.com.br/questoes?' + q, timeout=40)
    t = r.text.replace('\\"', '"').replace('\\u0026', '&')
    nexts = sorted(set(re.findall(r'/entrar\?next=([^"]+)', t)))
    print('\nURL', q, 'status', r.status_code, 'len', len(t), 'nexts', nexts[:2])
    for kw in ['em-uso', 'filtro', 'valor', 'Selecionado', 'mt-algebra-e-funcoes', 'his-antiguidade']:
        if kw in t:
            m = t.find(kw)
            print('   ', kw, '::', t[max(0,m-80):m+140].replace('\n',' ')[:220])
