import re, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
t = open('_research/page_questoes.html', encoding='utf-8').read().replace('\\"', '"')
i = t.find('"opcoes":{"disciplinas":')
def arr(key):
    start = t.find(f'"{key}":[', i) + len(f'"{key}":')
    depth = 0
    for k in range(start, len(t)):
        if t[k] == '[': depth += 1
        elif t[k] == ']':
            depth -= 1
            if depth == 0:
                end = k+1; break
    return re.findall(r'\{"valor":"([^"]+)","rotulo":"([^"]+)"\}', t[start:end])
opts = {
    'disciplines': [{'value': v, 'label': r} for v, r in arr('disciplinas')],
    'contents': [{'value': v, 'label': r} for v, r in arr('conteudos')],
}
json.dump(opts, open('_research/qb_options.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('disciplines', len(opts['disciplines']), 'contents', len(opts['contents']))
