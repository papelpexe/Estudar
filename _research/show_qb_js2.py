import re, sys, io, glob, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
t = open('_research/js/2nu428dkulqpn.js', encoding='utf-8').read()
print('len', len(t))
for kw in ['router.replace', 'replace(', 'push(', 'useSearchParams', 'searchParams', 'disciplina', 'conteudo', 'selectedDiscipline', 'setFiltro', 'setFilters', 'filtros', '/questoes?']:
    hits = list(re.finditer(re.escape(kw), t))
    print('\n###', kw, len(hits))
    for m in hits[:4]:
        print('  ', t[max(0, m.start()-220):m.start()+360].replace('\n', ' ')[:560])
# which chunk contains 'Consultar questoes' / question bank page component? search all js for "Disciplina" and "Conteúdo" labels together
for fn in glob.glob('_research/js/*.js'):
    s = open(fn, encoding='utf-8').read()
    if 'Disciplina' in s and 'Conteúdo' in s:
        print('\nFILE with filter labels:', os.path.basename(fn), len(s))
        for kw in ['searchParams', 'useSearchParams', 'URLSearchParams', 'push(', 'replace(']:
            hits = list(re.finditer(re.escape(kw), s))
            if hits:
                print('  ', kw, len(hits))
                for m in hits[:2]:
                    print('     ', s[max(0, m.start()-180):m.start()+320].replace('\n', ' ')[:480])
