import re, sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
t = open('_research/page_questoes.html', encoding='utf-8').read().replace('\\"', '"')
# extract opcoes object snippet
i = t.find('"opcoes":{"disciplinas":')
j = t.find('}}', t.find('"conteudos":[', i))
# simpler: find 'conteudos' list end by bracket matching
start = t.find('"conteudos":[', i) + len('"conteudos":')
depth = 0
for k in range(start, len(t)):
    if t[k] == '[': depth += 1
    elif t[k] == ']':
        depth -= 1
        if depth == 0:
            end = k+1; break
items = re.findall(r'\{"valor":"([^"]+)","rotulo":"([^"]+)"\}', t[start:end])
print('CONTEUDOS', len(items))
for v, r in items: print(f'{v} => {r}')
# other keys in opcoes
m = re.search(r'"opcoes":\{(.{0,200})', t)
# find top-level keys after disciplinas/conteudos
for key in ['anos', 'aplicacoes', 'dificuldades', 'habilidades']:
    idx = t.find(f'"{key}":[', i)
    if idx >= 0:
        print('\n', key, ':', t[idx:idx+420].replace('\n',' '))
# disciplinas
start = t.find('"disciplinas":[', i) + len('"disciplinas":')
depth = 0
for k in range(start, len(t)):
    if t[k] == '[': depth += 1
    elif t[k] == ']':
        depth -= 1
        if depth == 0:
            end = k+1; break
print('\nDISCIPLINAS:', re.findall(r'\{"valor":"([^"]+)","rotulo":"([^"]+)"\}', t[start:end]))
