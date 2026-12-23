import re, sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
t = open('_research/page_questoes.html', encoding='utf-8').read()
for key in ['"disciplinas":', '"conteudos":', '"anos":']:
    i = t.find(key)
    print('\nKEY', key, 'at', i)
    if i>=0:
        print(t[i:i+4500].replace('\\"','"')[:4500])
# candidate query param examples
for pat in [r'\?[a-zA-Z]+=[a-zA-Z0-9-]+(?:&[a-zA-Z]+=[a-zA-Z0-9-]+)*']:
    found = sorted(set(m.group(0) for m in re.finditer(pat, t)))
    print('\nQUERY EXAMPLES', len(found), found[:30])
# RSC unescape: find raw "conteudos" values
m = re.search(r'\\"conteudos\\":\[(.*?)\]', t)
if m:
    pairs = re.findall(r'\\"valor\\":\\"([^"\\]+)\\",\\"rotulo\\":\\"([^"\\]+)\\"', m.group(1))
    print('\nCONTEUDOS', len(pairs))
    for v,r in pairs: print(v, '=>', r)
m = re.search(r'\\"disciplinas\\":\[(.*?)\]', t)
if m:
    pairs = re.findall(r'\\"valor\\":\\"([^"\\]+)\\",\\"rotulo\\":\\"([^"\\]+)\\"', m.group(1))
    print('\nDISCIPLINAS', len(pairs))
    for v,r in pairs: print(v, '=>', r)
