import json, re, sys, io
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
d = json.load(open('_research/pdf_raw.json', encoding='utf-8'))

SUBJECTS = [
    ('matematica', 'Matemática', 'Matemática e suas Tecnologias', 3, 7),
    ('fisica', 'Física', 'Ciências da Natureza e suas Tecnologias', 8, 12),
    ('quimica', 'Química', 'Ciências da Natureza e suas Tecnologias', 13, 16),
    ('biologia', 'Biologia', 'Ciências da Natureza e suas Tecnologias', 17, 20),
    ('historia', 'História', 'Ciências Humanas e suas Tecnologias', 21, 24),
    ('geografia', 'Geografia', 'Ciências Humanas e suas Tecnologias', 25, 28),
    ('filosofia', 'Filosofia', 'Ciências Humanas e suas Tecnologias', 29, 31),
    ('sociologia', 'Sociologia', 'Ciências Humanas e suas Tecnologias', 32, 34),
    ('linguagens', 'Linguagens', 'Linguagens, Códigos e suas Tecnologias', 35, 37),
    ('redacao', 'Redação', 'Redação', 38, 39),
]

all_rows = []
pages = {p['page']: p for p in d}
for slug, name, area, p0, p1 in SUBJECTS:
    rows = []
    for pn in range(p0, p1+1):
        p = pages[pn]
        lines = p['lines']
        # candidate heading anchors = topic count labels
        for i, l in enumerate(lines):
            m = re.match(r'^(\d+)\s+TÓPICOS$', l['text'].strip())
            if not m or l['bbox'][0] < 430:
                continue
            n = int(m.group(1)); ty = (l['bbox'][1] + l['bbox'][3]) / 2
            # heading is nearest left-side line (x<360) with center y close to ty
            cands = []
            for l2 in lines:
                x0,y0,x1,y1 = l2['bbox']
                if x0 > 190 or x1 > 480: continue
                if 10.5 <= max(l2['sizes']) <= 14 and not re.match(r'^\d+\s+TÓPICOS$', l2['text'].strip()) and l2['text'].strip() != 'Assistir aula':
                    cy = (y0+y1)/2
                    if abs(cy-ty) <= 6:
                        cands.append((abs(cy-ty), l2))
            if not cands:
                print('NO HEADING for', pn, l['text'], file=sys.stderr); continue
            heading = sorted(cands)[0][1]
            rows.append({'title': heading['text'].strip(), 'n': n, 'page': pn,
                         'hy': (heading['bbox'][1]+heading['bbox'][3])/2, 'heading_bbox': heading['bbox']})
    rows.sort(key=lambda r: (r['page'], r['hy']))
    contents = []
    for idx, r in enumerate(rows):
        p = pages[r['page']]
        y_start = r['hy'] + 8
        same_page_next = [x['hy'] for x in rows if x['page']==r['page'] and x['hy'] > r['hy']+8]
        y_end = min(same_page_next) - 5 if same_page_next else 800
        items = []
        for l in p['lines']:
            x0,y0,x1,y1 = l['bbox']; sz = max(l['sizes'])
            if y0 < y_start or y0 > y_end: continue
            if not (8.0 <= sz <= 9.8): continue
            if x0 > 560: continue
            items.append(l)
        # sort into columns: left col x0<300, right col else; by col then y
        left = sorted([l for l in items if l['bbox'][0] < 300], key=lambda l: l['bbox'][1])
        right = sorted([l for l in items if l['bbox'][0] >= 300], key=lambda l: l['bbox'][1])
        groups = []
        for col in (left, right):
            cur = None
            for l in col:
                y0,y1 = l['bbox'][1], l['bbox'][3]
                if cur is None:
                    cur = {'lines':[l['text'].strip()], 'last_y0': y0, 'first_y0': y0, 'last_size': max(l['sizes'])}
                else:
                    diff = y0 - cur['last_y0']
                    # wrapped line if baseline step is small relative to normal line spacing
                    if diff < cur['last_size'] * 1.55:
                        cur['lines'].append(l['text'].strip()); cur['last_y0'] = y0
                    else:
                        groups.append(cur); cur = {'lines':[l['text'].strip()], 'last_y0': y0, 'first_y0': y0, 'last_size': max(l['sizes'])}
            if cur is not None: groups.append(cur)
        topics = [g['lines'] for g in groups]
        # link near heading row
        link = None
        for lk in p['links']:
            x0,y0,x1,y1 = lk['rect']; cy=(y0+y1)/2
            if abs(cy - r['hy']) < 9 and x0 > 350:
                link = lk['uri']; break
        contents.append({'subject': slug, 'title': r['title'], 'declared_topics': r['n'],
                         'actual_topics': len(topics), 'page': r['page'], 'youtube': link,
                         'topics_groups': topics})
    print(f"== {name}: {len(contents)} conteúdos, tópicos declarados {sum(c['declared_topics'] for c in contents)}, extraídos {sum(c['actual_topics'] for c in contents)}, links {sum(1 for c in contents if c['youtube'])}")
    for c in contents:
        flag = '' if c['actual_topics']==c['declared_topics'] else '  <<< MISMATCH'
        print(f"  p{c['page']:>2} {c['title']} ({c['actual_topics']}/{c['declared_topics']}) link={'Y' if c['youtube'] else '-'}{flag}")
        if flag:
            for g in c['topics_groups']: print('      ', g)
    all_rows.extend(contents)
Path('_research/checklist_raw.json').write_text(json.dumps(all_rows, ensure_ascii=False, indent=1), encoding='utf-8')
print('TOTAL', len(all_rows), 'topics', sum(c['declared_topics'] for c in all_rows))
