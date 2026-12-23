import re, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
t = open('_research/page_questoes.html', encoding='utf-8').read()
# find the JSON island chunks with options (escaped), print context around 'mt-analise-combinatoria'
for m in list(re.finditer('mt-analise-combinatoria', t))[:6]:
    s = t[max(0, m.start()-2600):m.start()+200]
    if 'rotulo' in s or 'valor' in s:
        print('--- context at', m.start())
        print(s[-2800:])
        break
# list occurrences of 'disciplina' with options nearby
for m in list(re.finditer(r'disciplina', t))[:10]:
    s = t[max(0, m.start()-100):m.start()+180]
    print('D:', s.replace('\n', ' ')[:280])
