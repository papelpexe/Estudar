import json, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
d = json.load(open('_research/pdf_raw.json', encoding='utf-8'))
for p in d:
    if p['page'] < 3: continue
    heads=[]
    for l in p['lines']:
        t=l['text'].strip()
        if not t: continue
        if (12.4 <= l['sizes'][0] <= 12.6 and l['bbox'][0] < 350) or re.match(r'^\d+ TÓPICOS$', t) or t in ('Assistir aula',):
            heads.append((round(l['bbox'][1]), round(l['bbox'][0]), t))
    print(f"P{p['page']}: " + ' | '.join(f"{y}:{t}" for y,x,t in heads) + f"  [links={len(p['links'])}]")
