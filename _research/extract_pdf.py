import pymupdf, json, re
from pathlib import Path
src = Path('_research/checklist-site.pdf')
doc = pymupdf.open(src)
out = []
for i, page in enumerate(doc):
    links = []
    for l in page.get_links():
        if l.get('uri'):
            r = l['from']
            links.append({'uri': l['uri'], 'rect': [round(r.x0,1), round(r.y0,1), round(r.x1,1), round(r.y1,1)]})
    blocks = page.get_text('dict')['blocks']
    lines = []
    for b in blocks:
        if b.get('type') != 0: continue
        for ln in b.get('lines', []):
            txt = ''.join(s['text'] for s in ln['spans'])
            if txt.strip():
                x0,y0,x1,y1 = ln['bbox']
                lines.append({'text': txt, 'bbox':[round(v,1) for v in (x0,y0,x1,y1)], 'sizes': sorted(set(round(s['size'],1) for s in ln['spans']))})
    out.append({'page': i+1, 'width': page.rect.width, 'height': page.rect.height, 'links': links, 'lines': lines})
Path('_research/pdf_raw.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
# print damaged tokens
text = '\n'.join(ln['text'] for pg in out for ln in pg['lines'])
toks = sorted(set(re.findall(r'\S*[�]\S*', text)))
print('pages', len(out), 'links', sum(len(p['links']) for p in out), 'damaged unique', len(toks))
print('\n'.join(toks))
