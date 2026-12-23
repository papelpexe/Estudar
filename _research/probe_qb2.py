import requests, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
for q in ['disciplina=matematica&conteudo=mt-algebra-e-funcoes', 'disciplina=historia&conteudo=his-antiguidade', 'conteudo=lit-movimentos-literarios&disciplina=literatura', 'disciplina=portugues&conteudo=por-argumentacao', 'disc=matematica']:
    r = requests.get('https://www.enemwiki.com.br/questoes?' + q, timeout=40)
    t = r.text.replace('\\"', '"').replace('\\u0026', '&')
    nexts = sorted(set(re.findall(r'/entrar\?next=([^"]+)', t)))
    print('\nURL', q, 'status', r.status_code, 'len', len(t), 'nexts', nexts[:2])
    # find aria-label of the filter buttons (current value)
    for label in re.findall(r'aria-label="(Disciplina|Conteúdo|Ano|Aplicação|Dificuldade): ([^"]+)"', t)[:8]:
        print('   aria', label)
    # look at RSC occurrences of the param value
    vals = [v.split('=')[1] for v in q.split('&')]
    for v in vals:
        ms = list(re.finditer(re.escape(v), t))
        print('   value', v, 'occurrences', len(ms))
        if ms:
            m = ms[0]
            print('      ctx:', t[max(0, m.start()-140):m.start()+160].replace('\n', ' ')[:300])
