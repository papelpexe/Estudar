import json, sys, io, unicodedata, re
from difflib import SequenceMatcher
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9 ]+', ' ', s).strip()

arts = json.load(open('_research/articles.json', encoding='utf-8'))
slugs_map = {a['slug']: a for a in arts}
checks = json.load(open('_research/checklist_raw.json', encoding='utf-8'))

for subj in ['matematica','fisica','quimica','biologia','historia','geografia','filosofia','sociologia','linguagens','redacao']:
    cs = [c for c in checks if c['subject']==subj]
    if subj == 'redacao':
        print('\n== redacao: no article subject; skipping')
        continue
    aa = [a for a in arts if a['subject']==subj]
    print(f'\n===== {subj}: checklist {len(cs)} / articles {len(aa)}')
    used = set()
    for c in cs:
        n = norm(c['title'])
        exact = [a for a in aa if norm(a['title']) == n]
        if not exact:
            # prefix / contains
            part = [a for a in aa if norm(a['title']).startswith(n) or n.startswith(norm(a['title']))]
            if not part:
                part = sorted(aa, key=lambda a: -SequenceMatcher(None, n, norm(a['title'])).ratio())[:3]
                part = [a for a in part if SequenceMatcher(None, n, norm(a['title'])).ratio() > 0.6]
        else: part = exact
        print(f"{c['title']}  ->  " + (' || '.join(f"{a['slug']} ({a['title']})" for a in part) if part else '*** NO MATCH ***'))
        for a in (exact or part[:1]): used.add(a['slug'])
    rem = [a for a in aa if a['slug'] not in used]
    print('  UNUSED ARTICLES:', ', '.join(a['slug'] for a in rem) or '-')
