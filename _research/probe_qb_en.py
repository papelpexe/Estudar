import requests, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
for q in ['', 'discipline=matematica&content=mt-algebra-e-funcoes', 'disciplina=matematica&conteudo=mt-algebra-e-funcoes', 'discipline=historia&content=his-antiguidade']:
    r = requests.get('https://www.enemwiki.com.br/questoes' + (('?' + q) if q else ''), timeout=40)
    t = r.text.replace('\\"', '"')
    labels = re.findall(r'aria-label="(Disciplina|Conteúdo): ([^"]+)"', t)[:4]
    print('\n', q or '(sem filtro)', 'status', r.status_code, 'len', len(t))
    print('  labels:', labels)
    # count question markers maybe
    for pat in ['Nenhuma questão', 'questões encontradas', 'Resolver', 'Ver questão', 'conteudo-opcao', '"total"']:
        print('   ', pat, len(re.findall(re.escape(pat), t)))
